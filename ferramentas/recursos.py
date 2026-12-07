"""Localiza recursos com busca híbrida e instala somente os pacotes escolhidos no projeto."""
import argparse
import csv
import hashlib
import json
import os
import re
import shutil
import tempfile
import unicodedata
import uuid
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
NOME = re.compile(r"[a-z0-9-]+")

SINONIMOS = {
    "voz": {"narracao", "tts", "audio", "fala", "locucao", "dublagem", "kokoro", "elevenlabs", "qwen3"},
    "narracao": {"voz", "tts", "audio", "locucao", "fala"},
    "legenda": {"legendas", "srt", "transcricao", "whisper", "sincronia", "stt", "subtitles"},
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


def pacotes():
    return sorted(p.stem for p in (KIT / "pacotes").glob("*.txt"))


def selecionar(tipo, nome, destinos_base=(".claude", ".agents")):
    if not NOME.fullmatch(nome):
        raise ValueError(f"Nome de recurso inválido: {nome}")
    if tipo == "skill":
        origem = KIT / "skills" / nome
        if not (origem / "SKILL.md").is_file() or not (origem / "LICENSE").is_file():
            raise ValueError(f"Skill incompleta ou ausente: {nome}")
        return [(origem, Path(base) / "skills" / nome) for base in destinos_base]
    origem = KIT / "recursos/agentes" / (nome + ".md")
    if not origem.is_file():
        raise ValueError(f"Agente indisponível: {nome}")
    return [(origem, Path(base) / "agents" / origem.name) for base in destinos_base]


def componentes(pacote):
    """Retorna lista de (origem, caminho_relativo_claude) preservando compatibilidade com chamadores existentes."""
    if not NOME.fullmatch(pacote) or pacote not in pacotes():
        raise ValueError(f"Pacote indisponível: {pacote}")
    lista = KIT / "pacotes" / (pacote + ".txt")
    skills = [
        line.strip()
        for line in lista.read_text(encoding="utf-8-sig").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]
    mapa = KIT / "pacotes/agentes.json"
    agentes = json.loads(mapa.read_text(encoding="utf-8")).get(pacote, []) if mapa.exists() else []
    itens = []
    for nome in skills:
        itens.extend(selecionar("skill", nome, destinos_base=(".claude",)))
    for nome in agentes:
        itens.extend(selecionar("agente", nome, destinos_base=(".claude",)))
    return itens


def projeto_local(destino):
    destino = destino.resolve()
    if not (destino / ".projeto-diretor").is_file() or destino == KIT:
        raise ValueError("Aponte para uma pasta criada pelo Kanex Snowball.")
    return destino


def assinaturas(alvo):
    entradas = sorted(alvo.rglob("*")) if alvo.is_dir() else [alvo]
    if alvo.is_symlink() or any(p.is_symlink() for p in entradas):
        raise ValueError(f"Links simbólicos exigem revisão manual: {alvo.name}")
    return {
        p.relative_to(alvo).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest() if p.is_file() else None
        for p in entradas
    }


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


def _bases_ativas_no_projeto(destino: Path) -> tuple[str, ...]:
    bases = [".claude"]
    if (destino / ".agents").is_dir() or (destino / "GEMINI.md").is_file():
        bases.append(".agents")
    return tuple(bases)


def instalar(destino, pacote, simular=False, tipo=None):
    destino = projeto_local(destino)
    bases = _bases_ativas_no_projeto(destino)
    if tipo:
        escolhas = selecionar(tipo, pacote, destinos_base=bases)
    else:
        base_escolhas = componentes(pacote)
        escolhas = []
        for origem, rel in base_escolhas:
            sub = Path(*rel.parts[1:])
            for b in bases:
                escolhas.append((origem, Path(b) / sub))

    instalados = {}
    recibo = pasta_recibos(destino) / (uuid.uuid4().hex + ".json")
    registro = {"recurso": pacote, "revisao": os.environ.get("AGENTE_REVISAO", "cópia local"), "arquivos": instalados}
    for origem, relativo in escolhas:
        alvo = destino / relativo
        if not alvo.resolve().is_relative_to(destino):
            raise ValueError(f"Destino fora do projeto: {relativo}")
        if simular or alvo.exists():
            print(f"{'Existente' if alvo.exists() else 'Planejado'}: {relativo}")
            continue
        assinatura = assinaturas(origem)
        alvo.parent.mkdir(parents=True, exist_ok=True)
        recibo.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(dir=alvo.parent) as pasta:
            copia = Path(pasta) / alvo.name
            if origem.is_dir():
                shutil.copytree(origem, copia)
            else:
                shutil.copy2(origem, copia)
            if alvo.exists():
                raise ValueError(f"O recurso apareceu durante a instalação: {relativo}")
            copia.rename(alvo)
        instalados[relativo.as_posix()] = assinatura
        atualizar_recibo(recibo, registro)
        print(f"Instalado: {relativo}")
    if instalados:
        print(f"Recibo: {recibo.stem}")


def reverter(destino, ident, simular):
    destino = projeto_local(destino)
    if not re.fullmatch(r"[0-9a-f]{32}", ident):
        raise ValueError("Use o identificador do recibo impresso na instalação.")
    recibo = pasta_recibos(destino) / (ident + ".json")
    registro = json.loads(recibo.read_text(encoding="utf-8"))
    arquivos = registro["arquivos"]
    permitidos = {(".claude", "skills"), (".claude", "agents"), (".agents", "skills"), (".agents", "agents")}
    for relativo, esperado in list(arquivos.items()):
        partes = Path(relativo).parts
        if len(partes) != 3 or partes[:2] not in permitidos:
            raise ValueError("O recibo contém um caminho inválido.")
        alvo = destino / relativo
        if not alvo.resolve().is_relative_to(destino) or alvo.is_symlink():
            raise ValueError("O recurso aponta para fora do projeto ou foi substituído por um link.")
        if alvo.exists():
            if assinaturas(alvo) != esperado:
                print(f"Preservado por ter alterações locais: {relativo}")
                continue
            print(f"{'Removeria' if simular else 'Removendo'}: {relativo}")
            if not simular:
                if alvo.is_dir():
                    for p in sorted(alvo.rglob("*"), key=lambda p: len(p.parts), reverse=True):
                        p.rmdir() if p.is_dir() else p.unlink()
                    alvo.rmdir()
                else:
                    alvo.unlink()
        if not simular:
            del arquivos[relativo]
            atualizar_recibo(recibo, registro)


def normalizar(s):
    return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().casefold()


def tokens(s):
    return set(re.findall(r"[a-z0-9]+", normalizar(s)))


def expandir_consulta(termo: str) -> tuple[set[str], set[str]]:
    base = {t for t in tokens(termo) if len(t) >= 2}
    expandidos = set()
    for t in base:
        if t in SINONIMOS:
            expandidos.update(SINONIMOS[t])
        for k, vals in SINONIMOS.items():
            if t in vals:
                expandidos.add(k)
    expandidos -= base
    return base, expandidos


def ranquear_recursos(dados: list[dict], termo: str, categoria: str | None = None) -> list[tuple[float, dict]]:
    base, expandidos = expandir_consulta(termo)
    if not base:
        raise ValueError("Informe um termo de busca.")
    resultados = []
    cat_filtro = normalizar(categoria) if categoria else None
    for item in dados:
        if cat_filtro and cat_filtro not in normalizar(item.get("categoria", "")):
            continue
        t_nome = tokens(item.get("nome", ""))
        t_cat = tokens(item.get("categoria", ""))
        t_uso = tokens(item.get("uso", ""))
        todos = t_nome | t_cat | t_uso
        exatas_nome = len(base & t_nome)
        exatas_cat = len(base & t_cat)
        exatas_uso = len(base & t_uso)
        sin_hit = len(expandidos & todos)
        score = exatas_nome * 5.0 + exatas_cat * 3.0 + exatas_uso * 2.0 + sin_hit * 1.2
        if score > 0:
            # Pequeno bônus para recursos distribuídos/testados acima de meras referências
            mat = item.get("nivel_maturidade", 0)
            if isinstance(mat, int):
                score += mat * 0.25
            resultados.append((score, item))
    resultados.sort(key=lambda r: (-r[0], r[1].get("nome", "")))
    return resultados


def buscar(termo, limite, inventario=False, categoria=None):
    if inventario:
        fonte = KIT / "recursos/inventario-nomes.csv"
        if not fonte.is_file():
            raise ValueError("Inventário ausente na cópia seletiva. Abra recursos/inventario-nomes.csv no GitHub.")
        with fonte.open(encoding="utf-8", newline="") as arquivo:
            dados = [
                {
                    "nome": r["nome"],
                    "categoria": r["tipo"],
                    "uso": r["estado"],
                    "fonte": "recursos/inventario-nomes.csv",
                    "nivel_maturidade": 0,
                }
                for r in csv.DictReader(arquivo)
            ]
    else:
        dados = json.loads((KIT / "recursos/indice.json").read_text(encoding="utf-8"))
    ranqueados = ranquear_recursos(dados, termo, categoria=categoria)
    if not ranqueados:
        print("Sem correspondência. Use docs/22-pesquisar-ferramentas.md para buscar uma fonte oficial.")
        return
    for score, item in ranqueados[:limite]:
        mat = item.get("nivel_maturidade", "-")
        print(f"{item['nome']} | {item['categoria']} | N{mat} | {item['uso']} | {item['fonte']} (score={score:.1f})")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest="comando", required=True)
    subs.add_parser("pacotes")
    b = subs.add_parser("buscar")
    b.add_argument("termo")
    b.add_argument("--limite", type=int, choices=range(1, 51), default=10, metavar="1-50")
    b.add_argument("--categoria", help="Filtra por substring da categoria")
    b.add_argument("--inventario", action="store_true", help="busca nomes de referência, ainda não verificados")
    i = subs.add_parser("instalar")
    i.add_argument("projeto", type=Path)
    i.add_argument("pacote")
    i.add_argument("--simular", action="store_true")
    i.add_argument("--tipo", choices=["agente", "skill"], help="instala um único recurso")
    r = subs.add_parser("reverter")
    r.add_argument("projeto", type=Path)
    r.add_argument("recibo")
    r.add_argument("--simular", action="store_true")
    a = p.parse_args()
    try:
        if a.comando == "buscar":
            buscar(a.termo, a.limite, a.inventario, a.categoria)
        elif a.comando == "pacotes":
            print("\n".join(pacotes()))
        elif a.comando == "instalar":
            instalar(a.projeto, a.pacote, a.simular, a.tipo)
        else:
            reverter(a.projeto, a.recibo, a.simular)
    except (OSError, ValueError) as erro:
        p.error(str(erro))


if __name__ == "__main__":
    main()
