"""Confere as evidências do piloto editorial em 3 camadas antes de renderizar ou entregar.

Camada 1: Validação técnica por código (assinatura binária real, decodificação, hashes, formato).
Camada 2: Revisão especializada (amostras, relatório visual, legenda sincronizada, audição).
Camada 3: Aprovação humana explícita (nunca inferida automaticamente).
"""
import argparse
import hashlib
import json
import re
import struct
import subprocess
import wave
from fractions import Fraction
from pathlib import Path

EXT_IMAGEM = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}
EXT_AUDIO = {".wav", ".mp3", ".flac", ".ogg", ".m4a", ".aac"}
EXT_VIDEO = {".mp4", ".mov", ".webm", ".mkv"}


def ler(arquivo):
    return json.loads(arquivo.read_text(encoding="utf-8-sig"))


def sha256_arquivo(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as fp:
        for bloco in iter(lambda: fp.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def arquivo_local(raiz: Path, caminho):
    if not isinstance(caminho, str) or not caminho or Path(caminho).is_absolute():
        return None
    arquivo = (raiz / caminho).resolve()
    return arquivo if arquivo.is_relative_to(raiz) and arquivo.is_file() and arquivo.stat().st_size > 0 else None


def validar_imagem_real(caminho: Path) -> tuple[bool, str]:
    """Valida assinatura binária e estrutura mínima de imagem; recusa texto renomeado."""
    ext = caminho.suffix.lower()
    if ext not in EXT_IMAGEM:
        return False, f"Extensão não reconhecida como imagem real: {caminho.name}"
    dados = caminho.read_bytes()
    if ext == ".png":
        if len(dados) < 24 or dados[:8] != b"\x89PNG\r\n\x1a\n" or dados[12:16] != b"IHDR":
            return False, f"Arquivo PNG inválido ou corrompido: {caminho.name}"
        largura, altura = struct.unpack(">II", dados[16:24])
        if largura == 0 or altura == 0 or b"IEND" not in dados[-16:]:
            return False, f"Dimensões ou fechamento IEND inválidos no PNG: {caminho.name}"
        return True, f"PNG {largura}x{altura}"
    if ext in {".jpg", ".jpeg"}:
        if len(dados) < 4 or not dados.startswith(b"\xff\xd8\xff") or not dados.endswith(b"\xff\xd9"):
            return False, f"Arquivo JPEG inválido ou truncado: {caminho.name}"
        return True, "JPEG válido"
    if ext == ".webp":
        if len(dados) < 12 or dados[:4] != b"RIFF" or dados[8:12] != b"WEBP":
            return False, f"Arquivo WebP inválido: {caminho.name}"
        return True, "WebP válido"
    if ext == ".bmp":
        if len(dados) < 26 or dados[:2] != b"BM":
            return False, f"Arquivo BMP inválido: {caminho.name}"
        return True, "BMP válido"
    return False, f"Formato de imagem não validado: {caminho.name}"


def validar_audio_real(caminho: Path) -> tuple[bool, str]:
    """Valida assinatura binária/estrutura real de áudio; recusa texto renomeado."""
    ext = caminho.suffix.lower()
    if ext not in EXT_AUDIO:
        return False, f"Extensão não reconhecida como áudio real: {caminho.name}"
    dados = caminho.read_bytes()
    if ext == ".wav":
        try:
            with wave.open(str(caminho), "rb") as w:
                canais = w.getnchannels()
                taxa = w.getframerate()
                quadros = w.getnframes()
                if canais <= 0 or taxa <= 0 or quadros <= 0:
                    return False, f"Arquivo WAV sem amostras válidas: {caminho.name}"
                return True, f"WAV {canais}ch {taxa}Hz {quadros} quadros"
        except (wave.Error, EOFError, OSError):
            return False, f"Arquivo WAV inválido ou corrompido: {caminho.name}"
    if ext == ".mp3":
        if len(dados) >= 3 and (dados[:3] == b"ID3" or (dados[0] == 0xFF and (dados[1] & 0xE0) == 0xE0)):
            return True, "MP3 com cabeçalho válido"
        return False, f"Arquivo MP3 inválido: {caminho.name}"
    if ext == ".flac":
        if dados.startswith(b"fLaC"):
            return True, "FLAC válido"
        return False, f"Arquivo FLAC inválido: {caminho.name}"
    if ext == ".ogg":
        if dados.startswith(b"OggS"):
            return True, "OGG válido"
        return False, f"Arquivo OGG inválido: {caminho.name}"
    if ext in {".m4a", ".aac"}:
        if len(dados) >= 12 and (dados[4:8] == b"ftyp" or (dados[0] == 0xFF and (dados[1] & 0xF0) == 0xF0)):
            return True, "AAC/M4A válido"
        return False, f"Arquivo AAC/M4A inválido: {caminho.name}"
    return False, f"Formato de áudio não validado: {caminho.name}"


def validar_video_assinatura(caminho: Path) -> tuple[bool, str]:
    ext = caminho.suffix.lower()
    if ext not in EXT_VIDEO:
        return False, f"Extensão não reconhecida como vídeo: {caminho.name}"
    cab = caminho.read_bytes()[:16]
    if ext in {".mp4", ".mov"} and len(cab) >= 8 and cab[4:8] == b"ftyp":
        return True, "Container MP4/MOV com box ftyp"
    if ext in {".webm", ".mkv"} and cab.startswith(b"\x1a\x45\xdf\xa3"):
        return True, "Container EBML WebM/MKV"
    return False, f"Assinatura de vídeo inválida ou corrompida: {caminho.name}"


def validar_relatorio_texto(caminho: Path, nome_campo: str) -> str | None:
    try:
        conteudo = caminho.read_text(encoding="utf-8-sig").strip()
    except OSError:
        return f"Não foi possível ler o relatório de {nome_campo}."
    if len(conteudo) < 12:
        return f"O relatório de {nome_campo} está vazio ou insuficiente (mínimo 12 caracteres úteis)."
    return None


def verificar_hashes_revisados(raiz: Path, ficha: dict, erros: list[str]) -> None:
    hashes = ficha.get("hashes_revisados")
    if hashes is None:
        return
    if not isinstance(hashes, dict):
        erros.append("hashes_revisados precisa ser um objeto {caminho_relativo: sha256}.")
        return
    for rel, esperado in hashes.items():
        if not isinstance(esperado, str) or not re.fullmatch(r"[0-9a-f]{64}", esperado.lower()):
            erros.append(f"Hash SHA-256 inválido para {rel} em hashes_revisados.")
            continue
        arq = arquivo_local(raiz, rel)
        if arq is None:
            erros.append(f"Artefato listado em hashes_revisados ausente ou fora do projeto: {rel}")
            continue
        atual = sha256_arquivo(arq)
        if atual != esperado.lower():
            erros.append(
                f"Arquivo alterado após a revisão registrada ({rel}): hash atual diverge do aprovado."
            )


def verificar(raiz: Path, ficha: dict, fase: str):
    erros: list[str] = []
    avisos: list[str] = []
    revisao = ficha.get("revisao_biblioteca", "")
    estado = arquivo_local(raiz, ".agente-local/ativacao.json")
    if estado is None:
        erros.append("Ativação local ausente. Use biblioteca.py ativar.")
    else:
        ativado = ler(estado)
        if not isinstance(revisao, str) or not re.fullmatch("[a-f0-9]{40}", revisao) or revisao != ativado.get("revisao"):
            erros.append("A revisão precisa corresponder ao registro de ativação.")
        for chave in ("diagnostico", "skills"):
            if not ativado.get(chave):
                erros.append(f"Ativação não registrou {chave}.")

    ref = ficha.get("referencia", {})
    modo = ref.get("modo")
    if modo == "observada":
        if not ref.get("url") or not arquivo_local(raiz, ref.get("analise")):
            erros.append("Informe a origem e a ficha da referência observada.")
        quadros = ref.get("quadros", [])
        if (
            not isinstance(quadros, list)
            or len(quadros) < 3
            or not all(arquivo_local(raiz, p) for p in quadros)
            or len(set(quadros)) != len(quadros)
        ):
            erros.append("A referência observada exige pelo menos três quadros distintos, com acesso permitido.")
        else:
            hashes_q = set()
            for p in quadros:
                arq_q = arquivo_local(raiz, p)
                ok_img, msg_img = validar_imagem_real(arq_q)
                if not ok_img:
                    erros.append(f"Quadro de referência inválido: {msg_img}")
                hashes_q.add(sha256_arquivo(arq_q))
            if len(hashes_q) < 3:
                erros.append("Quadros reutilizados com outros nomes não comprovam três momentos da referência.")
        if not arquivo_local(raiz, ref.get("fala_ou_transcricao")) and not ref.get("motivo_sem_audio"):
            erros.append("Registre a fala observada, a transcrição ou a lacuna de áudio.")
    elif modo != "dispensada-pelo-criador" or not ref.get("decisao_criador"):
        erros.append("A referência precisa ser observada ou dispensada explicitamente.")

    for campo, erro in (
        ("direcao", "Faltou a direção com proposta própria."),
        ("roteiro", "Faltou o roteiro aprovado para a prova."),
        ("direitos_e_custo", "Faltou a ficha de origem, custo e direitos."),
    ):
        arq = arquivo_local(raiz, ficha.get(campo))
        if not arq:
            erros.append(erro)
        else:
            err_txt = validar_relatorio_texto(arq, campo)
            if err_txt:
                erros.append(err_txt)

    amostra_v = arquivo_local(raiz, ficha.get("amostra_visual"))
    if amostra_v is None:
        erros.append("Faltou a prova de uma ação e sua consequência visual.")
    else:
        ext_v = amostra_v.suffix.lower()
        if ext_v in EXT_IMAGEM:
            ok_v, msg_v = validar_imagem_real(amostra_v)
            if not ok_v:
                erros.append(f"Amostra visual rejeitada: {msg_v}")
        elif ext_v in EXT_VIDEO:
            ok_v, msg_v = validar_video_assinatura(amostra_v)
            if not ok_v:
                erros.append(f"Amostra visual rejeitada: {msg_v}")
        else:
            erros.append(
                f"Amostra visual deve ser imagem ou vídeo real ({', '.join(sorted(EXT_IMAGEM | EXT_VIDEO))}), "
                f"não '{amostra_v.name}'."
            )

    amostra_a = arquivo_local(raiz, ficha.get("amostra_de_voz"))
    if amostra_a is None:
        erros.append("Faltou o áudio da prova de voz.")
    else:
        ok_a, msg_a = validar_audio_real(amostra_a)
        if not ok_a:
            erros.append(f"Amostra de voz rejeitada: {msg_a}")

    for campo in ("recurso_visual", "provedor_voz", "modelo_voz", "idioma", "decisao_editorial"):
        if not str(ficha.get(campo, "")).strip():
            erros.append(f"Registre {campo.replace('_', ' ')} no perfil do piloto.")
    if ficha.get("revisao_da_amostra") != "conferida":
        erros.append("A prova de imagem e voz precisa passar pela revisão de amostra.")

    verificar_hashes_revisados(raiz, ficha, erros)

    if fase == "entrega":
        master = arquivo_local(raiz, ficha.get("master"))
        if master is None or master.suffix.lower() != ".mp4":
            erros.append("Indique o MP4 final dentro do projeto.")
        rel_vis = arquivo_local(raiz, ficha.get("relatorio_visual"))
        if not rel_vis:
            erros.append("Indique a revisão visual do master com tempos e observações.")
        else:
            err_rv = validar_relatorio_texto(rel_vis, "revisão visual")
            if err_rv:
                erros.append(err_rv)
        if ficha.get("visualmente_conferido") is not True:
            erros.append("Confira visual completo antes de entregar como piloto.")
        legenda = ficha.get("legenda", {})
        if legenda.get("modo") not in {
            "captura-do-modelo",
            "alinhamento-verificado",
            "revisao-manual",
            "sem-legenda-aprovado",
        }:
            erros.append("Timestamps por tamanho do texto não comprovam sincronia.")
        if legenda.get("modo") != "sem-legenda-aprovado" and not arquivo_local(raiz, legenda.get("evidencia")):
            erros.append("Registre a evidência de alinhamento ou revisão das legendas.")
        som = ficha.get("revisao_som")
        if som not in {"ouvido-e-conferido", "pendente"}:
            erros.append("Registre estado da audição do master.")
        if som == "pendente":
            avisos.append("Audição editorial pendente. O MP4 só pode ser apresentado como prévia para revisão.")
        elif som == "ouvido-e-conferido":
            rel_aud = arquivo_local(raiz, ficha.get("relatorio_audio"))
            if not rel_aud:
                erros.append("A audição conferida exige registro local dos trechos e problemas.")
            else:
                err_ra = validar_relatorio_texto(rel_aud, "revisão de áudio")
                if err_ra:
                    erros.append(err_ra)
        if master is not None and master.suffix.lower() == ".mp4":
            ok_m, msg_m = validar_video_assinatura(master)
            if not ok_m:
                erros.append(msg_m)
            else:
                medir(master, ficha.get("formato", {}), erros)

    aprov_h = ficha.get("aprovacao_humana", {})
    camadas = {
        "camada_1_tecnica": "aprovada" if not erros else "reprovada",
        "camada_2_revisao_especializada": (
            "reprovada" if erros else ("pendente" if avisos else "conferida")
        ),
        "camada_3_aprovacao_humana": (
            "aprovada"
            if isinstance(aprov_h, dict) and aprov_h.get("aprovado") is True and str(aprov_h.get("aprovado_por", "")).strip()
            else "pendente"
        ),
    }
    return erros, avisos, camadas


def medir(master: Path, formato: dict, erros: list[str]):
    try:
        metadados = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", str(master)],
            timeout=25,
        )
        dados = json.loads(metadados)
        video = next(
            s for s in dados["streams"]
            if s["codec_type"] == "video" and not s.get("disposition", {}).get("attached_pic")
        )
        audio = next(s for s in dados["streams"] if s["codec_type"] == "audio")
        dur = float(dados["format"]["duration"])
        fps = float(Fraction(video["avg_frame_rate"]))
        if not formato or not all(k in formato for k in ("largura", "altura", "fps", "segundos_min", "segundos_max")):
            erros.append("Antes de revisar o MP4, defina largura, altura, FPS e faixa de duração.")
        elif (
            (video.get("width"), video.get("height")) != (formato["largura"], formato["altura"])
            or abs(fps - float(formato["fps"])) > 0.05
            or not formato["segundos_min"] <= dur <= formato["segundos_max"]
        ):
            erros.append("Resolução, FPS ou duração diverge do perfil definido.")
        subprocess.run(
            [
                "ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(master),
                "-map", f"0:{video['index']}", "-map", f"0:{audio['index']}", "-f", "null", "-",
            ],
            check=True,
            timeout=180,
        )
    except (OSError, ValueError, KeyError, StopIteration, subprocess.SubprocessError) as erro:
        erros.append(f"Falha ao conferir as trilhas e decodificação: {type(erro).__name__}.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("fase", choices=["render", "entrega"])
    p.add_argument("ficha", type=Path)
    p.add_argument("--projeto", type=Path, default=Path.cwd())
    a = p.parse_args()
    erros, avisos, camadas = verificar(a.projeto.resolve(), ler(a.ficha), a.fase)
    estado = "corrigir" if erros else "prévia com pendência" if avisos else "evidências presentes"
    print(
        json.dumps(
            {"estado": estado, "camadas": camadas, "erros": erros, "avisos": avisos},
            ensure_ascii=False,
            indent=2,
        )
    )
    raise SystemExit(2 if erros else 3 if avisos else 0)
