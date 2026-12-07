"""Consulta o Kanex Snowball no GitHub e materializa apenas os recursos escolhidos."""
import argparse
from collections import Counter
import hashlib
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import unicodedata
import urllib.request
from pathlib import Path, PurePosixPath
from urllib.parse import quote

REPO = "https://github.com/Kanexxxxx/Kanex-Snowball.git"
RAW = "https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball"
API = "https://api.github.com/repos/Kanexxxxx/Kanex-Snowball"
AMBIENTES = ("claude","codex","antigravity","gemini","portatil")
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
    pedido = urllib.request.Request(f"{RAW}/{rev}/{nome}", headers={"User-Agent": "Kanex-Snowball/1"})
    with urllib.request.urlopen(pedido, timeout=20) as resposta:
        dados = resposta.read(2_500_001)
    if len(dados) > 2_500_000:
        raise ValueError("Índice excedeu o limite. Consulte-o no GitHub.")
    return json.loads(dados)


def api_json(caminho):
    pedido = urllib.request.Request(f"{API}/{caminho}", headers={"User-Agent": "Kanex-Snowball/1"})
    with urllib.request.urlopen(pedido, timeout=25) as resposta:
        dados = resposta.read(4_000_001)
    if len(dados) > 4_000_000:
        raise ValueError("Resposta do GitHub acima do limite.")
    return json.loads(dados)


def indice(cache, atualizar=False, offline=False, revisao=None, sem_git=False):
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
        if sem_git:
            rev = api_json("git/ref/heads/main")["object"]["sha"]
        else:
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


SINONIMOS = (
    ("legenda", "legendas", "subtitle", "subtitles", "caption", "captions", "srt"),
    ("transcrever", "transcricao", "transcription", "whisper", "stt"),
    ("narracao", "voz", "locucao", "speech", "voice", "tts"),
    ("sincronia", "sincronizar", "sync", "alinhamento", "timing"),
    ("editavel", "edicao", "editar", "montagem", "editing"),
    ("cobranca", "pagamento", "checkout", "payment", "gateway", "faturamento"),
    ("brincar", "jogo", "jogos", "game", "gameplay"),
    ("interface", "frontend", "ui", "layout"),
    ("latencia", "desempenho", "performance", "rapidez"),
    ("permissoes", "escopo", "privacidade", "privacy"),
    ("baixo", "leve", "economico", "fraco", "simples"),
)
IGNORAR = palavras("o a os as um uma de da do e ou por pra para com em no na quero fazer preciso como minha meu")


def busca_ordenada(itens, termo, limite):
    consulta = palavras(termo) - IGNORAR
    if not consulta:
        raise ValueError("Informe uma tarefa para pesquisar.")
    sinonimos = {p:set(grupo) for grupo in SINONIMOS for p in grupo}
    corpus = [(item,palavras(item["nome"]),palavras(item["categoria"]),palavras(item.get("uso","")))
              for item in itens]
    frequencia = Counter(p for _, titulo, categoria, uso in corpus for p in titulo|categoria|uso)
    selecao = []
    for item, titulo, categoria, uso in corpus:
        todo = titulo|categoria|uso
        score = 0
        termos_encontrados = set()
        for p in consulta:
            peso = 1 + math.log((len(corpus)+1)/(frequencia[p]+1))
            equivalentes = sinonimos.get(p,set()) - {p}
            if p in todo:
                score += peso * (3 if p in titulo else 1.4 if p in categoria else 1)
                termos_encontrados.add(p)
            elif equivalentes & todo:
                score += peso * (1.25 if equivalentes & titulo else 0.55)
                termos_encontrados.add(p)
        if termos_encontrados:
            score *= 0.6 + 0.4*len(termos_encontrados)/len(consulta)
            if item.get("referencia"):
                score *= 0.6
            selecao.append((score,item["nome"],item,sorted(termos_encontrados)))
    return [(item,motivos) for _,_,item,motivos in sorted(selecao,key=lambda r:(-r[0],r[1]))[:limite]]


