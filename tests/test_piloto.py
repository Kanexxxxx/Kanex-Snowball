import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
REV = "a" * 40


class EvidenciasDoPiloto(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name)
        self.ficha = self.raiz / "ficha.json"
        self.dados = json.loads((KIT / "templates/piloto-evidencias.json").read_text(encoding="utf-8"))

    def gravar(self, caminho, texto="evidência sintética"):
        arquivo = self.raiz / caminho
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(texto, encoding="utf-8")
        return caminho

    def executar(self, fase):
        self.ficha.write_text(json.dumps(self.dados), encoding="utf-8")
        proc = subprocess.run([sys.executable, str(KIT / "ferramentas/piloto_gate.py"),
                               fase, str(self.ficha), "--projeto", str(self.raiz)],
                              capture_output=True, text=True, encoding="utf-8",
                              env={**os.environ, "PYTHONUTF8": "1"})
        return proc.returncode, json.loads(proc.stdout)

    def preparar(self):
        self.gravar(".agente-local/ativacao.json", json.dumps(
            {"revisao": REV, "diagnostico": {"sistema":"teste"}, "skills":["teste"], "agentes":["teste"]}))
        self.dados.update(revisao_biblioteca=REV, id="ensaio",
                          referencia={"modo":"dispensada-pelo-criador","decisao_criador":"exemplo sintético"},
                          direcao=self.gravar("direcao.md"), roteiro=self.gravar("roteiro.md"),
                          amostra_visual=self.gravar("visual.md"), amostra_de_voz=self.gravar("voz.md"),
                          direitos_e_custo=self.gravar("direitos.md"), decisao_editorial="prova conferida",
                          recurso_visual="FFmpeg", provedor_voz="voz própria", modelo_voz="gravação",
                          revisao_da_amostra="conferida")

    def test_link_sem_observacao_nao_libera_render(self):
        self.preparar()
        self.dados["referencia"] = {"modo":"observada","url":"https://example.org/"}
        codigo, resultado = self.executar("render")
        self.assertEqual(codigo, 2)
        self.assertTrue(any("três quadros" in erro for erro in resultado["erros"]))

    def test_revisao_nao_confere_com_ativacao(self):
        self.preparar()
        self.dados["revisao_biblioteca"] = "b" * 40
        codigo, resultado = self.executar("render")
        self.assertEqual(codigo, 2)
        self.assertTrue(any("revisão" in erro for erro in resultado["erros"]))

    def test_prova_documentada_libera_o_checklist_de_render(self):
        self.preparar()
        self.assertEqual(self.executar("render")[0], 0)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg e ffprobe necessários")
    def test_estimativa_de_tempo_reprova_e_escuta_pendente_fica_como_previa(self):
        self.preparar()
        teste = self.raiz / "master"
        subprocess.run([sys.executable, str(KIT / "ferramentas/piloto_local.py"), str(teste)],
                       stdout=subprocess.DEVNULL, check=True)
        self.dados.update(master="master/piloto.mp4", relatorio_visual=self.gravar("qa.md"),
                          visualmente_conferido=True,
                          formato={"largura":180,"altura":320,"fps":24,"segundos_min":1,"segundos_max":3},
                          legenda={"modo":"por-caracteres","evidencia":self.gravar("legenda.srt")},
                          revisao_som="pendente")
        codigo, resultado = self.executar("entrega")
        self.assertEqual(codigo, 2)
        self.assertTrue(any("sincronia" in erro for erro in resultado["erros"]))
        self.dados["legenda"]["modo"] = "revisao-manual"
        self.assertEqual(self.executar("entrega")[0], 3)
        self.dados.update(revisao_som="ouvido-e-conferido",relatorio_audio=self.gravar("audicao.md"))
        self.assertEqual(self.executar("entrega")[0], 0)
