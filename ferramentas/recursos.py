"""Localiza recursos e instala somente os pacotes escolhidos dentro de um projeto."""
import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import sys
import tempfile
import uuid
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(KIT))
from core import adaptadores
from setup.biblioteca import busca_ordenada
NOME = re.compile(r"[a-z0-9-]+")


def pacotes():
    return sorted(p.stem for p in (KIT / "pacotes").glob("*.txt"))


def selecionar(tipo, nome):
    if not NOME.fullmatch(nome):
        raise ValueError(f"Nome de recurso inválido: {nome}")
    if tipo == "skill":
        origem = KIT / "skills" / nome
        if not (origem / "SKILL.md").is_file() or not (origem / "LICENSE").is_file():
            raise ValueError(f"Skill incompleta ou ausente: {nome}")
        return origem, Path(".claude/skills") / nome
    origem = KIT / "recursos/agentes" / (nome + ".md")
    if not origem.is_file():
        raise ValueError(f"Agente indisponível: {nome}")
    return origem, Path(".claude/agents") / origem.name


def componentes(pacote):
    if not NOME.fullmatch(pacote) or pacote not in pacotes():
        raise ValueError(f"Pacote indisponível: {pacote}")
    lista = KIT / "pacotes" / (pacote + ".txt")
    skills = [line.strip() for line in lista.read_text(encoding="utf-8-sig").splitlines()
              if line.strip() and not line.lstrip().startswith("#")]
    mapa = KIT / "pacotes/agentes.json"
    agentes = json.loads(mapa.read_text(encoding="utf-8")).get(pacote, []) if mapa.exists() else []
    return [selecionar("skill", nome) for nome in skills] + [selecionar("agente", nome) for nome in agentes]


def projeto_local(destino):
    destino = destino.resolve()
    if not (destino / ".projeto-diretor").is_file() or destino == KIT:
        raise ValueError("Aponte para uma pasta criada pelo Diretor.")
    return destino


def assinaturas(alvo):
    entradas = sorted(alvo.rglob("*")) if alvo.is_dir() else [alvo]
    raiz = alvo.resolve()
    if alvo.is_symlink() or any(p.is_symlink() or not p.resolve().is_relative_to(raiz) for p in entradas):
        raise ValueError(f"Links simbólicos exigem revisão manual: {alvo.name}")
    return {p.relative_to(alvo).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            if p.is_file() else None for p in entradas}


def atualizar_recibo(arquivo, dados):
    with tempfile.NamedTemporaryFile(dir=arquivo.parent, delete=False, mode="w", encoding="utf-8") as fp:
        temporario = Path(fp.name)
        json.dump(dados, fp, indent=2)
    try:
        temporario.replace(arquivo)
    finally:
        temporario.unlink(missing_ok=True)


def pasta_recibos(destino):
    recibos = destino / ".agente-local/instalacoes"
    if not recibos.resolve().is_relative_to(destino):
        raise ValueError("O histórico de instalação precisa ficar dentro do projeto.")
    return recibos


def instalar(destino, pacote, simular=False, tipo=None):
    destino = projeto_local(destino)
    ambiente = adaptadores.ambiente_do_projeto(destino)
    escolhas = [selecionar(tipo, pacote)] if tipo else componentes(pacote)
    instalados = {}
    recibo = pasta_recibos(destino) / (uuid.uuid4().hex + ".json")
    registro = {"recurso":pacote,"revisao":os.environ.get("AGENTE_REVISAO","cópia local"),"arquivos":instalados}
    for origem, canonico in escolhas:
        relativo = adaptadores.destino(ambiente, canonico)
        alvo = destino / relativo
        if not alvo.resolve().is_relative_to(destino):
            raise ValueError(f"Destino fora do projeto: {relativo}")
        if simular or alvo.exists():
            print(f"{'Existente' if alvo.exists() else 'Planejado'}: {relativo}")
            continue
        assinaturas(origem)
        alvo.parent.mkdir(parents=True, exist_ok=True)
        recibo.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=alvo.parent) as pasta:
            copia = Path(pasta) / alvo.name
            if origem.is_dir():
                shutil.copytree(origem, copia)
            else:
                copia.write_text(adaptadores.especialista(origem, ambiente),encoding="utf-8")
            assinatura = assinaturas(copia)
            if alvo.exists():
                raise ValueError(f"O recurso apareceu durante a instalação: {relativo}")
            copia.rename(alvo)
        instalados[relativo.as_posix()] = assinatura
        atualizar_recibo(recibo, registro)
        print(f"Instalado: {relativo}")
    if instalados:
        print(f"Recibo: {recibo.stem}")


