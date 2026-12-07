"""Consulta o Kanex Snowball no GitHub com busca híbrida e materializa apenas os recursos escolhidos."""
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
BASE = (
    "/*", "!/skills/*/", "!/exemplos/", "!/recursos/agentes/*", "!/ferramentas/xinka/",
    "!/modelos/jogos/", "!/recursos/inventario-nomes.csv", "!/recursos/curadoria.json",
    "!/site/",
)

SINONIMOS = {
    "voz": {"narracao", "tts", "audio", "fala", "locucao", "dublagem", "kokoro", "elevenlabs", "qwen3"},
    "narracao": {"voz", "tts", "audio", "locucao", "fala"},
    "legenda": {"legendas", "srt", "transcricao", "whisper", "sincronia", "stt"},
    "video": {"videos", "clipe", "montagem", "edicao", "render", "ffmpeg", "shorts", "reels", "piloto"},
    "site": {"web", "frontend", "landing", "pagina", "html", "vue", "react", "next", "interface", "ui"},
    "loja": {"ecommerce", "vendas", "checkout", "pagamento", "pix", "stripe", "carrinho", "comercio"},
    "pagamento": {"checkout", "pix", "stripe", "asaas", "cobranca", "assinatura", "sandbox"},
    "jogo": {"jogos", "game", "godot", "roblox", "mecanica", "prototipo", "3d", "blender"},
    "marketing": {"anuncio", "publico", "seo", "retencao", "gancho", "thumbnail", "carrossel", "post"},
    "seguranca": {"licenca", "licencas", "privacidade", "auditoria", "quarentena", "governanca", "permissoes"},
    "hardware": {"gpu", "vram", "ram", "pc", "fraco", "local", "nuvem", "custo", "orcamento", "gratis", "gratuito"},
    "api": {"backend", "rest", "webhook", "integracao", "contrato", "automacao", "banco"},
    "contribuicao": {"snowball", "comunidade", "governanca", "curadoria", "quarentena", "avaliador"},
}


def git(*args, cwd=None):
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, text=True, encoding="utf-8",
        stdout=subprocess.PIPE, timeout=90,
    ).stdout.strip()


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
    pedido = urllib.request.Request(f"{RAW}/{rev}/{nome}", headers={"User-Agent": "Kanex-Snowball-Biblioteca/2"})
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
            salvo = {"versao": rev, "consultado": time.time(), "oficial": oficial, "curadoria": curadoria}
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


def expandir(consulta: set[str]) -> set[str]:
    extras = set()
    for t in consulta:
        if t in SINONIMOS:
            extras.update(SINONIMOS[t])
        for k, vs in SINONIMOS.items():
            if t in vs:
                extras.add(k)
    return extras - consulta


def buscar_itens(dados, termo, limite=8, candidatos=False, categoria=None):
    consulta = {w for w in palavras(termo) if len(w) >= 2}
    if not consulta:
        raise ValueError("Informe uma tarefa para pesquisar.")
    sinonimos = expandir(consulta)
    cat_f = unicodedata.normalize("NFKD", categoria).encode("ascii", "ignore").decode().lower() if categoria else None
    selecao = []
    for item in dados["oficial"]:
        if cat_f and cat_f not in unicodedata.normalize("NFKD", item["categoria"]).encode("ascii", "ignore").decode().lower():
            continue
        nome = item["nome"]
        t_titulo = palavras(nome)
        t_cat = palavras(item["categoria"])
        t_uso = palavras(item["uso"])
        todos = t_titulo | t_cat | t_uso
        score = (
            len(consulta & t_titulo) * 5.0
            + len(consulta & t_cat) * 3.0
            + len(consulta & t_uso) * 2.0
            + len(sinonimos & todos) * 1.2
            + float(item.get("nivel_maturidade", 0)) * 0.25
        )
        if score > 0:
            selecao.append((score, False, nome, item["categoria"], item["fonte"], item.get("nivel_maturidade", "-")))
    if candidatos:
        for item in dados["curadoria"]:
            t_titulo = palavras(item["nome"])
            t_cat = palavras(item["categoria"])
            todos = t_titulo | t_cat
            score = len(consulta & t_titulo) * 3.0 + len(consulta & t_cat) * 1.5 + len(sinonimos & todos) * 0.8
            if score > 0:
                selecao.append((score, True, item["nome"], item["estado"], "recursos/inventario-nomes.csv", 0))
    selecao.sort(key=lambda r: (-r[0], r[1], r[2]))
    return selecao[:limite]


