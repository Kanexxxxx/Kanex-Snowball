"""Consulta o Kanex Snowball no GitHub e materializa apenas os recursos escolhidos."""
import argparse
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.request
from pathlib import Path

REPO = "https://github.com/Kanexxxxx/Kanex-Snowball.git"
RAW = "https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball"
INDICES = ("recursos/indice.json", "recursos/curadoria.json")
NOME = re.compile(r"[a-z0-9][a-z0-9-]{0,79}")
REV = re.compile(r"[0-9a-f]{40}")
VALIDADE = 24 * 60 * 60
BASE = ("/*", "!/skills/*/", "!/exemplos/", "!/recursos/agentes/*", "!/ferramentas/xinka/",
        "!/modelos/jogos/", "!/recursos/inventario-nomes.csv", "!/recursos/curadoria.json")


def git(*args, cwd=None):
    return subprocess.run(["git", *args], cwd=cwd, check=True, text=True, encoding="utf-8",
                          stdout=subprocess.PIPE, timeout=90).stdout.strip()


def gravar_json(arquivo, dados):
    with tempfile.NamedTemporaryFile(dir=arquivo.parent, delete=False, mode="w", encoding="utf-8") as f:
        temp = Path(f.name)
        json.dump(dados, f, ensure_ascii=False, indent=2)
    try:
        temp.replace(arquivo)
    finally:
        temp.unlink(missing_ok=True)


def json_remoto(rev, nome):
    if not REV.fullmatch(rev) or nome not in INDICES:
        raise ValueError("Destino de consulta inválido.")
    pedido = urllib.request.Request(f"{RAW}/{rev}/{nome}", headers={"User-Agent": "Agente-Biblioteca/1"})
    with urllib.request.urlopen(pedido, timeout=20) as resposta:
        dados = resposta.read(2_500_001)
    if len(dados) > 2_500_000:
        raise ValueError("Índice excedeu o limite. Consulte-o no GitHub.")
    return json.loads(dados)


def indice(cache, atualizar=False, offline=False, revisao=None):
    if revisao is not None:
        if offline or not REV.fullmatch(revisao):
            raise ValueError("A revisão fixa exige acesso ao GitHub e um SHA válido.")
        oficial, curadoria = (json_remoto(revisao, n) for n in INDICES)
        return {"versao": revisao, "consultado": time.time(), "oficial": oficial, "curadoria": curadoria}
    local = cache / "indices.json"
    salvo = json.loads(local.read_text(encoding="utf-8")) if local.is_file() else None
    if salvo and (offline or (not atualizar and time.time() - salvo["consultado"] < VALIDADE)):
        return salvo
    if offline:
        raise ValueError("Primeira consulta precisa de Git e acesso ao GitHub.")
    try:
        linha = git("ls-remote", REPO, "refs/heads/main").split()
        rev = linha[0] if linha else ""
        if not REV.fullmatch(rev):
            raise ValueError("O GitHub não retornou a versão da biblioteca.")
        if salvo and salvo["versao"] == rev:
            salvo["consultado"] = time.time()
        else:
            oficial, curadoria = (json_remoto(rev, n) for n in INDICES)
            salvo = {"versao":rev,"consultado":time.time(),"oficial":oficial,"curadoria":curadoria}
        gravar_json(local, salvo)
        return salvo
    except (OSError, subprocess.SubprocessError, ValueError):
        if salvo and not atualizar:
            print("GitHub indisponível. Usando a consulta anterior.", file=sys.stderr)
            return salvo
        raise


def palavras(s):
    simples = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return set(re.findall(r"[a-z0-9]+", simples))


