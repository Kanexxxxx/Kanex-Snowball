import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))

from core.memoria import GerenciadorMemoria


class CoreDiretorEMemoriaTests(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.raiz = Path(td.name)

    def test_isolamento_camada_c_quarentena_e_carregamento_seletivo(self):
        mem = GerenciadorMemoria(KIT)
        self.assertFalse(mem.pode_carregar_como_instrucao("C"))
        self.assertTrue(mem.pode_carregar_como_instrucao("D"))
        self.assertTrue(mem.pode_carregar_como_instrucao("E"))
        with self.assertRaises(PermissionError):
            mem.validar_isolamento_quarentena(Path("quarentena/proposta-externa.md"))
        itens_web = mem.carregar_conhecimento_validado(dominio="sites", limite=5)
        self.assertTrue(len(itens_web) >= 1)
        self.assertTrue(all(it["camada"] in {"D", "E"} for it in itens_web))


if __name__ == "__main__":
    unittest.main()
