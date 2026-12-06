"""Mistura um efeito local autorizado à narração sem alterar o original."""
import argparse
import subprocess
p = argparse.ArgumentParser(description=__doc__)
for nome in ("voz", "efeito", "saida"):
    p.add_argument(nome)
p.add_argument("--segundo", type=float, required=True)
p.add_argument("--ganho", type=float, default=0.25)
a = p.parse_args()
if a.segundo < 0 or not 0 <= a.ganho <= 1:
    p.error("Tempo >= 0 e ganho entre 0 e 1.")
filtro = f"[1:a]volume={a.ganho},adelay={round(a.segundo*1000)}:all=1[s];[0:a][s]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.89"
subprocess.run(["ffmpeg","-nostdin","-n","-i",a.voz,"-i",a.efeito,"-filter_complex",filtro,a.saida], check=True)
