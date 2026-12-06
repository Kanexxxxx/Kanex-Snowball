"""Cenário com dados do próprio canal na mesma moeda e período."""
import argparse
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("--views-engajadas", type=int, required=True)
p.add_argument("--rpm", type=float, required=True)
p.add_argument("--custo", type=float, default=0)
a = p.parse_args()
if min(a.views_engajadas, a.rpm, a.custo) < 0:
    p.error("Informe valores positivos ou zero.")
receita = a.views_engajadas * a.rpm / 1000
print(f"Receita estimada: {receita:.2f} | Após custo informado: {receita-a.custo:.2f}")