def buscar(dados, termo, limite, candidatos, categoria=None):
    selecao = buscar_itens(dados, termo, limite, candidatos, categoria)
    print(f"Catálogo Kanex Snowball na revisão {dados['versao'][:12]}")
    for score, _, nome, tipo, fonte, mat in selecao:
        print(f"{nome} | {tipo} | N{mat} | {fonte} (score={score:.1f})")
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
            git("sparse-checkout", "add", caminho, cwd=raiz)
            return caixa, raiz
        lista = raiz / "pacotes" / (pacote + ".txt")
        if not lista.is_file():
            raise ValueError(f"Pacote indisponível: {pacote}")
        skills = lista_segura(
            [
                l.strip()
                for l in lista.read_text(encoding="utf-8-sig").splitlines()
                if l.strip() and not l.lstrip().startswith("#")
            ]
        )
        agentes = lista_segura(json.loads((raiz / "pacotes/agentes.json").read_text(encoding="utf-8")).get(pacote, []))
        incluir = [f"/skills/{s}/" for s in skills] + [f"/recursos/agentes/{a}.md" for a in agentes]
        if pacote == "quadrinhos-dublados":
            incluir.append("/ferramentas/xinka/")
        if tipo == "jogo":
            incluir.append("/modelos/jogos/")
        if incluir:
            git("sparse-checkout", "add", *incluir, cwd=raiz)
        return caixa, raiz
    except BaseException:
        caixa.cleanup()
        raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--cache", type=Path, default=Path(os.environ.get("AGENTE_CACHE", ".agente-cache")))
    p.add_argument("--atualizar", action="store_true", help="confere a main agora")
    p.add_argument("--offline", action="store_true", help="usa índice salvo, só para consulta")
    p.add_argument("--revisao", help="fixa a revisão Git para consulta e instalação")
    sub = p.add_subparsers(dest="acao", required=True)
    b = sub.add_parser("buscar")
    b.add_argument("termo")
    b.add_argument("--limite", type=int, choices=range(1, 31), default=8, metavar="1-30")
    b.add_argument("--categoria", help="filtra por categoria")
    b.add_argument("--referencias", action="store_true")
    c = sub.add_parser("criar")
    c.add_argument("projeto", type=Path)
    c.add_argument("pacote")
    c.add_argument("--tipo", choices=["canal", "geral", "jogo"], default="canal")
    c.add_argument("--motor", choices=["indefinido", "web", "godot", "roblox"], default="indefinido")
    c.add_argument("--plataformas", default="todas")
    a = sub.add_parser("ativar", help="prepara o pacote inicial e realiza diagnóstico antes da entrevista")
    a.add_argument("projeto", type=Path)
    a.add_argument("pacote", nargs="?", default="descoberta")
    a.add_argument("--tipo", choices=["canal", "geral", "jogo"], default="geral")
    a.add_argument("--motor", choices=["indefinido", "web", "godot", "roblox"], default="indefinido")
    a.add_argument("--plataformas", default="todas")
    i = sub.add_parser("instalar")
    i.add_argument("projeto", type=Path)
    i.add_argument("pacote")
    i.add_argument("--simular", action="store_true")
    i.add_argument("--recurso", choices=["skill", "agente"], help="seleciona um único recurso em vez de pacote")
    r = sub.add_parser("reverter")
    r.add_argument("projeto", type=Path)
    r.add_argument("recibo")
    r.add_argument("--simular", action="store_true")
    args = p.parse_args()
    cache = args.cache.resolve()
    try:
        cache.mkdir(parents=True, exist_ok=True)
        dados = indice(cache, args.atualizar, args.offline, args.revisao)
        if args.acao == "buscar":
            buscar(dados, args.termo, args.limite, args.referencias, args.categoria)
            return
        if args.offline:
            raise ValueError("Instalação seletiva precisa de acesso ao GitHub.")
        destino = args.projeto.resolve()
        if args.acao == "ativar" and destino.exists():
            perfil = destino / "projeto.json"
            ativacao = destino / ".agente-local/ativacao.json"
            if not (destino / ".projeto-diretor").is_file() or not perfil.is_file():
                raise ValueError("Use uma pasta nova para preservar o projeto existente.")
            registro = json.loads(perfil.read_text(encoding="utf-8"))
            if registro.get("pacote") != args.pacote or registro.get("tipo") != args.tipo:
                raise ValueError("A pasta existente tem outro tipo ou pacote. Confira projeto.json.")
            if ativacao.is_file():
                print(f"Projeto já ativado. Confira o registro: {ativacao}")
                return
            revisao = registro.get("revisao_biblioteca")
            if not isinstance(revisao, str) or not REV.fullmatch(revisao):
                raise ValueError("A pasta existente precisa registrar uma revisão Git válida.")
            subprocess.run(
                [sys.executable, str(destino / "ferramentas/ativacao.py"), str(destino), "--revisao", revisao, "--pacote", args.pacote],
                check=True,
            )
            return
        if args.acao in {"criar", "ativar"} and destino.exists():
            raise ValueError("Use uma pasta nova para preservar o projeto existente.")
        if args.acao in {"instalar", "reverter"} and not (destino / ".projeto-diretor").is_file():
            raise ValueError("Selecione um projeto criado pelo Kanex Snowball.")
        caixa, kit = buscar_checkout(
            cache, dados["versao"], getattr(args, "pacote", None),
            getattr(args, "tipo", None), getattr(args, "recurso", None),
        )
        with caixa:
            if args.acao in {"criar", "ativar"}:
                comando = [
                    kit / "ferramentas/novo_projeto.py", destino, "--pacote", args.pacote,
                    "--tipo", args.tipo, "--motor", args.motor, "--plataformas", args.plataformas,
                ]
            elif args.acao == "instalar":
                comando = [kit / "ferramentas/recursos.py", "instalar", destino, args.pacote]
                if args.simular:
                    comando.append("--simular")
                if args.recurso:
                    comando.extend(("--tipo", args.recurso))
            else:
                comando = [kit / "ferramentas/recursos.py", "reverter", destino, args.recibo]
                if args.simular:
                    comando.append("--simular")
            ambiente = {**os.environ, "AGENTE_REVISAO": dados["versao"]}
            subprocess.run([sys.executable, *map(str, comando)], check=True, env=ambiente)
        if args.acao == "ativar":
            subprocess.run(
                [sys.executable, str(destino / "ferramentas/ativacao.py"), str(destino), "--revisao", dados["versao"], "--pacote", args.pacote],
                check=True,
            )
        print(f"Biblioteca Kanex Snowball usada: {dados['versao']}")
    except (OSError, ValueError, subprocess.SubprocessError) as erro:
        p.error(str(erro))


if __name__ == "__main__":
    main()
