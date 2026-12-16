from __future__ import annotations

import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "ferramentas"))

import calcular_maturidade as cm  # noqa: E402


class MaturidadeTest(unittest.TestCase):
    def test_catalogo_em_dia(self) -> None:
        r = subprocess.run([sys.executable, "-I", str(RAIZ / "ferramentas" / "calcular_maturidade.py"), "--checar"],
                           capture_output=True, text=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)

    def test_regras(self) -> None:
        self.assertEqual(cm.nivel({"referencia": True, "categoria": "skill instalável", "nome": "x"}, ""), 0)
        self.assertEqual(cm.nivel({"categoria": "programa jogos", "fonte": "https://godotengine.org/"}, ""), 1)
        self.assertEqual(cm.nivel({"categoria": "skill instalável", "nome": "nao-existe-mesmo"}, ""), 0)
        self.assertEqual(cm.nivel({"categoria": "skill instalável", "nome": "godot-do-zero-ao-jogavel"}, ""), 3)

    def test_palavra_comum_nao_conta_como_teste(self) -> None:
        self.assertFalse(cm._citado("access", 'patch.object(x, "access")'))
        self.assertTrue(cm._citado("access", "skills/access/SKILL.md"))
        self.assertTrue(cm._citado("seam-craft", '"seam-craft"'))


if __name__ == "__main__":
    unittest.main()
