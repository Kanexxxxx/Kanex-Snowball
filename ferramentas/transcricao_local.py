"""Transcreve áudio autorizado com o filtro Whisper do FFmpeg e modelo já baixado."""
import argparse
import json
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import time


def valor_filtro(valor):
    interno = re.sub(r"([\\:'])",r"\\\1",valor)
    return "'" + interno.replace("'","'\\''") + "'"


def transcrever(entrada, modelo, saida, idioma="pt", gpu=False, formato="srt"):
    entrada, modelo, saida = entrada.resolve(), modelo.resolve(), saida.resolve()
    if not all(p.is_file() for p in (entrada,modelo)) or modelo.suffix.lower() != ".bin":
        raise ValueError("Informe um áudio autorizado e um checkpoint ggml .bin já presente.")
    if formato not in {"srt","json"} or not re.fullmatch(r"[a-z]{2,3}|auto",idioma):
        raise ValueError("Formato de saída ou idioma inválido.")
    if saida.exists():
        raise FileExistsError("A saída já existe.")
    ffmpeg=shutil.which("ffmpeg")
    if not ffmpeg:
        raise ValueError("FFmpeg precisa estar no PATH.")
    ajuda=subprocess.check_output([ffmpeg,"-hide_banner","-h","filter=whisper"],timeout=10)
    if b"Filter whisper" not in ajuda:
        raise ValueError("O FFmpeg instalado precisa oferecer o filtro whisper.")
    saida.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(dir=saida.parent) as temp:
        nome="resultado."+formato
        filtro=(f"whisper=model={valor_filtro(modelo.as_posix())}:language={idioma}"
                f":use_gpu={int(gpu)}:queue=20:destination={nome}:format={formato}")
        subprocess.run([ffmpeg,"-nostdin","-v","error","-protocol_whitelist","file,pipe","-i",str(entrada),
                        "-map","0:a:0","-vn","-af",filtro,"-f","null","-"],cwd=temp,timeout=1800,check=True)
        pronto=Path(temp)/nome
        if not pronto.is_file() or not pronto.stat().st_size:
            raise ValueError("A transcrição não detectou fala.")
        with pronto.open("rb") as fonte, saida.open("xb") as dest:
            shutil.copyfileobj(fonte,dest)


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("entrada",type=Path)
    p.add_argument("modelo",type=Path)
    p.add_argument("saida",type=Path)
    p.add_argument("--idioma",default="pt")
    p.add_argument("--gpu",action="store_true")
    a=p.parse_args()
    if a.saida.suffix.lower()!=".srt":
        p.error("A saída deve ter extensão SRT.")
    inicio=time.perf_counter()
    try:
        transcrever(a.entrada,a.modelo,a.saida,a.idioma,a.gpu)
    except (OSError,ValueError,subprocess.SubprocessError) as erro:
        p.error(str(erro))
    print(json.dumps({"saida":a.saida.name,"idioma":a.idioma,
                      "tempo_s":round(time.perf_counter()-inicio,3),"revisao":"pendente"},ensure_ascii=True))
