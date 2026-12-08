"""Concilia recursos/indice.json, recursos/curadoria.json, skills/ e recursos/agentes/ com níveis de maturidade 0-4."""
from __future__ import annotations

import json
import re
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]


def _descricao_frontmatter(md_path: Path) -> str:
    txt = md_path.read_text(encoding="utf-8-sig")
    if txt.startswith("---"):
        partes = txt.split("---", 2)
        if len(partes) >= 3:
            m = re.search(r"^description:\s*(.*?)(?=^\w[\w-]*:|\Z)", partes[1], re.M | re.S)
            if m:
                return " ".join(m.group(1).strip(" >-|'\n\"").split())
    return "Recurso da biblioteca Kanex Snowball."


def conciliar() -> dict:
    indice_path = KIT / "recursos/indice.json"
    curadoria_path = KIT / "recursos/curadoria.json"

    indice_atual = json.loads(indice_path.read_text(encoding="utf-8"))
    curadoria_atual = json.loads(curadoria_path.read_text(encoding="utf-8"))
    atribuicoes = json.loads((KIT / "recursos/atribuicoes-skills.json").read_text(encoding="utf-8"))
    atribuicoes_por_skill = {item["nome"]: item for item in atribuicoes}

    # Preserva entradas externas (ferramentas/modelos/serviços) atribuindo maturidade 1 (analisado) ou 2 (integrado)
    externos = []
    for item in indice_atual:
        cat = item.get("categoria", "")
        if cat not in {"skill instalável", "agente por pacote"}:
            copia = dict(item)
            copia.setdefault("nivel_maturidade", 1)
            externos.append(copia)

    # Skills reais distribuídas em skills/
    skills_reais = {}
    for sk_md in sorted((KIT / "skills").glob("*/SKILL.md")):
        nome = sk_md.parent.name
        tam = len(sk_md.read_text(encoding="utf-8-sig"))
        tem_lic = (sk_md.parent / "LICENSE").is_file()
        # Nível 2 = autorizado e integrado; Nível 3 = aprofundado e coberto por validação de catálogo/testes
        mat = 3 if (tem_lic and tam >= 900) else (2 if tem_lic else 1)
        skills_reais[nome] = {
            **atribuicoes_por_skill.get(nome, {}),
            "nome": nome,
            "categoria": "skill instalável",
            "uso": _descricao_frontmatter(sk_md),
            "nivel_maturidade": mat,
        }

    # Agentes reais distribuídos em recursos/agentes/
    agentes_reais = {}
    for ag_md in sorted((KIT / "recursos/agentes").glob("*.md")):
        if ag_md.stem.upper() == "README":
            continue
        nome = ag_md.stem
        agentes_reais[nome] = {
            "nome": nome,
            "categoria": "agente por pacote",
            "uso": _descricao_frontmatter(ag_md),
            "fonte": f"recursos/agentes/{nome}.md",
            "validacao": "Especialista distribuído na biblioteca oficial.",
            "nivel_maturidade": 2,
        }

    novo_indice = externos + list(skills_reais.values()) + list(agentes_reais.values())
    indice_path.write_text(json.dumps(novo_indice, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Concilia curadoria.json para refletir com exatidão quais itens estão distribuídos
    atualizados_curadoria = 0
    for item in curadoria_atual:
        nome = item.get("nome", "")
        tipo = item.get("tipo", "")
        if tipo == "skill" and nome in skills_reais:
            item["estado"] = "distribuído na biblioteca"
            item["nivel_maturidade"] = skills_reais[nome]["nivel_maturidade"]
            atualizados_curadoria += 1
        elif tipo == "agente" and nome in agentes_reais:
            item["estado"] = "distribuído na biblioteca"
            item["nivel_maturidade"] = agentes_reais[nome]["nivel_maturidade"]
            atualizados_curadoria += 1
        else:
            item["nivel_maturidade"] = 0

    curadoria_path.write_text(json.dumps(curadoria_atual, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {
        "total_indice": len(novo_indice),
        "ferramentas_externas": len(externos),
        "skills_distribuidas": len(skills_reais),
        "agentes_distribuidos": len(agentes_reais),
        "curadoria_total": len(curadoria_atual),
        "curadoria_marcados_distribuidos": atualizados_curadoria,
    }


if __name__ == "__main__":
    print(json.dumps(conciliar(), ensure_ascii=False, indent=2))
