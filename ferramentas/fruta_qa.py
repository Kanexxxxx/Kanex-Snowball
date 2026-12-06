#!/usr/bin/env python3
"""
fruta_qa.py - Controle de qualidade automatico do projeto Novelinhas de Frutas.

Usa so o ffmpeg/ffprobe instalados + Python (Pillow e numpy). Nada e enviado
para a internet e nenhum arquivo de origem e alterado.

Modos:
  python fruta_qa.py imagem  <arquivo.jpg | pasta>          frames de cena / prancha
  python fruta_qa.py clip    <clipe.mp4> [--imagem cena.jpg] [--fala "texto"]
  python fruta_qa.py episodio <pasta> [--imagens pasta] [--prompts prompts_animacao.txt] [--alvo 65-85]
  python fruta_qa.py master  <master.mp4> [--alvo 65-85]

Saida: relatorio .md + .json + folha de contato em ./qa_relatorios/<nome>_<data>/
Veredito: APROVADO | CORRIGIR | REPROVADO (regras no Manual Mestre v2, secao QA).

Transcricao (opcional): coloque um modelo whisper.cpp (ex.: ggml-small.bin) em
ferramentas/modelos/. Sem o modelo, a checagem de fala literal e pulada.
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

try:
    import numpy as np
    from PIL import Image, ImageDraw
except ImportError:  # pragma: no cover
    sys.exit("Precisa de numpy e Pillow (pip install numpy pillow).")

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

AQUI = Path(__file__).resolve().parent
PROJETO = AQUI.parent
MODELOS = AQUI / "modelos"
ALVO_9x16 = 9 / 16

# ----------------------------------------------------------------- limites
LIM = {
    "aspecto_aviso": 0.02,       # ate 2% fora de 9:16 -> recorte simples na montagem
    "aspecto_reprova": 0.08,     # acima de 8% -> imagem/clipe nao e 9:16
    "silencio_inicio_corrigir": 0.8,   # s ate o primeiro som (gancho atrasado)
    "silencio_fim_aviso": 1.0,         # s de cauda sem som (cortar na edicao)
    "pausa_interna_aviso": 0.9,        # s de buraco no meio da fala
    "congelado_corrigir": 1.5,         # s de imagem parada
    "preto_aviso": 0.2,
    "duplicados_aviso": 0.20,          # fracao de quadros quase iguais
    "lufs_min": -16.0, "lufs_max": -9.0,
    "pico_max": -1.0,
    "som_db": -38.0,                   # dBFS para considerar "tem som"
    "corte_fim_db": -26.0,             # som ainda alto nos ultimos 60 ms -> fala cortada?
    "diff_primeiro_frame": 0.22,       # diferenca normalizada frame 0 x imagem da cena
    "dhash_parecido": 6,
    "palavras_faltando": 0.30,
}


# ----------------------------------------------------------------- utilidades
def run(cmd: list[str], timeout: int = 600) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, capture_output=True, timeout=timeout)


def txt(b: bytes) -> str:
    return b.decode("utf-8", errors="replace")


def checar_ferramentas() -> None:
    for exe in ("ffmpeg", "ffprobe"):
        if not shutil.which(exe):
            sys.exit(f"{exe} nao encontrado no PATH.")


def sonda(arq: Path) -> dict:
    r = run(["ffprobe", "-v", "error", "-show_format", "-show_streams", "-of", "json", str(arq)])
    if r.returncode != 0:
        return {"erro": txt(r.stderr).strip()}
    return json.loads(txt(r.stdout))


def fracao(s: str | None) -> float:
    if not s or s in ("0/0", "N/A"):
        return 0.0
    if "/" in s:
        a, b = s.split("/")
        return float(a) / float(b) if float(b) else 0.0
    return float(s)


def normalizar(t: str) -> str:
    t = unicodedata.normalize("NFKD", t.lower())
    t = "".join(c for c in t if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9 ]+", " ", t)


class Achados:
    """Acumula problemas e calcula o veredito."""

    ORDEM = {"OK": 0, "AVISO": 1, "CORRIGIR": 2, "REPROVADO": 3}

    def __init__(self) -> None:
        self.itens: list[dict] = []

    def add(self, nivel: str, chave: str, msg: str, t: float | None = None) -> None:
        self.itens.append({"nivel": nivel, "checagem": chave, "detalhe": msg,
                           "tempo_s": None if t is None else round(t, 2)})

    def veredito(self) -> str:
        pior = max((self.ORDEM[i["nivel"]] for i in self.itens), default=0)
        return {0: "APROVADO", 1: "APROVADO", 2: "CORRIGIR", 3: "REPROVADO"}[pior]


# ----------------------------------------------------------------- imagens
def dhash(im: Image.Image) -> int:
    g = im.convert("L").resize((9, 8), Image.LANCZOS)
    a = np.asarray(g, dtype=np.int16)
    bits = (a[:, 1:] > a[:, :-1]).flatten()
    return int("".join("1" if b else "0" for b in bits), 2)


def diferenca(a: Image.Image, b: Image.Image) -> float:
    """0 = iguais, ~1 = totalmente diferentes (cor + estrutura)."""
    size = (90, 160)
    x = np.asarray(a.convert("RGB").resize(size, Image.BILINEAR), dtype=np.float32) / 255
    y = np.asarray(b.convert("RGB").resize(size, Image.BILINEAR), dtype=np.float32) / 255
    mad = float(np.abs(x - y).mean())
    hx = np.concatenate([np.histogram(x[..., c], 16, (0, 1))[0] for c in range(3)]).astype(np.float32)
    hy = np.concatenate([np.histogram(y[..., c], 16, (0, 1))[0] for c in range(3)]).astype(np.float32)
    corr = float(np.corrcoef(hx, hy)[0, 1]) if hx.std() and hy.std() else 1.0
    return round(0.6 * mad / 0.35 + 0.4 * (1 - max(corr, 0)), 3)


def checar_aspecto(w: int, h: int, ach: Achados, alvo: float, nome_alvo: str) -> None:
    asp = w / h
    desvio = abs(asp - alvo) / alvo
    if desvio > LIM["aspecto_reprova"]:
        ach.add("REPROVADO", "proporcao", f"{w}x{h} = {asp:.3f}, alvo {nome_alvo} = {alvo:.3f} "
                f"({desvio:.0%} fora). Reenquadrar ANTES de animar.")
    elif desvio > LIM["aspecto_aviso"]:
        ach.add("CORRIGIR", "proporcao", f"{w}x{h} = {asp:.3f} ({desvio:.1%} fora de {nome_alvo}). Recortar para {nome_alvo}.")
    elif desvio > 0.001:
        ach.add("AVISO", "proporcao", f"{w}x{h} ({desvio:.1%} fora de {nome_alvo}); a montagem recorta sem distorcer.")


def qa_imagem(arq: Path) -> dict:
    ach = Achados()
    im = Image.open(arq)
    w, h = im.size
    prancha = w > h
    if prancha:
        checar_aspecto(w, h, ach, 16 / 9, "16:9 (prancha)")
    else:
        checar_aspecto(w, h, ach, ALVO_9x16, "9:16")
    if min(w, h) < 720:
        ach.add("CORRIGIR", "resolucao", f"lado menor {min(w, h)} px (<720). Gerar em qualidade maior.")
    return {"arquivo": str(arq), "tipo": "prancha" if prancha else "cena", "largura": w, "altura": h,
            "dhash": f"{dhash(im):016x}", "veredito": ach.veredito(), "achados": ach.itens}


def qa_imagens(alvo: Path) -> dict:
    arqs = sorted(p for p in ([alvo] if alvo.is_file() else alvo.iterdir())
                  if p.suffix.lower() in (".jpg", ".jpeg", ".png", ".webp"))
    res = [qa_imagem(a) for a in arqs]
    # quase-duplicadas (mesma composicao reaproveitada sem querer)
    pares = []
    for i in range(len(res)):
        for j in range(i + 1, len(res)):
            d = bin(int(res[i]["dhash"], 16) ^ int(res[j]["dhash"], 16)).count("1")
            if d <= LIM["dhash_parecido"]:
                pares.append({"a": Path(res[i]["arquivo"]).name, "b": Path(res[j]["arquivo"]).name, "distancia": d})
    return {"modo": "imagem", "itens": res, "quase_duplicadas": pares}


# ----------------------------------------------------------------- audio
def audio_pcm(arq: Path, sr: int = 16000) -> np.ndarray | None:
    r = run(["ffmpeg", "-v", "error", "-i", str(arq), "-map", "0:a:0", "-ac", "1", "-ar", str(sr),
             "-f", "s16le", "-"])
    if r.returncode != 0 or not r.stdout:
        return None
    return np.frombuffer(r.stdout, dtype=np.int16).astype(np.float32) / 32768


def analisar_audio(pcm: np.ndarray, sr: int = 16000) -> dict:
    jan = int(0.02 * sr)
    n = len(pcm) // jan
    if n == 0:
        return {}
    blocos = pcm[: n * jan].reshape(n, jan)
    db = 20 * np.log10(np.sqrt((blocos ** 2).mean(axis=1)) + 1e-9)
    ativo = db > LIM["som_db"]
    dur = n * 0.02
    if not ativo.any():
        return {"sem_som": True, "duracao": dur}
    idx = np.flatnonzero(ativo)
    primeiro, ultimo = idx[0] * 0.02, (idx[-1] + 1) * 0.02
    # buracos internos entre sons
    pausas = []
    ini = None
    for k in range(idx[0], idx[-1] + 1):
        if not ativo[k] and ini is None:
            ini = k
        elif ativo[k] and ini is not None:
            d = (k - ini) * 0.02
            if d >= LIM["pausa_interna_aviso"]:
                pausas.append((round(ini * 0.02, 2), round(d, 2)))
            ini = None
    fim_db = float(db[-3:].mean())          # ultimos 60 ms
    ini_db = float(db[:2].mean())           # primeiros 40 ms
    return {"primeiro_som": round(primeiro, 2), "ultimo_som": round(ultimo, 2), "duracao": round(dur, 2),
            "cauda_silencio": round(dur - ultimo, 2), "pausas_longas": pausas,
            "db_ultimos_60ms": round(fim_db, 1), "db_primeiros_40ms": round(ini_db, 1)}


def loudness(arq: Path) -> dict:
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(arq), "-map", "0:a:0",
             "-af", "ebur128=peak=true:framelog=quiet", "-f", "null", "-"])
    s = txt(r.stderr)
    s = s[s.rfind("Summary:"):] if "Summary:" in s else s
    out = {}
    for chave, pad in (("lufs", r"I:\s+(-?[\d.]+) LUFS"), ("lra", r"LRA:\s+(-?[\d.]+) LU"),
                       ("pico_dbtp", r"Peak:\s+(-?[\d.]+|-inf) dBFS")):
        m = re.search(pad, s)
        if m:
            out[chave] = float(m.group(1)) if m.group(1) != "-inf" else None
    return out


def transcrever(arq: Path, idioma: str) -> str | None:
    modelos = sorted(MODELOS.glob("ggml-*.bin")) if MODELOS.exists() else []
    modelos = [m for m in modelos if "silero" not in m.name]
    if not modelos:
        return None
    with tempfile.TemporaryDirectory() as td:
        saida = Path(td) / "t.json"
        # o filtro whisper aceita caminho com ':' escapado
        mod = str(modelos[-1]).replace("\\", "/").replace(":", "\\:")
        dst = str(saida).replace("\\", "/").replace(":", "\\:")
        filtro = f"whisper=model={mod}:language={idioma}:queue=20:destination={dst}:format=json"
        r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(arq), "-map", "0:a:0", "-vn",
                 "-af", filtro, "-f", "null", "-"], timeout=1800)
        if r.returncode != 0 or not saida.exists():
            return None
        partes = []
        for linha in saida.read_text(encoding="utf-8", errors="replace").splitlines():
            linha = linha.strip().rstrip(",")
            if not linha:
                continue
            try:
                partes.append(json.loads(linha).get("text", ""))
            except json.JSONDecodeError:
                continue
        return " ".join(p.strip() for p in partes).strip()


# ----------------------------------------------------------------- video
def detectar_video(arq: Path) -> dict:
    """freeze, cortes de cena, preto, em uma passada."""
    vf = "freezedetect=n=0.003:d=0.8,scdet=threshold=14,blackdetect=d=0.15:pix_th=0.08"
    r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(arq), "-map", "0:V:0", "-vf", vf,
             "-an", "-f", "null", "-"])
    s = txt(r.stderr)
    congel = []
    for a, d in re.findall(r"freeze_start: ([\d.]+).*?freeze_duration: ([\d.]+)", s, re.S):
        congel.append((float(a), float(d)))
    starts = [float(x) for x in re.findall(r"freeze_start: ([\d.]+)", s)]
    if len(starts) > len(congel):  # congelado ate o fim (sem freeze_end)
        congel.append((starts[-1], None))
    cortes = [(float(t), float(sc)) for sc, t in re.findall(r"lavfi\.scd\.score: ([\d.]+), lavfi\.scd\.time: ([\d.]+)", s)]
    pretos = [(float(a), float(d)) for a, d in re.findall(r"black_start:([\d.]+) black_end:[\d.]+ black_duration:([\d.]+)", s)]
    return {"congelados": congel, "cortes": cortes, "pretos": pretos}


def duplicados(arq: Path, total: int) -> float | None:
    r = run(["ffmpeg", "-hide_banner", "-i", str(arq), "-map", "0:V:0", "-vf", "mpdecimate",
             "-an", "-f", "null", "-"])
    m = re.findall(r"frame=\s*(\d+)", txt(r.stderr))
    if not m or not total:
        return None
    restantes = int(m[-1])
    return round(1 - restantes / total, 3)


def erros_decodificacao(arq: Path) -> str:
    r = run(["ffmpeg", "-v", "error", "-i", str(arq), "-map", "0:V:0", "-map", "0:a?", "-f", "null", "-"])
    return txt(r.stderr).strip()


def frame_em(arq: Path, t: float | None, destino: Path, do_fim: bool = False) -> Path | None:
    cmd = ["ffmpeg", "-v", "error", "-y"]
    cmd += ["-sseof", "-0.15"] if do_fim else ["-ss", f"{t:.3f}"]
    cmd += ["-i", str(arq), "-map", "0:V:0", "-frames:v", "1", str(destino)]
    r = run(cmd)
    return destino if r.returncode == 0 and destino.exists() else None


def folha_contato(frames: list[tuple[str, Path]], destino: Path, largura: int = 240) -> None:
    ims = [(rot, Image.open(p).convert("RGB")) for rot, p in frames if p]
    if not ims:
        return
    alt = int(largura * ims[0][1].height / ims[0][1].width)
    folha = Image.new("RGB", (largura * len(ims), alt + 22), "white")
    d = ImageDraw.Draw(folha)
    for k, (rot, im) in enumerate(ims):
        folha.paste(im.resize((largura, alt)), (k * largura, 22))
        d.text((k * largura + 6, 5), rot, fill="black")
    folha.save(destino, quality=88)


def qa_video(arq: Path, pasta: Path, imagem: Path | None = None, fala: str | None = None,
             idioma: str = "pt", eh_master: bool = False, alvo: tuple[float, float] | None = None, resolucao=(1080, 1920)) -> dict:
    ach = Achados()
    info = sonda(arq)
    if "erro" in info:
        ach.add("REPROVADO", "arquivo", f"ffprobe falhou: {info['erro']}")
        return {"arquivo": str(arq), "veredito": ach.veredito(), "achados": ach.itens}
    vids = [s for s in info["streams"] if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")]
    capas = [s for s in info["streams"] if s["codec_type"] == "video" and s.get("disposition", {}).get("attached_pic")]
    auds = [s for s in info["streams"] if s["codec_type"] == "audio"]
    if not vids:
        ach.add("REPROVADO", "arquivo", "sem trilha de video")
        return {"arquivo": str(arq), "veredito": ach.veredito(), "achados": ach.itens}
    v = vids[0]
    w, h = int(v["width"]), int(v["height"])
    fps = fracao(v.get("avg_frame_rate")) or fracao(v.get("r_frame_rate"))
    dur = float(info["format"].get("duration", 0) or 0)
    dados = {"arquivo": str(arq), "largura": w, "altura": h, "fps": round(fps, 3), "duracao_s": round(dur, 3),
             "codec_video": v.get("codec_name"), "pix_fmt": v.get("pix_fmt"),
             "bitrate_kbps": round(int(info["format"].get("bit_rate", 0) or 0) / 1000),
             "audio": bool(auds), "tamanho_mb": round(arq.stat().st_size / 1e6, 2)}

    # --- tecnico
    erro = erros_decodificacao(arq)
    if erro:
        ach.add("REPROVADO", "arquivo", f"erro ao decodificar: {erro[:200]}")
    checar_aspecto(w, h, ach, resolucao[0] / resolucao[1], f"{resolucao[0]}x{resolucao[1]}")
    if eh_master:
        if (w, h) != resolucao:
            ach.add("CORRIGIR", "resolucao", f"master {w}x{h}; esperado {resolucao[0]}x{resolucao[1]}")
        if v.get("codec_name") != "h264" or v.get("pix_fmt") != "yuv420p":
            ach.add("CORRIGIR", "codec", f"{v.get('codec_name')}/{v.get('pix_fmt')}; esperado h264/yuv420p")
        if alvo and not (alvo[0] <= dur <= alvo[1]):
            ach.add("AVISO", "duracao", f"{dur:.1f} s fora do alvo editorial {alvo[0]:.0f}-{alvo[1]:.0f} s")
    else:
        if h < 1000:
            ach.add("AVISO", "resolucao", f"{w}x{h}: origem 720p; a montagem escala para 1080x1920 (nao cria detalhe).")
    if capas:
        ach.add("AVISO", "arquivo", "tem imagem de capa embutida (mjpeg); a montagem descarta.")
    if fps and abs(fps - round(fps)) > 0.01 and abs(fps - 29.97) > 0.01:
        ach.add("AVISO", "fps", f"cadencia {fps:.3f} nao inteira")

    # --- audio
    if not auds:
        ach.add("REPROVADO" if not eh_master else "REPROVADO", "audio", "sem trilha de audio")
    else:
        pcm = audio_pcm(arq)
        a = analisar_audio(pcm) if pcm is not None else {}
        dados["audio_analise"] = a
        if a.get("sem_som"):
            ach.add("REPROVADO", "audio", "audio mudo (cena sem fala nem acao sonora)")
        elif a:
            if a["primeiro_som"] > LIM["silencio_inicio_corrigir"]:
                ach.add("CORRIGIR", "silencio_inicio", f"primeiro som so em {a['primeiro_som']} s: gancho atrasado "
                        "(cortar o inicio na montagem ou refazer).", 0)
            if a["cauda_silencio"] > LIM["silencio_fim_aviso"]:
                ach.add("AVISO", "silencio_fim", f"{a['cauda_silencio']} s sem som no fim; cortar em "
                        f"{a['ultimo_som'] + 0.25:.2f} s.", a["ultimo_som"])
            for t, d in a["pausas_longas"]:
                ach.add("AVISO", "pausa_interna", f"buraco de {d} s no meio da fala (ritmo cai).", t)
            if a["db_ultimos_60ms"] > LIM["corte_fim_db"] and not eh_master:
                ach.add("CORRIGIR", "fala_cortada", f"som ainda forte no ultimo quadro ({a['db_ultimos_60ms']} dBFS): "
                        "fala/efeito provavelmente cortado. Ouvir o final; se cortou palavra, gerar 10 s ou encurtar a fala.",
                        a["duracao"])
        lo = loudness(arq)
        dados["loudness"] = lo
        if lo.get("lufs") is not None:
            if eh_master and not (-15.5 <= lo["lufs"] <= -12.5):
                ach.add("CORRIGIR", "volume", f"{lo['lufs']} LUFS; alvo -14 LUFS no master")
            elif not eh_master and not (LIM["lufs_min"] <= lo["lufs"] <= LIM["lufs_max"]):
                ach.add("AVISO", "volume", f"{lo['lufs']} LUFS (a montagem normaliza para -14)")
        if lo.get("pico_dbtp") is not None and lo["pico_dbtp"] > LIM["pico_max"] and eh_master:
            ach.add("CORRIGIR", "pico", f"pico {lo['pico_dbtp']} dBTP > -1 (distorce no celular)")
        if fala:
            dito = transcrever(arq, idioma)
            if dito is None:
                ach.add("AVISO", "fala_literal", "sem modelo whisper em ferramentas/modelos/: fala literal nao conferida")
            else:
                dados["transcricao"] = dito
                esperado = normalizar(fala).split()
                ouvido = set(normalizar(dito).split())
                faltam = [p for p in esperado if p not in ouvido]
                taxa = len(faltam) / max(len(esperado), 1)
                dados["palavras_faltando"] = faltam
                if taxa > LIM["palavras_faltando"]:
                    ach.add("CORRIGIR", "fala_literal", f"{taxa:.0%} das palavras do roteiro nao foram ouvidas: {' '.join(faltam[:12])}")

    # --- imagem em movimento
    det = detectar_video(arq)
    dados["deteccao"] = det
    for t, d in det["congelados"]:
        dd = d if d is not None else dur - t
        if dd >= LIM["congelado_corrigir"]:
            ach.add("CORRIGIR", "congelado", f"imagem parada por {dd:.1f} s (cena morta mata retencao)", t)
    if not eh_master:
        for t, sc in det["cortes"]:
            if 0.2 < t < dur - 0.2:
                ach.add("CORRIGIR", "corte_inesperado", f"mudanca brusca de cena dentro do clipe (score {sc:.0f}): "
                        "o Grok trocou o plano/cenario. Usar so o trecho antes do corte ou refazer.", t)
    for t, d in det["pretos"]:
        if d >= LIM["preto_aviso"]:
            ach.add("AVISO" if eh_master else "CORRIGIR", "quadro_preto", f"{d:.2f} s de preto", t)
    total = int(round(dur * fps)) if fps else 0
    dup = duplicados(arq, total)
    dados["fracao_quadros_duplicados"] = dup
    if dup is not None and dup > LIM["duplicados_aviso"]:
        ach.add("AVISO", "quadros_duplicados", f"{dup:.0%} dos quadros quase identicos (movimento travado/lento)")

    # --- frames para revisao visual e continuidade
    pasta.mkdir(parents=True, exist_ok=True)
    base = arq.stem
    marcas = [0.0, dur * 0.25, dur * 0.5, dur * 0.75]
    frames = []
    for k, t in enumerate(marcas):
        frames.append((f"{t:.1f}s", frame_em(arq, t, pasta / f"{base}_f{k}.png")))
    frames.append(("fim", frame_em(arq, None, pasta / f"{base}_fim.png", do_fim=True)))
    folha_contato(frames, pasta / f"{base}_contato.jpg")
    dados["folha_contato"] = str(pasta / f"{base}_contato.jpg")
    f0, ffim = frames[0][1], frames[-1][1]
    if imagem and f0 and imagem.exists():
        d = diferenca(Image.open(f0), Image.open(imagem))
        dados["diff_frame0_x_imagem"] = d
        if d > LIM["diff_primeiro_frame"]:
            ach.add("CORRIGIR", "primeiro_frame", f"primeiro quadro difere da imagem da cena (indice {d}): "
                    "o Grok pode ter trocado cenario/personagem. Conferir a folha de contato.", 0)
    if f0 and ffim and not eh_master:
        dados["diff_inicio_x_fim"] = diferenca(Image.open(f0), Image.open(ffim))
    for _, p in frames:
        if p and p.exists():
            p.unlink()
    dados["veredito"] = ach.veredito()
    dados["achados"] = ach.itens
    return dados


# ----------------------------------------------------------------- prompts (fala esperada por cena)
def falas_do_prompt(arq: Path) -> dict[int, str]:
    texto = arq.read_text(encoding="utf-8", errors="replace")
    blocos = re.split(r"CENA\s+(\d+)", texto)
    falas = {}
    for i in range(1, len(blocos) - 1, 2):
        n = int(blocos[i])
        aspas = re.findall(r"[\"“]([^\"”]+)[\"”]", blocos[i + 1])
        if aspas:
            falas[n] = " ".join(aspas)
    return falas


def numero(nome: str) -> int | None:
    m = re.search(r"(?:cena|anim|C)_?(\d{1,3})", nome, re.I) or re.search(r"(\d{1,3})", nome)
    return int(m.group(1)) if m else None


# ----------------------------------------------------------------- relatorio
EMOJI = {"APROVADO": "APROVADO", "CORRIGIR": "CORRIGIR", "REPROVADO": "REPROVADO"}


def md_item(d: dict) -> str:
    nome = Path(d["arquivo"]).name
    linhas = [f"### {nome} — **{d['veredito']}**"]
    if "largura" in d:
        extra = f" · {d['duracao_s']} s · {d['fps']} fps" if "duracao_s" in d else ""
        linhas.append(f"{d['largura']}x{d['altura']}{extra}")
    if d.get("loudness"):
        lo = d["loudness"]
        linhas.append(f"Volume {lo.get('lufs')} LUFS · pico {lo.get('pico_dbtp')} dBTP")
    if d.get("audio_analise") and "primeiro_som" in d["audio_analise"]:
        a = d["audio_analise"]
        linhas.append(f"Primeiro som {a['primeiro_som']} s · último som {a['ultimo_som']} s · cauda {a['cauda_silencio']} s")
    if d.get("transcricao"):
        linhas.append(f"Ouvido: \"{d['transcricao']}\"")
    if d.get("folha_contato"):
        linhas.append(f"Folha de contato: `{Path(d['folha_contato']).name}`")
    for it in d.get("achados", []):
        t = f" @ {it['tempo_s']} s" if it["tempo_s"] is not None else ""
        linhas.append(f"- [{it['nivel']}] {it['checagem']}{t}: {it['detalhe']}")
    return "\n".join(linhas) + "\n"


def salvar(rel: dict, pasta: Path, titulo: str) -> Path:
    pasta.mkdir(parents=True, exist_ok=True)
    (pasta / "qa.json").write_text(json.dumps(rel, ensure_ascii=False, indent=2), encoding="utf-8")
    md = [f"# QA — {titulo}", f"Gerado em {dt.datetime.now():%d/%m/%Y %H:%M} por fruta_qa.py", ""]
    if "resumo" in rel:
        md += ["## Resumo", *[f"- {k}: {v}" for k, v in rel["resumo"].items()], ""]
    for d in rel.get("itens", []):
        md.append(md_item(d))
    if rel.get("quase_duplicadas"):
        md.append("## Imagens quase iguais")
        md += [f"- {p['a']} ≈ {p['b']} (distância {p['distancia']})" for p in rel["quase_duplicadas"]]
    out = pasta / "QA.md"
    out.write_text("\n".join(md), encoding="utf-8")
    return out


def pasta_saida(nome: str, base: str | None) -> Path:
    raiz = Path(base) if base else PROJETO / "qa_relatorios"
    return raiz / f"{nome}_{dt.datetime.now():%Y%m%d_%H%M%S}"


def parse_resolucao(texto):
    partes = re.fullmatch(r"(\d{1,4})x(\d{1,4})", texto)
    if not partes:
        raise argparse.ArgumentTypeError("Use LARGURAxALTURA, por exemplo 1920x1080.")
    dimensoes = tuple(map(int, partes.groups()))
    if any(valor < 2 or valor > 8192 or valor % 2 for valor in dimensoes):
        raise argparse.ArgumentTypeError("Use dimensões pares entre 2 e 8192.")
    return dimensoes


def parse_alvo(s: str | None) -> tuple[float, float] | None:
    if not s:
        return None
    a, b = s.split("-")
    return float(a), float(b)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("modo", choices=["imagem", "clip", "episodio", "master"])
    ap.add_argument("alvo")
    ap.add_argument("--imagem", help="imagem da cena (clip) ou pasta de imagens (episodio)")
    ap.add_argument("--imagens", help="pasta com cenaNN.jpg (episodio)")
    ap.add_argument("--fala", help="fala esperada (clip)")
    ap.add_argument("--prompts", help="prompts_animacao.txt para conferir falas (episodio)")
    ap.add_argument("--idioma", default="pt", help="pt ou de")
    ap.add_argument("--resolucao", type=parse_resolucao, default=(1080, 1920), help="resolução do master")
    ap.add_argument("--alvo-duracao", "--alvo", dest="alvo_dur", default="65-85", help="ex.: 65-85")
    ap.add_argument("--saida", help="pasta raiz dos relatorios")
    a = ap.parse_args()
    checar_ferramentas()
    alvo = Path(a.alvo)
    if not alvo.exists():
        sys.exit(f"Nao existe: {alvo}")

    if a.modo == "imagem":
        rel = qa_imagens(alvo)
        pasta = pasta_saida(alvo.stem, a.saida)
        rel["resumo"] = {"imagens": len(rel["itens"]),
                         "reprovadas": sum(i["veredito"] == "REPROVADO" for i in rel["itens"]),
                         "a_corrigir": sum(i["veredito"] == "CORRIGIR" for i in rel["itens"]),
                         "quase_iguais": len(rel["quase_duplicadas"])}
    elif a.modo in ("clip", "master"):
        pasta = pasta_saida(alvo.stem, a.saida)
        d = qa_video(alvo, pasta, Path(a.imagem) if a.imagem else None, a.fala, a.idioma,
                     eh_master=a.modo == "master", alvo=parse_alvo(a.alvo_dur), resolucao=a.resolucao)
        rel = {"modo": a.modo, "itens": [d], "resumo": {"veredito": d["veredito"]}}
    else:
        pasta = pasta_saida(alvo.name, a.saida)
        clipes = sorted(p for p in alvo.iterdir() if p.suffix.lower() in (".mp4", ".mov"))
        falas = falas_do_prompt(Path(a.prompts)) if a.prompts else {}
        pasta_img = Path(a.imagens or a.imagem) if (a.imagens or a.imagem) else None
        itens = []
        for c in clipes:
            n = numero(c.stem)
            img = None
            if pasta_img and n is not None:
                cand = [p for p in pasta_img.iterdir() if numero(p.stem) == n and p.suffix.lower() in (".jpg", ".jpeg", ".png")]
                img = cand[0] if cand else None
            print(f"analisando {c.name} ...", flush=True)
            itens.append(qa_video(c, pasta, img, falas.get(n) if n is not None else None, a.idioma))
        total = sum(i.get("duracao_s", 0) for i in itens)
        util = sum((i.get("audio_analise", {}).get("ultimo_som", i.get("duracao_s", 0)) + 0.25
                    - max(i.get("audio_analise", {}).get("primeiro_som", 0) - 0.1, 0)) for i in itens)
        lo, hi = parse_alvo(a.alvo_dur) or (65, 85)
        rel = {"modo": "episodio", "itens": itens, "resumo": {
            "clipes": len(itens), "duracao_bruta_s": round(total, 1),
            "duracao_util_estimada_s": round(util, 1),
            "alvo_s": f"{lo:.0f}-{hi:.0f}",
            "situacao_duracao": "ok" if lo <= util <= hi else ("CURTO" if util < lo else "LONGO (cortar ou dividir em partes)"),
            "aprovados": sum(i["veredito"] == "APROVADO" for i in itens),
            "corrigir": sum(i["veredito"] == "CORRIGIR" for i in itens),
            "reprovados": sum(i["veredito"] == "REPROVADO" for i in itens)}}
    out = salvar(rel, pasta, f"{a.modo} {alvo.name}")
    print(out.read_text(encoding="utf-8"))
    print(f"\nRelatorio: {out}")


if __name__ == "__main__":
    main()