def buscar(dados, termo, limite, candidatos):
    consulta=palavras(termo)
    if not consulta:
        raise ValueError("Informe uma tarefa para pesquisar.")
    selecao = []
    for item in dados["oficial"]:
        nome = item["nome"]
        titulo=palavras(nome)
        palavras_item=titulo | palavras(item["categoria"] + " " + item["uso"])
        total=len(consulta & palavras_item)
        if total:
            selecao.append((total,len(consulta & titulo),nome,item["categoria"],item["fonte"]))
    if candidatos:
        for item in dados["curadoria"]:
            titulo=palavras(item["nome"])
            total=len(consulta & (titulo | palavras(item["categoria"])))
            if total:
                selecao.append((total,0,item["nome"],item["estado"],"recursos/inventario-nomes.csv"))
    print(f"Catálogo na revisão {dados['versao'][:12]}")
    for _, _, nome, tipo, fonte in sorted(selecao, key=lambda r:(-r[0],-r[1],r[3].startswith("referência"),r[2]))[:limite]:
        print(f"{nome} | {tipo} | {fonte}")
    if not selecao:
        print("Nenhum resultado. Reformule pela função ou leia docs/22-pesquisar-ferramentas.md.")


def lista_segura(itens):
    if not all(NOME.fullmatch(n) for n in itens):
        raise ValueError("Nome de pacote ou componente fora do formato.")
    return itens


