#!/usr/bin/env python3
"""Executor categorizado das suítes de testes do Kanex Snowball.

Separa rigorosamente:
- unitarios
- integracao
- seguranca
- compatibilidade_nativa
- aceitacao_humana (explicitamente NÃO automatizável; exige revisão do fundador)
"""
from __future__ import annotations

import argparse
import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

SUITES = {
    "unitarios": [
        "tests.test_diretor",
        "tests.test_cli_universal",
        "tests.test_snowball_bootstrap",
    ],
    "integracao": [
        "tests.test_integracao_cli_e_orquestrador",
        "tests.test_adaptadores_e_busca",
        "tests.test_core_diretor",
        "tests.test_aceitacao_perfis",
    ],
    "seguranca": [
        "tests.test_seguranca_instaladores",
        "tests.contributions.test_governanca_snowball",
    ],
    "compatibilidade_nativa": [
        "tests.test_compatibilidade_nativa",
    ],
}


def run_category(name: str, verbosity: int = 1) -> dict:
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    for mod in SUITES[name]:
        suite.addTests(loader.loadTestsFromName(mod))
    runner = unittest.TextTestRunner(verbosity=verbosity)
    result = runner.run(suite)
    return {
        "categoria": name,
        "executados": result.testsRun,
        "falhas": len(result.failures),
        "erros": len(result.errors),
        "ignorados": len(result.skipped),
        "passou": result.wasSuccessful(),
    }


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--categoria", choices=["todas", *SUITES.keys()], default="todas")
    p.add_argument("-v", "--verbose", action="store_true")
    a = p.parse_args()

    cats = list(SUITES.keys()) if a.categoria == "todas" else [a.categoria]
    relatorio = [run_category(c, verbosity=2 if a.verbose else 1) for c in cats]
    tudo_ok = all(r["passou"] for r in relatorio)
    print(json.dumps({
        "categorias_automatizadas": relatorio,
        "aceitacao_humana": {
            "status": "pendente_avaliacao_expressa_do_fundador",
            "guia": "docs/historico/39-checklist-aceitacao-humana.md",
            "nota": "Qualidade criativa, identidade visual e aprovação de release nunca são substituídas por testes unitários.",
        },
        "sucesso_automatizado": tudo_ok,
    }, ensure_ascii=False, indent=2))
    return 0 if tudo_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
