#!/usr/bin/env python3
"""Gera docs/legal/creditos-de-terceiros.md a partir das licenças de cada skill.

Uso:
    python -I ferramentas/gerar_creditos_terceiros.py           # reescreve o arquivo
    python -I ferramentas/gerar_creditos_terceiros.py --checar  # só confere (para CI)

Regra: toda pasta em skills/ precisa ter LICENSE. Se o titular não for o Kanex,
a skill precisa aparecer em skills/ORIGENS.md com o link da versão copiada.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
SKILLS = RAIZ / "skills"
ORIGENS = SKILLS / "ORIGENS.md"
SAIDA = RAIZ / "docs" / "legal" / "creditos-de-terceiros.md"

NOMES_LICENCA = (
    ("Commons Clause", "MIT + Commons Clause"),
    ("Apache License", "Apache-2.0"),
    ("MIT License", "MIT"),
    ("Permission to use, copy, modify, and distribute", "MIT-0 / permissiva"),
    ("BSD", "BSD"),
    ("Creative Commons", "Creative Commons"),
    ("Mozilla Public License", "MPL-2.0"),
    ("GNU GENERAL PUBLIC LICENSE", "GPL"),
)


def tipo_licenca(texto: str) -> str:
    for marca, nome in NOMES_LICENCA:
        if marca.lower() in texto.lower():
            return nome
    return "ver arquivo"


def titular(texto: str) -> str:
    m = re.search(r"Copyright\s*(?:\(c\)|©)?\s*([^\n]+)", texto, re.I)
    if not m:
        return ""
    valor = re.sub(r"^(?:\d{4}(?:\s*[-–]\s*(?:\d{4}|PRESENT))?[,\s]*)+", "", m.group(1)).strip()
    if "owner or entity" in valor.lower() or "[" in valor:
        return ""
    return valor.strip(" .")


def item_terceiro(texto: str) -> bool:
    return "Apache License" in texto


def origens() -> dict[str, str]:
    mapa = {}
    for arquivo in (ORIGENS, SKILLS / "ORIGENS-ACERVO.md"):
        if arquivo.is_file():
            for nome, url in re.findall(r"\[([^\]]+)\]\((https?://[^)]+)\)", arquivo.read_text(encoding="utf-8")):
                mapa[nome.strip()] = url.strip()
    return mapa


def coletar():
    links = origens()
    proprias, terceiros, problemas = [], [], []
    for pasta in sorted(p for p in SKILLS.iterdir() if p.is_dir()):
        lic = next((p for p in pasta.iterdir() if p.name.lower() in {"license", "license.md", "license.txt", "licence"}), None)
        if lic is None:
            problemas.append(f"{pasta.name}: sem arquivo LICENSE")
            continue
        texto = lic.read_text(encoding="utf-8", errors="ignore")
        dono = titular(texto)
        url = links.get(pasta.name, "")
        if not dono and url and item_terceiro(texto):
            dono = "@" + url.split("github.com/")[1].split("/")[0] if "github.com/" in url else url
        item = {"nome": pasta.name, "licenca": tipo_licenca(texto), "titular": dono or "—", "origem": links.get(pasta.name, "")}
        if (not dono and item["licenca"] == "MIT-0 / permissiva") or dono.lower().startswith("kanex"):
            proprias.append(item)
        else:
            terceiros.append(item)
            if not item["origem"]:
                problemas.append(f"{pasta.name}: material de terceiros ({dono}) sem link em skills/ORIGENS.md")
    return proprias, terceiros, problemas


def gerar(proprias, terceiros) -> str:
    linhas = [
        "# Créditos de terceiros",
        "",
        "> Arquivo gerado por `ferramentas/gerar_creditos_terceiros.py`. Não edite à mão: rode o script.",
        "",
        "O Kanex Snowball reúne material próprio e material de outras pessoas e empresas, usado conforme a licença de cada um.",
        "Esta página diz **de onde cada coisa veio**, quem é o titular e qual licença se aplica.",
        "",
        "## Regras",
        "",
        "1. Toda skill tem o seu próprio arquivo `LICENSE` dentro da pasta. Ele vale sobre a licença geral do repositório.",
        "2. Material de terceiros só entra com licença que permita redistribuição e com o link da versão exata copiada",
        "   (registrado em [skills/ORIGENS.md](../../skills/ORIGENS.md)).",
        "3. Ferramentas, modelos de IA e serviços citados no catálogo **não são redistribuídos**: o catálogo aponta para o site",
        "   oficial, e o uso segue os termos de quem os publica.",
        "4. Marcas citadas (nomes de empresas, produtos e plataformas) pertencem aos seus donos e aparecem só para identificação.",
        "5. Se você é titular de algo aqui e quer correção de crédito ou remoção, abra uma issue ou siga [SECURITY.md](../../.github/SECURITY.md).",
        "",
        f"## Skills de terceiros ({len(terceiros)})",
        "",
        "| Skill | Titular | Licença | Origem |",
        "|---|---|---|---|",
    ]
    for i in terceiros:
        origem = f"[versão copiada]({i['origem']})" if i["origem"] else "pendente"
        linhas.append(f"| `{i['nome']}` | {i['titular']} | {i['licenca']} | {origem} |")
    linhas += [
        "",
        "## Outros materiais de terceiros",
        "",
        "| Material | Onde é usado | Titular | Licença | Origem |",
        "|---|---|---|---|---|",
        "| Ícones de marca (Simple Icons) | `site/assets/icones/` | Simple Icons e colaboradores | CC0-1.0 | [simpleicons.org](https://simpleicons.org) |",
        "| Fonte Unbounded (títulos do portal, nome na animação e banner) | `assets/fonts/`, `site/fonts/` | The Unbounded Project Authors | OFL-1.1 | [googlefonts/unbounded](https://github.com/googlefonts/unbounded) |",
        "| Fontes Atkinson Hyperlegible e JetBrains Mono (texto e código do portal) | carregadas do Google Fonts, sem cópia no repositório | Braille Institute; JetBrains | OFL-1.1 | [Google Fonts](https://fonts.google.com) |",
        "| Nomes e descrições de ferramentas | `catalogo/itens/` | texto próprio do Kanex Snowball | MIT | sites oficiais citados em cada item |",
        "",
        "As marcas exibidas pertencem aos seus donos. A presença de uma ferramenta no catálogo não significa parceria nem endosso.",
        "",
        f"## Skills próprias do Kanex Snowball ({len(proprias)})",
        "",
        "Criadas no projeto, sob MIT ou licença permissiva equivalente indicada na pasta:",
        "",
        ", ".join(f"`{i['nome']}`" for i in proprias) + ".",
        "",
    ]
    return "\n".join(linhas)


def main() -> int:
    proprias, terceiros, problemas = coletar()
    texto = gerar(proprias, terceiros)
    if "--checar" in sys.argv:
        atual = SAIDA.read_text(encoding="utf-8") if SAIDA.is_file() else ""
        if atual != texto:
            problemas.append("docs/legal/creditos-de-terceiros.md desatualizado: rode o gerador")
    else:
        SAIDA.write_text(texto, encoding="utf-8")
        print(f"{SAIDA.relative_to(RAIZ)}: {len(terceiros)} de terceiros, {len(proprias)} próprias")
    for p in problemas:
        print("PROBLEMA:", p)
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
