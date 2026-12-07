"""Produz uma prova local de voz com Kokoro ONNX e arquivos já autorizados."""
import argparse
from importlib.metadata import version
import json
import math
from pathlib import Path
import time


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--modelo",required=True,type=Path)
    p.add_argument("--vozes",required=True,type=Path)
    p.add_argument("--roteiro",required=True,type=Path,help="Texto UTF-8 com a fala a testar")
    p.add_argument("--saida",required=True,type=Path)
    p.add_argument("--voz",required=True)
    p.add_argument("--idioma",default="pt-br")
    p.add_argument("--velocidade",type=float,default=1)
    a=p.parse_args()
    if not 0.5 <= a.velocidade <= 2.0:
        p.error("A velocidade precisa estar entre 0,5 e 2.")
    if a.saida.suffix.lower() != ".wav" or a.saida.exists():
        p.error("Informe um caminho WAV ainda livre.")
    if (a.modelo.suffix.lower() != ".onnx" or a.vozes.suffix.lower() not in {".bin",".npz"}
            or a.roteiro.suffix.lower() != ".txt"
            or not all(x.is_file() for x in (a.modelo,a.vozes,a.roteiro))):
        p.error("Use um ONNX, um arquivo de vozes e um roteiro TXT existentes.")
    if a.roteiro.stat().st_size > 8000:
        p.error("Use uma frase ou um parágrafo para a prova.")
    texto=a.roteiro.read_text(encoding="utf-8-sig").strip()
    if not texto:
        p.error("O roteiro da prova está vazio.")
    try:
        from kokoro_onnx import Kokoro
        import soundfile
    except ImportError as erro:
        p.error(f"Prepare kokoro-onnx e soundfile no Python do projeto: {erro}.")
    inicio=time.perf_counter()
    motor=Kokoro(str(a.modelo),str(a.vozes))
    amostras, taxa=motor.create(texto,voice=a.voz,speed=a.velocidade,lang=a.idioma)
    pico=max((abs(float(v)) for v in amostras),default=0)
    if not amostras.size or not math.isfinite(pico) or pico <= 0 or taxa <= 0:
        p.error("O modelo não produziu um sinal de prova válido.")
    a.saida.parent.mkdir(parents=True,exist_ok=True)
    with a.saida.open("xb") as destino:
        soundfile.write(destino,amostras*min(1,0.9/pico),taxa,format="WAV",subtype="PCM_16")
    print(json.dumps({"executor":"kokoro-onnx","versao":version("kokoro-onnx"),"voz":a.voz,
                      "idioma":a.idioma,"taxa_hz":taxa,"duracao_s":round(len(amostras)/taxa,3),
                      "tempo_s":round(time.perf_counter()-inicio,3),"revisao_de_fala":"pendente"},ensure_ascii=True))


if __name__=="__main__":
    main()
