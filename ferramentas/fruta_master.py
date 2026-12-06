#!/usr/bin/env python3
"""
fruta_master.py - Monta e exporta o master de um episodio a partir dos clipes do Grok.

  python fruta_master.py <pasta_dos_clipes | montagem.json> --saida <pasta> [opcoes]

O que faz (uma unica codificacao, originais intocados):
  1. ordena os clipes pelo numero (anim01, anim02... ou V01_C03_TAKE01...)
  2. apara silencio morto no inicio/fim de cada clipe (--aparar, padrao ligado)
  3. enquadra 720x1264 (Grok) em 1080x1920 SEM distorcer: escala ate cobrir e recorta o centro
  4. descarta a capa mjpeg embutida, une com corte seco ou transicao (--transicao fade:0.25)
  5. normaliza a voz para -14 LUFS / -1,5 dBTP, H.264 High yuv420p, AAC 48 kHz, faststart
  6. nunca sobrescreve: gera <EP>_MASTER_v001.mp4, v002...
  7. roda o QA de master e grava montagem_usada.json (rastreabilidade)

montagem.json (opcional) define cortes manuais:
  {"episodio": "V01", "fps": 24, "clipes": [{"arquivo": "anim01.mp4", "in": 0.2, "out": 9.4}, ...]}
"""
from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fruta_qa as qa  # noqa: E402

TRANSICOES = {"fade", "fadeblack", "fadewhite", "dissolve", "slideleft", "slideright", "slideup",
              "slidedown", "wipeleft", "wiperight", "smoothleft", "smoothright", "circleopen",
              "circleclose", "zoomin", "radial", "pixelize", "hblur", "squeezeh", "distance"}


def listar(origem: Path) -> tuple[str, float | None, list[dict]]:
    if origem.suffix.lower() == ".json":
        cfg = json.loads(origem.read_text(encoding="utf-8"))
        base = origem.parent
        clipes = [dict(c, arquivo=str((base / c["arquivo"]).resolve())) for c in cfg["clipes"]]
        return cfg.get("episodio", origem.stem), cfg.get("fps"), clipes
    arqs = sorted((p for p in origem.iterdir() if p.suffix.lower() in (".mp4", ".mov")),
                  key=lambda p: (qa.numero(p.stem) or 0, p.name))
    return origem.name, None, [{"arquivo": str(p)} for p in arqs]


def definir_cortes(clipes: list[dict], aparar: bool) -> None:
    for c in clipes:
        info = qa.sonda(Path(c["arquivo"]))
        dur = float(info["format"]["duration"])
        c.setdefault("duracao_original", round(dur, 3))
        if "in" in c and "out" in c:
            continue
        ini, fim = 0.0, dur
        if aparar:
            pcm = qa.audio_pcm(Path(c["arquivo"]))
            a = qa.analisar_audio(pcm) if pcm is not None else {}
            if a and not a.get("sem_som"):
                ini = max(a["primeiro_som"] - 0.12, 0.0) if a["primeiro_som"] > 0.35 else 0.0
                fim = min(a["ultimo_som"] + 0.30, dur) if a["cauda_silencio"] > 0.6 else dur
        c.setdefault("in", round(ini, 3))
        c.setdefault("out", round(fim, 3))


def alinhar_quadros(clipes: list[dict], fps: float) -> None:
    """Cortes em quadro inteiro: video e audio de cada trecho ficam com a mesma duracao (sem dessincronizar)."""
    for c in clipes:
        c["in"] = round(math.floor(c["in"] * fps + 1e-3) / fps, 6)
        c["out"] = round(math.floor(c["out"] * fps + 1e-3) / fps, 6)


def montar_filtro(clipes: list[dict], fps: float, trans: str | None, dur_t: float, resolucao=(1080, 1920)) -> tuple[str, str, str]:
    partes = []
    for i, c in enumerate(clipes):
        partes.append(
            f"[{i}:V:0]trim=start={max(c['in'] - 0.001, 0):.6f}:end={c['out'] - 0.001:.6f},setpts=PTS-STARTPTS,"
            f"scale={resolucao[0]}:{resolucao[1]}:force_original_aspect_ratio=increase:flags=lanczos,crop={resolucao[0]}:{resolucao[1]},"
            f"setsar=1,fps={fps},format=yuv420p[v{i}];"
            f"[{i}:a:0]atrim=start={c['in']}:end={c['out']},asetpts=PTS-STARTPTS,"
            f"aresample=48000,aformat=channel_layouts=stereo[a{i}];")
    n = len(clipes)
    if not trans or n == 1:
        entradas = "".join(f"[v{i}][a{i}]" for i in range(n))
        partes.append(f"{entradas}concat=n={n}:v=1:a=1[vc][ac];")
    else:
        durs = [c["out"] - c["in"] for c in clipes]
        vprev, aprev, off = "v0", "a0", 0.0
        for i in range(1, n):
            off += durs[i - 1] - dur_t
            vo, ao = f"vx{i}", f"ax{i}"
            partes.append(f"[{vprev}][v{i}]xfade=transition={trans}:duration={dur_t}:offset={off:.3f}[{vo}];")
            partes.append(f"[{aprev}][a{i}]acrossfade=d={dur_t}[{ao}];")
            vprev, aprev = vo, ao
        partes.append(f"[{vprev}]format=yuv420p[vc];[{aprev}]anull[ac];")
    partes.append("[ac]loudnorm=I=-14:TP=-1.5:LRA=11[af]")
    return "".join(partes), "[vc]", "[af]"


