"""Monta vídeo de imagens com voz, extrai quadros e verifica o master localmente."""
import argparse
import json
import math
import subprocess
import sys
import tempfile
from pathlib import Path


def ff(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error", "-n", *map(str, args)], check=True)


def sondar(arquivo):
    return json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-of", "json",
                      "-show_streams", "-show_format", str(arquivo)]))


def montar(plano, saida):
    dados = json.loads(plano.read_text(encoding="utf-8-sig"))
    w, h = dados.get("resolucao", [1080, 1920])
    fps = dados.get("fps", 30)
    if not all(type(n) is int and 0 < n <= 8192 and n % 2 == 0 for n in (w, h)) or not 1 <= fps <= 120:
        raise ValueError("Confira a resolução par e a taxa de quadros (1–120).")
    voz = plano.parent / dados["voz"]
    duracao = float(sondar(voz)["format"]["duration"])
    if not dados["cenas"]:
        raise ValueError("Inclua pelo menos uma cena.")
    if saida.exists():
        raise FileExistsError(saida)
    with tempfile.TemporaryDirectory(dir=saida.resolve().parent) as pasta:
        tmp = Path(pasta)
        total = 0
        partes = []
        for i, cena in enumerate(dados["cenas"]):
            tempo = float(cena["segundos"])
            if not math.isfinite(tempo) or tempo <= 0:
                raise ValueError("Duração inválida.")
            quadros = max(1, round(tempo * fps))
            total += quadros
            nome = f"cena{i}.mp4"
            filtro = f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1"
            ff("-loop", 1, "-framerate", fps, "-i", plano.parent / cena["imagem"], "-frames:v", quadros,
               "-an", "-vf", filtro, "-pix_fmt", "yuv420p", "-c:v", "libx264", tmp / nome)
            partes.append("file " + nome)
        if duracao > total / fps + 0.1:
            raise ValueError("A voz excede o vídeo. Ajuste os tempos para preservar o fim da fala.")
        lista = tmp / "cenas.txt"
        lista.write_text("\n".join(partes), encoding="ascii")
        master = tmp / "master.mp4"
        ff("-f", "concat", "-safe", 1, "-i", lista, "-i", voz, "-map", "0:v", "-map", "1:a:0",
           "-c:v", "copy", "-af", "apad", "-t", total/fps, "-c:a", "aac", "-movflags", "+faststart", master)
        with saida.open("xb") as dest, master.open("rb") as src:
            import shutil
            shutil.copyfileobj(src, dest)


def previa(arquivo, pasta):
    tempo = float(sondar(arquivo)["format"]["duration"])
    pasta.mkdir(parents=True, exist_ok=True)
    for i, pos in enumerate((0.05, 0.30, 0.55, 0.80)):
        ff("-ss", tempo * pos, "-i", arquivo, "-frames:v", 1, "-vf", "scale=390:-2", pasta / f"quadro-{i+1}.jpg")


def verificar(arquivo):
    dados = sondar(arquivo)
    streams = dados["streams"]
    if not all(any(s["codec_type"] == tipo for s in streams) for tipo in ("video", "audio")):
        raise ValueError("O master deve conter imagem e áudio.")
    ff("-xerror", "-i", arquivo, "-map", "0:v:0", "-map", "0:a:0", "-f", "null", "-")
    analise = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(arquivo), "-vn",
        "-af", "ebur128=peak=true", "-f", "null", "-"], check=True, stderr=subprocess.PIPE, text=True, errors="replace")
    print(json.dumps([dict((k,s[k]) for k in ("codec_name","width","height","avg_frame_rate","sample_rate") if k in s) for s in streams], indent=2))
    print("Duração (s):", dados["format"]["duration"])
    print(analise.stderr.rsplit("Summary:", 1)[-1].strip())
    print("Decodificação concluída. Conferir volume, sincronismo e conteúdo no celular.")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest="acao", required=True)
    for nome, campos in (("montar", ["plano", "saida"]), ("previa", ["arquivo", "pasta"]), ("verificar", ["arquivo"])):
        cmd = subs.add_parser(nome)
        for campo in campos:
            cmd.add_argument(campo, type=Path)
    args = vars(p.parse_args())
    acao = args.pop("acao")
    try:
        {"montar": montar, "previa": previa, "verificar": verificar}[acao](**args)
    except KeyError as erro:
        sys.exit(f"Dados obrigatórios ausentes: {erro}")
    except (ValueError, OSError, subprocess.CalledProcessError) as erro:
        sys.exit(f"Falha em {acao}: {erro}")
