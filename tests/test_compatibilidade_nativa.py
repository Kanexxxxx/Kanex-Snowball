"""Testes de COMPATIBILIDADE NATIVA: distingue rigorosamente materialização de execução real em cliente."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from ferramentas import testar_compatibilidade_ia as compat


class CompatibilidadeNativaTest(unittest.TestCase):
    def test_materializacao_cinco_ambientes_sem_forjar_verificacao_nativa(self):
        res = compat.testar_todos(executar_clientes_reais=False)
        self.assertIn("NÃO equivalem a comprovação nativa", res["aviso_honestidade"])
        ambs = res["ambientes"]
        self.assertEqual(set(ambs.keys()), {"claude", "antigravity", "codex", "gemini", "portatil"})
        for nome, dados in ambs.items():
            self.assertTrue(dados["configuracao_materializada"], f"Falha em {nome}")
            self.assertIn("briefing-de-site", dados["skills_materializadas"])
            self.assertIn("arquiteto-de-site", dados["agentes_materializados"])
            self.assertNotEqual(dados["teste_cliente_real"]["status"], "cliente_real_verificado")


if __name__ == "__main__":
    unittest.main()
