"""Registra a preparação real do projeto Kanex Snowball em múltiplas plataformas, sem instalar globalmente."""
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))

from ambiente import detectar, recomendar_estrategia  # noqa: E402

try:
    from adapters.plataformas import relatorio_compatibilidade
except ImportError:
    relatorio_compatibilidade = None


def _coletar_skills(raiz: Path) -> list[str]:
    achadas = set()
    for base in (raiz / ".claude/skills", raiz / ".agents/skills"):
        if base.is_dir():
            for p in base.glob("*/SKILL.md"):
                achadas.add(p.parent.name)
    return sorted(achadas)


def _coletar_agentes(raiz: Path) -> list[str]:
    achados = set()
    for base in (raiz / ".claude/agents", raiz / ".agents/agents"):
        if base.is_dir():
            for p in base.glob("*.md"):
                achados.add(p.stem)
    return sorted(achados)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("projeto", type=Path)
    p.add_argument("--revisao", required=True)
    p.add_argument("--pacote", required=True)
    a = p.parse_args()
    raiz = a.projeto.resolve()
    if not (raiz / ".projeto-diretor").is_file() or not re.fullmatch("[0-9a-f]{40}", a.revisao):
        p.error("A ativação precisa de um projeto do Kanex Snowball e uma revisão Git verificada.")
    local = raiz / ".agente-local"
    if not local.resolve().is_relative_to(raiz):
        p.error("O registro precisa ficar dentro do projeto.")
    local.mkdir(exist_ok=True)

    skills = _coletar_skills(raiz)
    agentes = _coletar_agentes(raiz)
    if not skills:
        p.error("O pacote inicial precisa trazer ao menos uma skill instalável.")

    diag = detectar()
    estrategia = recomendar_estrategia(diag)
    compat = relatorio_compatibilidade(raiz) if relatorio_compatibilidade else {}

    registro = {
        "protocolo": 2,
        "ecossistema": "Kanex Snowball",
        "revisao": a.revisao,
        "pacote_inicial": a.pacote,
        "verificado_em": datetime.now(timezone.utc).isoformat(),
        "diagnostico": diag,
        "estrategia_inicial": estrategia,
        "skills": skills,
        "agentes": agentes,
        "adaptadores": compat,
        "aviso_verificacao": (
            "Este registro comprova a presença local dos arquivos e o diagnóstico do ambiente. "
            "Ele NÃO comprova que um modelo externo de IA leu ou seguiu as instruções nativamente."
        ),
    }
    destino = local / "ativacao.json"
    if destino.exists():
        p.error("Esta pasta já tem um registro de ativação. Confira o arquivo existente.")
    with destino.open("x", encoding="utf-8") as arq:
        json.dump(registro, arq, ensure_ascii=False, indent=2)
    print(
        json.dumps(
            {
                "ativacao": str(destino),
                "revisao": a.revisao,
                "skills": skills,
                "agentes": agentes,
                "ferramentas": diag["comandos"],
                "perfil_hardware": estrategia["perfil"],
            },
            ensure_ascii=True,
        )
    )


if __name__ == "__main__":
    main()
