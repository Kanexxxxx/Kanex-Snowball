#!/usr/bin/env python3
"""Gera a vitrine do catálogo (site/data/vitrine.json) a partir de catalogo/.

Fontes:
  - catalogo/setores.json            setores da "empresa"
  - catalogo/itens/<setor>.txt       ferramentas, serviços e modelos externos (escritos à mão)
  - recursos/indice.json             skills e agentes do próprio Kanex Snowball

Saídas:
  - site/data/vitrine.json           tudo o que o site mostra
  - site/assets/icones/<slug>.svg    ícones usados (Simple Icons, CC0), se a pasta do pacote for informada
  - recursos/catalogo-externo.json   os itens externos no formato do índice, para `snowball search`
                                     (fica fora de recursos/indice.json para o índice continuar leve no contexto da IA)

Uso:
  python -I ferramentas/gerar_vitrine.py [--icones CAMINHO/simple-icons/package] [--checar]
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SETORES = RAIZ / "catalogo" / "setores.json"
ITENS = RAIZ / "catalogo" / "itens"
INDICE = RAIZ / "recursos" / "indice.json"
EXTERNO = RAIZ / "recursos" / "catalogo-externo.json"
SAIDA = RAIZ / "site" / "data" / "vitrine.json"
ICONES = RAIZ / "site" / "assets" / "icones"
SEP = " ¦ "
TIPOS = {"programa", "cli", "biblioteca", "framework", "servico", "plataforma", "modelo", "mcp", "extensao"}
CUSTOS = {"g": "grátis", "gl": "grátis com limite", "p": "pago"}
ID_OK = re.compile(r"^[a-z0-9][a-z0-9.-]*$")
GENERICO = re.compile(r"\b(inovador|inovadora|revolucion|solução completa|experiência única|poderos[ao])", re.I)

# Setor de cada skill/agente próprio, por palavra-chave no nome ou no uso (o primeiro que casar vence).
REGRAS_SETOR = [
    ("integracoes", r"^integracao|whatsapp|instagram|mercado.pago|webhook"),
    ("juridico-direitos", r"licen|direito|origem|credito|crédito"),
    ("ti-testes", r"teste|qa\b|revis|auditor|verifica|lint|checagem|critica|crítica"),
    ("jogos-3d", r"jogo|game|blender|3d|godot|nivel|nível|unity"),
    ("video-motion", r"video|vídeo|motion|anima|corte|legenda|caption|hyperframes|render|edicao|edição|cena"),
    ("ia-audio", r"voz|narra|audio|áudio|kokoro|transcri|whisper|musica|música"),
    ("marketing", r"marketing|carrossel|social|seo|nicho|pauta|loja"),
    ("vendas-atendimento", r"crm|atendimento|chatbot|venda|cliente"),
    ("financeiro", r"custo|pagamento|orcamento|orçamento|financ"),
    ("ti-frontend", r"interface|site|frontend|front|tipografia|vue|nuxt|vite|css|landing"),
    ("ti-backend", r"api|backend|contrato|servidor|banco"),
    ("ti-infra", r"nuvem|gpu|deploy|hospedagem|pnpm"),
    ("automacao", r"automa|fila|lote|e-mail|email"),
    ("ia-ferramentas", r"modelo|ia\b|agente|plugin|contexto|obsidian"),
    ("conteudo", r"roteiro|texto|documenta|briefing|escrita|plano|plans|defuddle|markdown"),
    ("produto-design", r"design|arte|\bart\b|gosto|referencia|referência|estilo"),
    ("direcao", r"ideia|projeto|direcao|direção|retomada|passagem|diretor|orientador"),
]


def falha(msg: str) -> None:
    raise SystemExit(f"ERRO: {msg}")


def ler_setores() -> list[dict]:
    dados = json.loads(SETORES.read_text(encoding="utf-8"))
    return dados["setores"]


def ler_itens(ids_setor: set[str]) -> list[dict]:
    itens, vistos = [], set()
    for arquivo in sorted(ITENS.glob("*.txt")):
        setor = arquivo.stem
        if setor not in ids_setor:
            falha(f"{arquivo.name}: setor desconhecido (veja catalogo/setores.json)")
        for n, linha in enumerate(arquivo.read_text(encoding="utf-8").splitlines(), 1):
            if not linha.strip() or linha.lstrip().startswith("#"):
                continue
            campos = [c.strip() for c in linha.split(SEP)]
            onde = f"{arquivo.name}:{n}"
            if len(campos) != 9:
                falha(f"{onde}: esperava 9 campos separados por ' ¦ ', achei {len(campos)}")
            ident, nome, tipo, custo, licenca, site, instalar, requisitos, descricao = campos
            ident, _, icone = ident.partition("@")
            if not ID_OK.match(ident):
                falha(f"{onde}: id inválido '{ident}'")
            if ident in vistos:
                falha(f"{onde}: id repetido '{ident}'")
            if tipo not in TIPOS:
                falha(f"{onde}: tipo '{tipo}' fora de {sorted(TIPOS)}")
            if custo not in CUSTOS:
                falha(f"{onde}: custo '{custo}' deve ser g, gl ou p")
            if not site.startswith("https://"):
                falha(f"{onde}: o site oficial precisa começar com https://")
            if GENERICO.search(descricao):
                falha(f"{onde}: descrição genérica ('{GENERICO.search(descricao).group(0)}'); diga o que a ferramenta faz")
            vistos.add(ident)
            itens.append({
                "id": ident, "nome": nome, "tipo": tipo, "setor": setor, "custo": CUSTOS[custo],
                "licenca": licenca, "site": site, "instalar": instalar_seguro(instalar), "requisitos": requisitos,
                "descricao": descricao, "icone": icone or ident, "origem": "externo",
                "snowball": f'snowball search "{nome}"',
            })
    return itens


def setor_por_texto(texto: str) -> str:
    t = texto.lower()
    for setor, padrao in REGRAS_SETOR:
        if re.search(padrao, t):
            return setor
    return "direcao"


TRADUCOES = RAIZ / "recursos" / "traducoes-pt.json"


def itens_proprios(indice: list[dict]) -> list[dict]:
    traducoes = json.loads(TRADUCOES.read_text(encoding="utf-8")) if TRADUCOES.is_file() else {}
    saida = []
    for it in indice:
        if it.get("gerado_por") == "vitrine":
            continue
        cat = it.get("categoria", "")
        if cat == "skill instalável":
            tipo, cmd = "skill", f"snowball install skill {it['nome']}"
        elif cat == "agente por pacote":
            tipo, cmd = "agente", f"snowball install agent {it['nome']}"
        else:
            continue
        fonte = RAIZ / it["fonte"]
        if fonte.is_dir():
            fonte = fonte / "SKILL.md"
        nome = it["nome"]
        if fonte.is_file():
            corpo = re.sub(r"^---\n.*?\n---\n", "", fonte.read_text(encoding="utf-8"), count=1, flags=re.S)
            titulo = re.search(r"^#\s+(.+)$", corpo, flags=re.M)
            if titulo and len(titulo.group(1)) <= 70:
                candidato = titulo.group(1).strip().strip("*`")
                # "/comando — Título" vira só "Título"; um título-modelo ("<Questionnaire title>") não serve
                candidato = re.sub(r"^/[\w:.-]+\s+[—–-]\s+", "", candidato)
                if not candidato.startswith(("<", "/", "[")):
                    nome = candidato[:1].upper() + candidato[1:]
        saida.append({
            "id": f"kanex-{it['nome']}", "nome": nome, "tipo": tipo,
            "setor": setor_por_texto(it["nome"] + " " + traducoes.get(it["nome"], it.get("uso", ""))),
            "custo": "grátis", "licenca": it.get("licenca") or "MIT", "site": f"https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/{it['fonte']}",
            "instalar": cmd, "requisitos": "qualquer IA que leia Markdown; CLI snowball opcional",
            "descricao": traducoes.get(it["nome"], it.get("uso", "")), "icone": "", "origem": "kanex-snowball", "snowball": cmd, "slug": it["nome"],
        })
        if it.get("acervo"):  # trazida de outro projeto: o link e o crédito apontam para a origem
            saida[-1]["site"] = it.get("origem") or saida[-1]["site"]
            saida[-1]["autor"] = it.get("autor", "")
        original = it.get("uso_en") or (it.get("uso", "") if it["nome"] in traducoes else "")
        if original and original != saida[-1]["descricao"]:
            saida[-1]["descricao_en"] = original
    return saida


def copiar_icones(itens: list[dict], pacote: Path | None) -> None:
    usados = {i["icone"] for i in itens if i["icone"]}
    if pacote is None:
        for i in itens:
            if i["icone"] and not (ICONES / f"{i['icone']}.svg").is_file():
                i["icone"] = ""
        return
    origem = pacote / "icons"
    ICONES.mkdir(parents=True, exist_ok=True)
    for velho in ICONES.glob("*.svg"):
        if velho.stem not in usados:
            velho.unlink()
    for i in itens:
        svg = origem / f"{i['icone']}.svg" if i["icone"] else None
        if svg and svg.is_file():
            shutil.copyfile(svg, ICONES / svg.name)
        elif i["icone"]:
            i["icone"] = ""
    versao = json.loads((pacote / "package.json").read_text(encoding="utf-8"))["version"]
    (ICONES / "ORIGEM.md").write_text(
        "# Ícones de marca\n\n"
        f"Copiados do [Simple Icons](https://simpleicons.org) v{versao}, licença CC0-1.0 (domínio público).\n"
        "As marcas pertencem aos seus donos e aparecem só para identificar cada ferramenta.\n"
        "Gerado por `ferramentas/gerar_vitrine.py`.\n", encoding="utf-8")


PIPE_SHELL = re.compile(r"^\s*curl\s+(?P<flags>[^|]*?)(?P<url>https?://\S+)(?P<resto>[^|]*)\|\s*(?P<sh>ba)?sh\b.*$")


def instalar_seguro(cmd: str) -> str:
    """Troca "curl … | sh" por baixar, ler e só então rodar, como o kit pede em AGENTS.md (seção 11)."""
    m = PIPE_SHELL.match(cmd or "")
    if not m:
        return cmd
    shell = "bash" if m.group("sh") else "sh"
    return f"curl -fsSL {m.group('url')} -o instalar.sh && less instalar.sh && {shell} instalar.sh"


def catalogo_externo(externos: list[dict], setores: dict) -> list[dict]:
    """Mesmo formato de recursos/indice.json, com peso menor na busca ("referencia": true)."""
    return [{
        "nome": e["nome"], "categoria": f"{e['tipo']} · {setores[e['setor']]['nome']}",
        "uso": f"{e['descricao']} Custo: {e['custo']}. Requisitos: {e['requisitos']}.",
        "instalar": e["instalar"], "fonte": e["site"], "licenca": e["licenca"],
        "nivel_maturidade": 0, "referencia": True,
    } for e in externos]


def main() -> int:
    args = sys.argv[1:]
    pacote = Path(args[args.index("--icones") + 1]) if "--icones" in args else None
    setores = ler_setores()
    por_id = {s["id"]: s for s in setores}
    externos = ler_itens(set(por_id))
    indice = json.loads(INDICE.read_text(encoding="utf-8"))
    acervo = RAIZ / "recursos" / "acervo.json"
    if acervo.is_file():
        indice += json.loads(acervo.read_text(encoding="utf-8"))
    proprios = itens_proprios(indice)
    todos = externos + proprios
    copiar_icones(externos, pacote)
    contagem = {s["id"]: sum(1 for i in todos if i["setor"] == s["id"]) for s in setores}
    vitrine = {
        "gerado_por": "ferramentas/gerar_vitrine.py",
        "totais": {"itens": len(todos), "externos": len(externos), "proprios": len(proprios), "setores": len(setores)},
        "setores": [dict(s, total=contagem[s["id"]]) for s in setores],
        "itens": sorted(todos, key=lambda i: (i["setor"], i["origem"] != "kanex-snowball", i["nome"].lower())),
    }
    intencoes = RAIZ / "recursos" / "intencoes.json"
    if intencoes.is_file():  # pontos de partida da busca em linguagem do dia a dia (mesmos da CLI)
        vitrine["intencoes"] = json.loads(intencoes.read_text(encoding="utf-8"))["intencoes"]
    texto_vitrine = json.dumps(vitrine, ensure_ascii=False, indent=1) + "\n"
    texto_externo = json.dumps(catalogo_externo(externos, por_id), ensure_ascii=False, indent=0) + "\n"
    if "--checar" in args:
        if SAIDA.read_text(encoding="utf-8") != texto_vitrine or EXTERNO.read_text(encoding="utf-8") != texto_externo:
            print("Vitrine ou catálogo externo desatualizados: rode python -I ferramentas/gerar_vitrine.py")
            return 1
        return 0
    SAIDA.write_text(texto_vitrine, encoding="utf-8")
    EXTERNO.write_text(texto_externo, encoding="utf-8")
    vazios = [s for s, n in contagem.items() if n == 0]
    print(f"{len(todos)} itens ({len(externos)} externos, {len(proprios)} do Kanex Snowball) em {len(setores)} setores.")
    if vazios:
        print("Setores ainda vazios:", ", ".join(vazios))
    return 0


if __name__ == "__main__":
    sys.exit(main())
