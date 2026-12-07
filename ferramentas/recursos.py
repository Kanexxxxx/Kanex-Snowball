"""Localiza recursos e instala somente os pacotes escolhidos dentro de um projeto."""
import argparse
import csv
import json
import re
import shutil
import tempfile
import unicodedata
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
NOME = re.compile(r"[a-z0-9-]+")


def pacotes():
    return sorted(p.stem for p in (KIT / "pacotes").glob("*.txt"))


def componentes(pacote):
    if not NOME.fullmatch(pacote) or pacote not in pacotes():
        raise ValueError(f"Pacote indisponível: {pacote}")
    lista = KIT / "pacotes" / (pacote + ".txt")
    skills = [line.strip() for line in lista.read_text(encoding="utf-8-sig").splitlines()
              if line.strip() and not line.lstrip().startswith("#")]
    mapa = KIT / "pacotes/agentes.json"
    agentes = json.loads(mapa.read_text(encoding="utf-8")).get(pacote, []) if mapa.exists() else []
    resultado = []
    for nome in skills:
        if not NOME.fullmatch(nome):
            raise ValueError(f"Skill inválida: {nome}")
        origem = KIT / "skills" / nome
        if not (origem / "SKILL.md").is_file() or not (origem / "LICENSE").is_file():
            raise ValueError(f"Skill incompleta: {nome}")
        resultado.append((origem, Path(".claude/skills") / nome))
    for nome in agentes:
        if not NOME.fullmatch(nome):
            raise ValueError(f"Agente inválido: {nome}")
        origem = KIT / "recursos/agentes" / (nome + ".md")
        if not origem.is_file():
            raise ValueError(f"Agente indisponível: {nome}")
        resultado.append((origem, Path(".claude/agents") / origem.name))
    return resultado


def instalar(destino, pacote, simular=False):
    destino = destino.resolve()
    if not (destino / ".projeto-diretor").is_file() or destino == KIT:
        raise ValueError("Aponte para uma pasta criada pelo Diretor.")
    for origem, relativo in componentes(pacote):
        alvo = destino / relativo
        if not alvo.resolve().is_relative_to(destino):
            raise ValueError(f"Destino fora do projeto: {relativo}")
        if simular or alvo.exists():
            print(f"{'Existente' if alvo.exists() else 'Planejado'}: {relativo}")
            continue
        alvo.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=alvo.parent) as pasta:
            copia = Path(pasta) / alvo.name
            if origem.is_dir():
                shutil.copytree(origem, copia)
            else:
                shutil.copy2(origem, copia)
            copia.rename(alvo)
        print(f"Instalado: {relativo}")


def normalizar(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().casefold()


def buscar(termo, limite, inventario=False):
    consultas = (normalizar(p) for p in termo.split())
    palavras = tuple(p for p in consultas if p)
    if not palavras:
        raise ValueError("Informe um termo de busca.")
    if inventario:
        fonte = KIT / "recursos/inventario-nomes.csv"
        if not fonte.is_file():
            raise ValueError("Inventário ausente na cópia seletiva. Abra recursos/inventario-nomes.csv no GitHub.")
        with fonte.open(encoding="utf-8", newline="") as arquivo:
            dados = [{"nome": r["nome"], "categoria": r["tipo"], "uso": r["estado"],
                      "fonte": "recursos/inventario-nomes.csv"} for r in csv.DictReader(arquivo)]
    else:
        dados = json.loads((KIT / "recursos/indice.json").read_text(encoding="utf-8"))
    encontrados = 0
    for item in dados:
        texto = normalizar(" ".join((item["nome"], item["categoria"], item["uso"])))
        if all(p in texto for p in palavras):
            print(f"{item['nome']} | {item['categoria']} | {item['uso']} | {item['fonte']}")
            encontrados += 1
            if encontrados == limite:
                return
    if not encontrados:
        print("Sem correspondência. Use docs/22-pesquisar-ferramentas.md para buscar uma fonte oficial.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest="comando", required=True)
    subs.add_parser("pacotes")
    b = subs.add_parser("buscar")
    b.add_argument("termo")
    b.add_argument("--limite", type=int, choices=range(1, 51), default=10, metavar="1-50")
    b.add_argument("--inventario", action="store_true", help="busca nomes de referência, ainda não verificados")
    i = subs.add_parser("instalar")
    i.add_argument("projeto", type=Path)
    i.add_argument("pacote")
    i.add_argument("--simular", action="store_true")
    a = p.parse_args()
    try:
        if a.comando == "buscar":
            buscar(a.termo, a.limite, a.inventario)
        elif a.comando == "pacotes":
            print("\n".join(pacotes()))
        else:
            instalar(a.projeto, a.pacote, a.simular)
    except (OSError, ValueError) as erro:
        p.error(str(erro))


if __name__ == "__main__":
    main()