def buscar(dados, termo, limite, candidatos):
    itens = list(dados["oficial"])
    if candidatos:
        oficiais = {item["nome"] for item in itens}
        for item in dados["curadoria"]:
            if item["nome"] not in oficiais:
                itens.append({**item,"uso":item["categoria"],"categoria":item["estado"],
                              "fonte":"recursos/inventario-nomes.csv","referencia":True})
    selecao = busca_ordenada(itens,termo,limite)
    print(f"Catálogo na revisão {dados['versao'][:12]}")
    for item, motivos in selecao:
        print(f"{item['nome']} | {item['categoria']} | {item['fonte']} | {', '.join(motivos)}")
    if not selecao:
        print("Nenhum resultado. Reformule pela função ou leia docs/22-pesquisar-ferramentas.md.")


def lista_segura(itens):
    if not all(NOME.fullmatch(n) for n in itens):
        raise ValueError("Nome de pacote ou componente fora do formato.")
    return itens


def arquivos_pacote(raiz, pacote, tipo):
    lista = raiz / "pacotes" / (pacote + ".txt")
    if not lista.is_file():
        raise ValueError(f"Pacote indisponível: {pacote}")
    skills = lista_segura([linha.strip() for linha in lista.read_text(encoding="utf-8-sig").splitlines()
                          if linha.strip() and not linha.lstrip().startswith("#")])
    mapa = json.loads((raiz / "pacotes/agentes.json").read_text(encoding="utf-8"))
    agentes = lista_segura(mapa.get(pacote, []))
    caminhos = [f"skills/{s}/" for s in skills] + [f"recursos/agentes/{a}.md" for a in agentes]
    if pacote == "quadrinhos-dublados":
        caminhos.append("ferramentas/xinka/")
    if tipo == "jogo":
        caminhos.append("modelos/jogos/")
    return caminhos