def reverter(destino, ident, simular):
    destino=projeto_local(destino)
    if not re.fullmatch(r"[0-9a-f]{32}", ident):
        raise ValueError("Use o identificador do recibo impresso na instalação.")
    recibo=pasta_recibos(destino)/(ident+".json")
    registro=json.loads(recibo.read_text(encoding="utf-8"))
    arquivos=registro["arquivos"]
    for relativo, esperado in list(arquivos.items()):
        partes=Path(relativo).parts
        if len(partes)!=3 or "/".join(partes[:2]) not in adaptadores.DIRETORIOS:
            raise ValueError("O recibo contém um caminho inválido.")
        alvo=destino/relativo
        if not alvo.resolve().is_relative_to(destino) or alvo.is_symlink():
            raise ValueError("O recurso aponta para fora do projeto ou foi substituído por um link.")
        if alvo.exists():
            if assinaturas(alvo)!=esperado:
                print(f"Preservado por ter alterações locais: {relativo}")
                continue
            print(f"{'Removeria' if simular else 'Removendo'}: {relativo}")
            if not simular:
                if alvo.is_dir():
                    for p in sorted(alvo.rglob("*"),key=lambda p: len(p.parts),reverse=True):
                        p.rmdir() if p.is_dir() else p.unlink()
                    alvo.rmdir()
                else:
                    alvo.unlink()
        if not simular:
            del arquivos[relativo]
            atualizar_recibo(recibo, registro)


def buscar(termo, limite, inventario=False):
    if inventario:
        fonte = KIT / "recursos/inventario-nomes.csv"
        if not fonte.is_file():
            raise ValueError("Inventário ausente na cópia seletiva. Abra recursos/inventario-nomes.csv no GitHub.")
        with fonte.open(encoding="utf-8", newline="") as arquivo:
            dados = [{"nome": r["nome"], "categoria": r.get("categoria",r["tipo"]), "uso": r["estado"],
                      "fonte": "recursos/inventario-nomes.csv"} for r in csv.DictReader(arquivo)]
    else:
        dados = json.loads((KIT / "recursos/indice.json").read_text(encoding="utf-8"))
    encontrados = busca_ordenada(dados,termo,limite)
    for item,motivos in encontrados:
        print(f"{item['nome']} | {item['categoria']} | {item['uso']} | {item['fonte']} | {', '.join(motivos)}")
    if not encontrados:
        print("Sem correspondência. Use docs/guias/pesquisar-ferramentas.md para buscar uma fonte oficial.")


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
    i.add_argument("--tipo", choices=["agente","skill"], help="instala um único recurso")
    r = subs.add_parser("reverter")
    r.add_argument("projeto", type=Path)
    r.add_argument("recibo")
    r.add_argument("--simular", action="store_true")
    a = p.parse_args()
    try:
        if a.comando == "buscar":
            buscar(a.termo, a.limite, a.inventario)
        elif a.comando == "pacotes":
            print("\n".join(pacotes()))
        elif a.comando == "instalar":
            instalar(a.projeto, a.pacote, a.simular, a.tipo)
        else:
            reverter(a.projeto,a.recibo,a.simular)
    except (OSError, ValueError) as erro:
        p.error(str(erro))


if __name__ == "__main__":
    main()
