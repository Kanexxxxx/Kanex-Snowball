"""Gera site/data/catalogo.json diretamente a partir dos manifestos reais do repositório."""
from __future__ import annotations

import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]


def _git_sha() -> str | None:
    try:
        pendencias = subprocess.check_output(
            ["git", "status", "--porcelain", "--untracked-files=no"], cwd=KIT, text=True, timeout=10
        )
        if pendencias:
            return None
        return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=KIT, text=True, timeout=10).strip()
    except (OSError, subprocess.SubprocessError):
        return None


def gerar() -> dict:
    indice = json.loads((KIT / "recursos/indice.json").read_text(encoding="utf-8"))
    modelos_raw = json.loads((KIT / "models/catalogo.json").read_text(encoding="utf-8"))
    conhecimento = json.loads((KIT / "knowledge/indice.json").read_text(encoding="utf-8"))
    pacotes = sorted(p.stem for p in (KIT / "pacotes").glob("*.txt"))

    itens = []
    for x in indice:
        cat = x.get("categoria", "")
        if cat == "skill instalável":
            tipo = "skill"
            cmd = f"python biblioteca.py instalar MeuProjeto {x['nome']} --recurso skill"
        elif cat == "agente por pacote":
            tipo = "agente"
            cmd = f"python setup/biblioteca.py instalar MeuProjeto {x['nome']} --recurso agente"
        else:
            tipo = "ferramenta"
            cmd = f"python setup/biblioteca.py buscar \"{x['nome']}\""
        itens.append(
            {
                "nome": x["nome"],
                "tipo": tipo,
                "categoria": cat,
                "uso": x.get("uso", ""),
                "fonte": x.get("fonte", ""),
                "maturidade": x.get("nivel_maturidade", 1),
                "comando": cmd,
            }
        )

    for m in modelos_raw.get("modelos", []):
        itens.append(
            {
                "nome": m["nome"],
                "tipo": "modelo",
                "categoria": f"modelo IA · {m['categoria']}",
                "uso": f"{m['tipo_execucao']} | VRAM min: {m['vram_min_gb']} GB | Licença pesos: {m['licenca_pesos']}. {m['limitacoes']}",
                "fonte": m["fonte_oficial"],
                "maturidade": m.get("nivel_maturidade", 1),
                "comando": m.get("comando_referencia", ""),
            }
        )

    for k in conhecimento:
        itens.append(
            {
                "nome": k["titulo"],
                "tipo": "conhecimento",
                "categoria": f"conhecimento · {k['dominio']}",
                "uso": k["resumo"],
                "fonte": k["arquivo"],
                "maturidade": 4 if k.get("estado_validacao") == "validado" else 2,
                "comando": f"# Camada {k['camada']} · {k['id']}",
            }
        )

    saida = {
        "gerado_em": datetime.now(timezone.utc).isoformat(),
        "revisao_git": _git_sha(),
        "totais": {
            "skills": sum(1 for x in itens if x["tipo"] == "skill"),
            "agentes": sum(1 for x in itens if x["tipo"] == "agente"),
            "modelos": sum(1 for x in itens if x["tipo"] == "modelo"),
            "ferramentas": sum(1 for x in itens if x["tipo"] == "ferramenta"),
            "conhecimentos": sum(1 for x in itens if x["tipo"] == "conhecimento"),
            "pacotes": len(pacotes),
        },
        "pacotes": pacotes,
        "itens": itens,
    }
    destino = KIT / "site" / "data" / "catalogo.json"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(json.dumps(saida, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return saida["totais"]


if __name__ == "__main__":
    print(json.dumps(gerar(), ensure_ascii=False, indent=2))
