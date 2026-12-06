#!/usr/bin/env python3
"""
fruta_creditos.py - Livro-caixa de geracoes (Grok, Flow, Higgsfield...) e orcamento antes de gastar.

  python fruta_creditos.py registrar --ep V01 --cena 3 --tipo video --ferramenta grok --duracao 10 \
         --resultado REPROVADO --causa "fala trocada" [--custo 1] [--saldo-antes 62] [--saldo-depois 61]
  python fruta_creditos.py resumo [--ep V01]
  python fruta_creditos.py orcamento --ep V02 --imagens 16 --clipes 16 [--duracao 10]

Grava em controle/creditos.csv (nunca apaga linhas). O orcamento usa a taxa real de
retrabalho medida no historico (tentativas por cena aprovada); sem historico usa 1,5.
Custo e saldo sao opcionais: a interface do Grok nao mostra preco por geracao, entao o
minimo e contar tentativas e segundos pedidos. Nao estimar consumo como se fosse medido.
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import sys
from collections import defaultdict
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

ARQ = Path.cwd() / "controle" / "creditos.csv"
CAMPOS = ["data_hora", "episodio", "cena", "tipo", "ferramenta", "modo", "duracao_s", "resultado",
          "causa", "custo", "saldo_antes", "saldo_depois", "arquivo", "obs"]


def ler() -> list[dict]:
    if not ARQ.exists():
        return []
    with ARQ.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def registrar(a) -> None:
    ARQ.parent.mkdir(parents=True, exist_ok=True)
    novo = not ARQ.exists()
    with ARQ.open("a", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=CAMPOS)
        if novo:
            w.writeheader()
        w.writerow({"data_hora": dt.datetime.now().strftime("%Y-%m-%d %H:%M"), "episodio": a.ep,
                    "cena": a.cena, "tipo": a.tipo, "ferramenta": a.ferramenta, "modo": a.modo or "",
                    "duracao_s": a.duracao or "", "resultado": a.resultado.upper(), "causa": a.causa or "",
                    "custo": a.custo if a.custo is not None else "", "saldo_antes": a.saldo_antes or "",
                    "saldo_depois": a.saldo_depois or "", "arquivo": a.arquivo or "", "obs": a.obs or ""})
    print(f"registrado em {ARQ}")


def taxa_retrabalho(linhas: list[dict], tipo: str) -> float | None:
    por_cena = defaultdict(lambda: [0, 0])
    for l in linhas:
        if l["tipo"] != tipo:
            continue
        k = (l["episodio"], l["cena"])
        por_cena[k][0] += 1
        por_cena[k][1] += l["resultado"] == "APROVADO"
    aprovadas = [v[0] for v in por_cena.values() if v[1]]
    return sum(aprovadas) / len(aprovadas) if aprovadas else None


def resumo(a) -> None:
    linhas = [l for l in ler() if not a.ep or l["episodio"] == a.ep]
    if not linhas:
        print("Sem registros ainda.")
        return
    grupos = defaultdict(list)
    for l in linhas:
        grupos[(l["episodio"], l["tipo"])].append(l)
    print(f"{'episodio':10} {'tipo':7} {'tentativas':>10} {'aprovadas':>9} {'reprov.':>7} {'seg pedidos':>11} {'custo':>7}")
    for (ep, tipo), ls in sorted(grupos.items()):
        ap = sum(l["resultado"] == "APROVADO" for l in ls)
        rp = sum(l["resultado"] == "REPROVADO" for l in ls)
        seg = sum(float(l["duracao_s"] or 0) for l in ls)
        custo = sum(float(l["custo"] or 0) for l in ls)
        print(f"{ep:10} {tipo:7} {len(ls):>10} {ap:>9} {rp:>7} {seg:>11.0f} {custo:>7.1f}")
    causas = defaultdict(int)
    for l in linhas:
        if l["resultado"] != "APROVADO" and l["causa"]:
            causas[l["causa"].strip().lower()] += 1
    if causas:
        print("\nCausas de retrabalho (corrigir na origem):")
        for c, n in sorted(causas.items(), key=lambda x: -x[1])[:10]:
            print(f"  {n}x {c}")
    for tipo in ("imagem", "video"):
        t = taxa_retrabalho(linhas, tipo)
        if t:
            print(f"Tentativas por {tipo} aprovado: {t:.2f}")


def orcamento(a) -> None:
    linhas = ler()
    ti = taxa_retrabalho(linhas, "imagem") or 1.5
    tv = taxa_retrabalho(linhas, "video") or 1.5
    fonte = "historico" if linhas else "padrao (sem historico)"
    gi, gv = a.imagens * ti, a.clipes * tv
    print(f"Orcamento {a.ep} ({fonte}):")
    print(f"  imagens: {a.imagens} cenas x {ti:.2f} = ~{gi:.0f} geracoes (Grok gera x2 por envio: ~{gi / 2:.0f} envios)")
    print(f"  clipes:  {a.clipes} cenas x {tv:.2f} = ~{gv:.0f} geracoes de {a.duracao} s = ~{gv * a.duracao:.0f} s pedidos")
    print("  Antes de gerar: anotar o % de uso em Configuracoes > Uso do Grok e pedir aprovacao se passar do teto.")
    print("  Regra: so animar imagem que passou no QA de imagem; testar 1 clipe antes do lote.")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("registrar")
    r.add_argument("--ep", required=True)
    r.add_argument("--cena", required=True)
    r.add_argument("--tipo", required=True, choices=["imagem", "video", "audio", "prancha", "upscale", "outro"])
    r.add_argument("--ferramenta", default="grok")
    r.add_argument("--modo", help="ex.: Qualidade 2.0 x2 / 720p 10s")
    r.add_argument("--duracao", type=float)
    r.add_argument("--resultado", required=True, choices=["APROVADO", "CORRIGIR", "REPROVADO", "aprovado", "corrigir", "reprovado"])
    r.add_argument("--causa")
    r.add_argument("--custo", type=float)
    r.add_argument("--saldo-antes")
    r.add_argument("--saldo-depois")
    r.add_argument("--arquivo")
    r.add_argument("--obs")
    s = sub.add_parser("resumo")
    s.add_argument("--ep")
    o = sub.add_parser("orcamento")
    o.add_argument("--ep", required=True)
    o.add_argument("--imagens", type=int, required=True)
    o.add_argument("--clipes", type=int, required=True)
    o.add_argument("--duracao", type=int, default=10)
    a = ap.parse_args()
    {"registrar": registrar, "resumo": resumo, "orcamento": orcamento}[a.cmd](a)


if __name__ == "__main__":
    main()
