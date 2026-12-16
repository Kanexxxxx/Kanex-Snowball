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


    def test_cartoes_do_readme_em_dia(self) -> None:
        # os cartões em SVG trazem os mesmos números; se a contagem mudar, o gerador precisa rodar de novo
        import subprocess, sys
        r = subprocess.run([sys.executable, str(RAIZ / "ferramentas" / "gerar_cartoes_readme.py"), "--conferir"],
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stdout)
        nomes = ["entrar-celular", "entrar-computador", "entrar-catalogo", "entrar-contar"]
        nomes += [f"etapa-{k}" for k in range(1, 7)] + [f"numero-{k}" for k in range(1, 5)]
        for nome in nomes:
            self.assertIn(f"assets/brand/readme/{nome}.svg", self.readme)


if __name__ == "__main__":
    unittest.main()