def buscar_checkout(cache, rev, pacote, tipo, recurso=None):
    if pacote is not None:
        lista_segura([pacote])
    if not REV.fullmatch(rev):
        raise ValueError("Revisão de biblioteca inválida.")
    # Checkout separado e temporário evita compartilhamento de índice entre sessões concorrentes.
    caixa = tempfile.TemporaryDirectory(dir=cache)
    raiz = Path(caixa.name)
    try:
        git("init", "-q", cwd=raiz)
        git("remote", "add", "origin", REPO, cwd=raiz)
        git("config", "remote.origin.promisor", "true", cwd=raiz)
        git("config", "remote.origin.partialclonefilter", "blob:none", cwd=raiz)
        git("fetch", "--filter=blob:none", "--depth=1", "origin", rev, cwd=raiz)
        git("sparse-checkout", "set", "--no-cone", *BASE, cwd=raiz)
        git("checkout", "--detach", rev, cwd=raiz)
        if pacote is None:
            return caixa, raiz
        if recurso:
            caminho = f"/skills/{pacote}/" if recurso == "skill" else f"/recursos/agentes/{pacote}.md"
            git("sparse-checkout","add",caminho,cwd=raiz)
            return caixa, raiz
        lista = raiz/"pacotes"/(pacote+".txt")
        if not lista.is_file():
            raise ValueError(f"Pacote indisponível: {pacote}")
        skills = lista_segura([l.strip() for l in lista.read_text(encoding="utf-8-sig").splitlines()
                              if l.strip() and not l.lstrip().startswith("#")])
        agentes = lista_segura(json.loads((raiz/"pacotes/agentes.json").read_text(encoding="utf-8")).get(pacote,[]))
        incluir = [f"/skills/{s}/" for s in skills] + [f"/recursos/agentes/{a}.md" for a in agentes]
        if pacote == "quadrinhos-dublados":
            incluir.append("/ferramentas/xinka/")
        if tipo == "jogo":
            incluir.append("/modelos/jogos/")
        if incluir:
            git("sparse-checkout","add",*incluir,cwd=raiz)
        return caixa, raiz
    except BaseException:
        caixa.cleanup()
        raise


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache",type=Path,default=Path(os.environ.get("AGENTE_CACHE",".agente-cache")))
    p.add_argument("--atualizar",action="store_true",help="confere a main agora")
    p.add_argument("--offline",action="store_true",help="usa índice salvo, só para consulta")
    p.add_argument("--revisao", help="fixa a revisão Git para consulta e instalação")
    sub=p.add_subparsers(dest="acao",required=True)
    b=sub.add_parser("buscar")
    b.add_argument("termo")
    b.add_argument("--limite",type=int,choices=range(1,31),default=8,metavar="1-30")
    b.add_argument("--referencias",action="store_true")
    c=sub.add_parser("criar")
    c.add_argument("projeto",type=Path)
    c.add_argument("pacote")
    c.add_argument("--tipo",choices=["canal","geral","jogo"],default="canal")
    c.add_argument("--motor",choices=["indefinido","web","godot","roblox"],default="indefinido")
    a=sub.add_parser("ativar",help="prepara o pacote inicial e realiza diagnóstico antes da entrevista")
    a.add_argument("projeto",type=Path)
    a.add_argument("pacote",nargs="?",default="canal-dark")
    a.add_argument("--tipo",choices=["canal","geral","jogo"],default="canal")
    a.add_argument("--motor",choices=["indefinido","web","godot","roblox"],default="indefinido")
    i=sub.add_parser("instalar")
    i.add_argument("projeto",type=Path)
    i.add_argument("pacote")
    i.add_argument("--simular",action="store_true")
    i.add_argument("--recurso",choices=["skill","agente"],help="seleciona um único recurso em vez de pacote")
    r=sub.add_parser("reverter")
    r.add_argument("projeto",type=Path)
    r.add_argument("recibo")
    r.add_argument("--simular",action="store_true")
    args=p.parse_args()
    cache=args.cache.resolve()
    try:
        cache.mkdir(parents=True,exist_ok=True)
        dados=indice(cache,args.atualizar,args.offline,args.revisao)
        if args.acao == "buscar":
            buscar(dados,args.termo,args.limite,args.referencias)
            return
        if args.offline:
            raise ValueError("Instalação seletiva precisa de acesso ao GitHub.")
        destino=args.projeto.resolve()
        if args.acao == "ativar" and destino.exists():
            perfil=destino/"projeto.json"
            ativacao=destino/".agente-local/ativacao.json"
            if not (destino/".projeto-diretor").is_file() or not perfil.is_file():
                raise ValueError("Use uma pasta nova para preservar o projeto existente.")
            registro=json.loads(perfil.read_text(encoding="utf-8"))
            if registro.get("pacote") != args.pacote or registro.get("tipo") != args.tipo:
                raise ValueError("A pasta existente tem outro tipo ou pacote. Confira projeto.json.")
            if ativacao.is_file():
                print(f"Projeto já ativado. Confira o registro: {ativacao}")
                return
            revisao=registro.get("revisao_biblioteca")
            if not isinstance(revisao,str) or not REV.fullmatch(revisao):
                raise ValueError("A pasta existente precisa registrar uma revisão Git válida.")
            subprocess.run([sys.executable,str(destino/"ferramentas/ativacao.py"),str(destino),
                            "--revisao",revisao,"--pacote",args.pacote],check=True)
            return
        if args.acao in {"criar","ativar"} and destino.exists():
            raise ValueError("Use uma pasta nova para preservar o projeto existente.")
        if args.acao in {"instalar","reverter"} and not (destino/".projeto-diretor").is_file():
            raise ValueError("Selecione um projeto criado pelo Agente.")
        caixa,kit=buscar_checkout(cache,dados["versao"],getattr(args,"pacote",None),
                                  getattr(args,"tipo",None),getattr(args,"recurso",None))
        with caixa:
            if args.acao in {"criar","ativar"}:
                comando = [kit/"ferramentas/novo_projeto.py",destino,"--pacote",args.pacote,
                           "--tipo",args.tipo,"--motor",args.motor]
            elif args.acao == "instalar":
                comando = [kit/"ferramentas/recursos.py","instalar",destino,args.pacote]
                if args.simular:
                    comando.append("--simular")
                if args.recurso:
                    comando.extend(("--tipo",args.recurso))
            else:
                comando = [kit/"ferramentas/recursos.py","reverter",destino,args.recibo]
                if args.simular:
                    comando.append("--simular")
            ambiente = {**os.environ,"AGENTE_REVISAO":dados["versao"]}
            subprocess.run([sys.executable,*map(str,comando)],check=True,env=ambiente)
        if args.acao == "ativar":
            subprocess.run([sys.executable,str(destino/"ferramentas/ativacao.py"),str(destino),
                            "--revisao",dados["versao"],"--pacote",args.pacote],check=True)
        print(f"Biblioteca usada: {dados['versao']}")
    except (OSError, ValueError, subprocess.SubprocessError) as erro:
        p.error(str(erro))


if __name__=="__main__":
    main()