def materializar_http(cache, revisao, pacote, tipo, recurso=None):
    if not REV.fullmatch(revisao):
        raise ValueError("Revisão de biblioteca inválida.")
    if pacote is not None:
        lista_segura([pacote])
    arvore = api_json(f"git/trees/{revisao}?recursive=1")
    if arvore.get("truncated") is not False:
        raise ValueError("O GitHub retornou uma árvore incompleta.")
    itens = {item["path"]: item for item in arvore["tree"] if item["type"] == "blob"}
    caixa = tempfile.TemporaryDirectory(dir=cache)
    raiz = Path(caixa.name)

    def copiar(nome):
        item = itens[nome]
        relativo = PurePosixPath(nome)
        tamanho = item.get("size", -1)
        if (relativo.is_absolute() or ".." in relativo.parts or ".git" in relativo.parts
                or any(":" in parte or "\\" in parte for parte in relativo.parts)
                or item.get("mode") not in {"100644", "100755"} or not 0 <= tamanho <= 2_500_000):
            raise ValueError(f"Arquivo fora do formato de distribuição: {nome}")
        alvo = raiz.joinpath(*relativo.parts)
        if alvo.exists():
            raise ValueError(f"Caminho repetido na distribuição: {nome}")
        pedido = urllib.request.Request(f"{RAW}/{revisao}/{quote(nome)}", headers={"User-Agent": "Kanex-Snowball/1"})
        with urllib.request.urlopen(pedido, timeout=25) as resposta:
            dados = resposta.read(tamanho + 1)
        esperado = hashlib.sha1(f"blob {tamanho}\0".encode("ascii") + dados).hexdigest()
        if len(dados) != tamanho or esperado != item["sha"]:
            raise ValueError(f"Falha de integridade: {nome}")
        alvo.parent.mkdir(parents=True, exist_ok=True)
        alvo.write_bytes(dados)

    essenciais = {"AGENTE.md", "AGENTS.md", "ATIVAR.md", "LICENSE", "GOVERNANCE.md", ".gitignore",
                  "knowledge/indice.json"}
    prefixos = ("core/", "docs/", "setup/", "templates/", "modelos/projetos/", ".claude/", "ferramentas/")
    try:
        for nome in itens:
            if nome in essenciais or (nome.startswith(prefixos) and not nome.startswith("ferramentas/xinka/")):
                copiar(nome)
        extras = []
        if pacote and recurso:
            extras = [f"skills/{pacote}/" if recurso == "skill" else f"recursos/agentes/{pacote}.md"]
        elif pacote:
            for nome in ("pacotes/agentes.json", f"pacotes/{pacote}.txt"):
                if nome not in itens:
                    raise ValueError(f"Pacote indisponível: {pacote}")
                copiar(nome)
            extras = arquivos_pacote(raiz, pacote, tipo)
        for prefixo in extras:
            encontrados = [nome for nome in itens if nome.startswith(prefixo)] if prefixo.endswith("/") else [prefixo] if prefixo in itens else []
            if not encontrados:
                raise ValueError(f"Recurso indisponível: {prefixo}")
            for nome in encontrados:
                copiar(nome)
        return caixa, raiz
    except BaseException:
        caixa.cleanup()
        raise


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
        incluir = ["/" + caminho for caminho in arquivos_pacote(raiz, pacote, tipo)]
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
    p.add_argument("--sem-git", action="store_true", help="baixa os arquivos selecionados por HTTPS")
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
    c.add_argument("--ambiente",choices=AMBIENTES,default="claude")
    a=sub.add_parser("ativar",help="prepara o pacote inicial e realiza diagnóstico antes da entrevista")
    a.add_argument("projeto",type=Path)
    a.add_argument("pacote",nargs="?",default="canal-dark")
    a.add_argument("--tipo",choices=["canal","geral","jogo"],default="canal")
    a.add_argument("--motor",choices=["indefinido","web","godot","roblox"],default="indefinido")
    a.add_argument("--ambiente",choices=AMBIENTES,default="claude")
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
        if args.acao == "ativar" and args.projeto.exists():
            destino=args.projeto.resolve()
            perfil=destino/"projeto.json"
            ativacao=destino/".agente-local/ativacao.json"
            if not ativacao.resolve().is_relative_to(destino) or not perfil.resolve().is_relative_to(destino):
                raise ValueError("Perfil e comprovante precisam ficar na pasta do projeto.")
            if not (destino/".projeto-diretor").is_file() or not perfil.is_file():
                raise ValueError("Use uma pasta nova para preservar o projeto existente.")
            registro=json.loads(perfil.read_text(encoding="utf-8"))
            if (registro.get("pacote"),registro.get("tipo"),registro.get("ambiente","claude")) != (args.pacote,args.tipo,args.ambiente):
                raise ValueError("A pasta existente usa outro tipo, pacote ou ambiente. Confira projeto.json.")
            if ativacao.is_file():
                print(f"Projeto já ativado. Confira o registro local: {ativacao}")
                if args.atualizar:
                    print("Para consultar uma nova revisão, use --atualizar buscar.")
                return
            revisao=registro.get("revisao_biblioteca")
            if not isinstance(revisao,str) or not REV.fullmatch(revisao):
                raise ValueError("A pasta existente precisa registrar uma revisão Git válida.")
            subprocess.run([sys.executable,str(destino/"ferramentas/ativacao.py"),str(destino),
                            "--revisao",revisao,"--pacote",args.pacote],check=True)
            return
        cache.mkdir(parents=True,exist_ok=True)
        sem_git = args.sem_git or shutil.which("git") is None
        dados=indice(cache,args.atualizar,args.offline,args.revisao,sem_git)
        if args.acao == "buscar":
            buscar(dados,args.termo,args.limite,args.referencias)
            return
        if args.offline:
            raise ValueError("Instalação seletiva precisa de acesso ao GitHub.")
        destino=args.projeto.resolve()
        if args.acao in {"criar","ativar"} and destino.exists():
            raise ValueError("Use uma pasta nova para preservar o projeto existente.")
        if args.acao in {"instalar","reverter"} and not (destino/".projeto-diretor").is_file():
            raise ValueError("Selecione um projeto criado pelo Agente.")
        preparar = materializar_http if sem_git else buscar_checkout
        caixa,kit=preparar(cache,dados["versao"],getattr(args,"pacote",None),
                           getattr(args,"tipo",None),getattr(args,"recurso",None))
        with caixa:
            if args.acao in {"criar","ativar"}:
                comando = [kit/"ferramentas/novo_projeto.py",destino,"--pacote",args.pacote,
                           "--tipo",args.tipo,"--motor",args.motor,"--ambiente",args.ambiente]
                if args.acao == "ativar":
                    comando.extend(("--revisao-ativacao",dados["versao"]))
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
            print(f"Comprovante da ativação: {destino / '.agente-local/ativacao.json'}")
        print(f"Biblioteca usada: {dados['versao']}")
    except (KeyError, OSError, ValueError, subprocess.SubprocessError) as erro:
        p.error(str(erro))


if __name__=="__main__":
    main()
