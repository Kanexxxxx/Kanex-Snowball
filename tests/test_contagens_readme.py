"""Os números da lista "O que tem dentro" do README batem com o que existe no repositório."""
from __future__ import annotations

import json
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "ferramentas"))

import gerar_creditos_terceiros as creditos  # noqa: E402


def milhar(n: int) -> str:
    return f"{n:,}".replace(",", ".")


class ContagensReadmeTest(unittest.TestCase):
    def setUp(self) -> None:
        self.readme = (RAIZ / "README.md").read_text(encoding="utf-8")

    def test_skills_proprias_e_de_terceiros(self) -> None:
        total = len(list((RAIZ / "skills").glob("*/SKILL.md")))
        proprias, terceiros, _ = creditos.coletar()
        self.assertEqual(len(proprias) + len(terceiros), total)
        self.assertIn(f"**{total} skills** ({len(proprias)} do Kanex + {len(terceiros)} de terceiros", self.readme)

    def test_especialistas(self) -> None:
        agentes = [p for p in (RAIZ / "recursos" / "agentes").glob("*.md") if p.stem.upper() != "README"]
        acervo = json.loads((RAIZ / "recursos" / "acervo.json").read_text(encoding="utf-8"))
        de_fora = sum(1 for i in acervo if i.get("categoria") == "agente por pacote")
        self.assertIn(f"**{len(agentes)} especialistas** ({len(agentes) - de_fora} do Kanex + {de_fora} de terceiros)", self.readme)

    def test_pacotes(self) -> None:
        self.assertIn(f"**{len(list((RAIZ / 'pacotes').glob('*.txt')))} pacotes**", self.readme)

    def test_catalogo_do_portal(self) -> None:
        t = json.loads((RAIZ / "site" / "data" / "vitrine.json").read_text(encoding="utf-8"))["totais"]
        self.assertIn(f"**{milhar(t['itens'])} itens** em {t['setores']} setores ({t['proprios']} do kit + {t['externos']} "
                      "ferramentas externas)", self.readme)


if __name__ == "__main__":
    unittest.main()
