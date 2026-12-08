from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest

AGENDA = Path(__file__).resolve().parents[1] / "exemplos" / "agenda-oficinas" / "agenda.py"
modulo = runpy.run_path(str(AGENDA))
analisar = modulo["analisar"]
ENTRADA = modulo["ENTRADA"]


class AgendaOficinasTest(unittest.TestCase):
    def test_contiguidade_bom_e_outras_salas_ou_dias(self):
        esperado = {"conflitos": [[2, 4], [3, 4]], "invalidas": [7, 8]}
        self.assertEqual(analisar(ENTRADA), esperado)
        self.assertEqual(analisar("\ufeff" + ENTRADA), esperado)

    def test_linha_malformada_e_ordem_de_colunas(self):
        entrada = ('sala,data,responsavel,fechamento,abertura\n'
                   'azul,07/12/2026,"ruim"depois,09:00,08:00\n'
                   'verde,07/12/2026,Lu,09:00,08:00\n'
                   'verde,07/12/2026,Noa,09:00,08:00\n')
        self.assertEqual(analisar(entrada), {"conflitos": [[3, 4]], "invalidas": [2]})

    def test_html_sem_reservas_preserva_arquivos(self):
        with tempfile.TemporaryDirectory() as pasta:
            origem = Path(pasta, "agenda da oficina.csv")
            destino = Path(pasta, "revisao.html")
            cabecalho = (ENTRADA.splitlines()[0] + "\n").encode("utf-8-sig")
            origem.write_bytes(cabecalho)
            cmd = [sys.executable, str(AGENDA), str(origem), "--relatorio-html", str(destino)]
            subprocess.run(cmd, check=True, capture_output=True)
            relatorio = destino.read_text(encoding="utf-8")
            self.assertIn("Nenhum conflito ou linha inválida", relatorio)
            self.assertIn('name="viewport"', relatorio)
            self.assertNotEqual(subprocess.run(cmd, capture_output=True).returncode, 0)
            self.assertEqual(origem.read_bytes(), cabecalho)
            self.assertEqual(destino.read_text(encoding="utf-8"), relatorio)
