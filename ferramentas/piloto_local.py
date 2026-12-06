"""Renderiza e confere um piloto técnico sem conta, rede, imagens prontas ou GPU."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

p = argparse.ArgumentParser(description=__doc__)
p.add_argument("destino", type=Path, help="Pasta nova para o teste técnico")
a = p.parse_args()
a.destino.mkdir(parents=True, exist_ok=False)
def ff(*args):
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-nostdin", "-n", *map(str,args)], check=True)
for i, cor in enumerate(("teal", "darkorange")):
    ff("-f", "lavfi", "-i", f"color=c={cor}:s=180x320", "-frames:v", 1, a.destino/f"cena{i}.png")
ff("-f","lavfi","-i","sine=frequency=440:duration=2","-af","volume=0.25",a.destino/"teste.wav")
plano = {"resolucao":[180,320],"fps":24,"voz":"teste.wav","cenas":[{"imagem":f"cena{i}.png","segundos":1} for i in range(2)]}
arquivo = a.destino/"plano.json"
arquivo.write_text(json.dumps(plano),encoding="utf-8")
comando = [sys.executable, str(Path(__file__).with_name("midia.py"))]
video = a.destino/"piloto.mp4"
for args in (["montar",arquivo,video], ["previa",video,a.destino/"quadros"], ["verificar",video]):
    subprocess.run(comando + args, check=True)
print("Piloto técnico de dois segundos:",video)
