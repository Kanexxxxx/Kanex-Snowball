"""Os montadores do Xinka precisam abrir fonte também fora do Windows."""
import importlib.util
import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
XINKA = RAIZ / "ferramentas" / "xinka"


class FontesXinkaTest(unittest.TestCase):
    def test_nenhum_script_abre_fonte_direto(self):
        for p in XINKA.glob("*.py"):
            if p.name == "_fontes.py":
                continue
            self.assertNotIn("ImageFont.truetype(", p.read_text(encoding="utf-8"), p.name)

    def test_quem_usa_fonte_importa_o_carregador(self):
        for p in XINKA.glob("*.py"):
            t = p.read_text(encoding="utf-8")
            if "fonte_ttf(" in t and p.name != "_fontes.py":
                self.assertRegex(t, re.compile(r"^from _fontes import fonte_ttf", re.M), p.name)

    @unittest.skipUnless(importlib.util.find_spec("PIL"), "Pillow não instalado")
    def test_caminho_do_windows_tem_alternativa(self):
        spec = importlib.util.spec_from_file_location("_fontes", XINKA / "_fontes.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        fonte = mod.fonte_ttf(r"C:\Windows\Fonts\nao-existe-Inkfree.ttf", 40)
        self.assertGreater(fonte.getbbox("Olá")[2], 0)


if __name__ == "__main__":
    unittest.main()