def proximo_nome(pasta: Path, ep: str) -> Path:
    k = 1
    while (pasta / f"{ep}_MASTER_v{k:03d}.mp4").exists():
        k += 1
    return pasta / f"{ep}_MASTER_v{k:03d}.mp4"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("origem", help="pasta com clipes ou montagem.json")
    ap.add_argument("--saida", required=True, help="pasta de exportacao")
    ap.add_argument("--episodio", help="nome do episodio (ex.: V01)")
    ap.add_argument("--fps", type=float, help="cadencia de saida (padrao: a do 1o clipe, ex.: 24)")
    ap.add_argument("--transicao", help="ex.: fade:0.25 (padrao: corte seco)")
    ap.add_argument("--sem-aparar", action="store_true", help="nao aparar silencio inicial/final")
    ap.add_argument("--resolucao", type=qa.parse_resolucao, default=(1080, 1920), help="Ex.: 1920x1080 para gameplay")
    ap.add_argument("--alvo", default=None, help="duracao alvo em s")
    ap.add_argument("--simular", action="store_true", help="so mostra cortes e comando")
    a = ap.parse_args()
    qa.checar_ferramentas()

    ep, fps_cfg, clipes = listar(Path(a.origem))
    ep = a.episodio or ep
    if not ep or Path(ep).name != ep or ep in {".",".."} or any(c in ep for c in "/\\:"):
        sys.exit("Use apenas um nome de episódio, sem caminho.")
    if not clipes:
        sys.exit("Nenhum clipe encontrado.")
    definir_cortes(clipes, not a.sem_aparar)
    fps = a.fps or fps_cfg
    if not fps:
        v = [s for s in qa.sonda(Path(clipes[0]["arquivo"]))["streams"] if s["codec_type"] == "video"][0]
        fps = round(qa.fracao(v.get("avg_frame_rate")) or 24, 3)
    alinhar_quadros(clipes, fps)
    trans, dur_t = None, 0.0
    if a.transicao:
        nome, _, d = a.transicao.partition(":")
        if nome not in TRANSICOES:
            sys.exit(f"Transicao desconhecida: {nome}. Opcoes: {', '.join(sorted(TRANSICOES))}")
        trans, dur_t = nome, float(d or 0.25)

    total = sum(c["out"] - c["in"] for c in clipes) - dur_t * (len(clipes) - 1)
    print(f"{ep}: {len(clipes)} clipes, {fps} fps, duracao prevista {total:.1f} s")
    for c in clipes:
        print(f"  {Path(c['arquivo']).name}: {c['in']:.2f} -> {c['out']:.2f} s (de {c['duracao_original']:.2f})")
    alvo = qa.parse_alvo(a.alvo)
    if alvo and not alvo[0] <= total <= alvo[1]:
        print(f"ATENCAO: fora do alvo editorial {a.alvo} s.")

    saida = Path(a.saida)
    saida.mkdir(parents=True, exist_ok=True)
    destino = proximo_nome(saida, ep)
    filtro, vmap, amap = montar_filtro(clipes, fps, trans, dur_t, a.resolucao)
    cmd = ["ffmpeg", "-hide_banner", "-n"]
    for c in clipes:
        cmd += ["-i", c["arquivo"]]
    gop = int(round(fps * 2))
    cmd += ["-filter_complex", filtro, "-map", vmap, "-map", amap,
            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "slow", "-profile:v", "high", "-crf", "18",
            "-maxrate", "16M", "-bufsize", "32M", "-g", str(gop), "-bf", "0",  # B-frames sem editlist atrasam o video 83 ms
             "-x264-params", "open-gop=0",
            "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv",
            "-c:a", "aac", "-profile:a", "aac_low", "-ar", "48000", "-ac", "2", "-b:a", "192k",
            "-movflags", "+faststart", "-use_editlist", "0", str(destino)]
    if a.simular:
        print(" ".join(f'"{x}"' if " " in x else x for x in cmd))
        return
    print(f"exportando {destino.name} ...", flush=True)
    r = subprocess.run(cmd, capture_output=True)
    if r.returncode != 0:
        sys.exit(qa.txt(r.stderr)[-2000:])
    (saida / f"{destino.stem}_montagem_usada.json").write_text(json.dumps(
        {"episodio": ep, "fps": fps, "transicao": a.transicao, "clipes": clipes}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    pasta_qa = saida / f"{destino.stem}_qa"
    d = qa.qa_video(destino, pasta_qa, eh_master=True, alvo=alvo, resolucao=a.resolucao)
    out = qa.salvar({"modo": "master", "itens": [d], "resumo": {"veredito": d["veredito"]}}, pasta_qa,
                    f"master {destino.name}")
    print(out.read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
