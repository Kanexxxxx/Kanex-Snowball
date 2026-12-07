import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import hashlib
import uuid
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
                          amostra_visual=self.gravar("visual.png"), amostra_de_voz=self.gravar("voz.wav"),
                          direitos_e_custo=self.gravar("direitos.md"), decisao_editorial="prova conferida",
                          recurso_visual="FFmpeg", provedor_voz="voz própria", modelo_voz="gravação",
                          revisao_da_amostra="conferida")
        if shutil.which("ffmpeg") and shutil.which("ffprobe"):
            for dados, nome in ((["-f","lavfi","-i","color=red:s=32x32","-frames:v","1"],"visual.png"),
                                 (["-f","lavfi","-i","sine=duration=1"],"voz.wav")):
                subprocess.run(["ffmpeg","-y","-v","error",*dados,str(self.raiz/nome)],
                               stdout=subprocess.DEVNULL,check=True)

    def relatorio(self,tipo,master):
        alvo=self.raiz/master
        registro = {"projeto_id":str(uuid.uuid5(uuid.NAMESPACE_URL,self.raiz.resolve().as_uri())),
                    "artefato":master,"sha256":hashlib.sha256(alvo.read_bytes()).hexdigest(),
                    "tipo":tipo,"responsavel":"revisor de teste","resultado":"conferido",
                    "momentos":[{"segundo":0.1,"observacao":"Primeiro ponto revisado."},
                                {"segundo":0.9,"observacao":"Segundo ponto revisado."}]}
        if tipo=="legenda":
            legenda=self.raiz/self.dados["legenda"]["evidencia"]
            registro["sha256_legenda"]=hashlib.sha256(legenda.read_bytes()).hexdigest()
            registro["alinhamento"]=[{"inicio":0.1,"fim":0.9}]
        return self.gravar(tipo+".json",json.dumps(registro))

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

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg e ffprobe necessários")
    def test_prova_documentada_libera_o_checklist_de_render(self):
        self.preparar()
        self.assertEqual(self.executar("render")[0], 0)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg e ffprobe necessários")
    def test_texto_com_extensao_de_midia_e_rejeitado(self):
        self.preparar()
        self.gravar("visual.png","Isto não é uma imagem.")
        self.gravar("voz.wav","Isto não é uma voz.")
        codigo,resultado=self.executar("render")
        self.assertEqual(codigo,2)
        self.assertEqual(len([e for e in resultado["erros"] if "mídia inválida" in e]), 2)

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg e ffprobe necessários")
    def test_arquivo_de_referencia_repetido_com_outros_nomes_e_rejeitado(self):
        self.preparar()
        self.dados["referencia"] = {"modo":"observada", "url":"https://example.org/",
                                    "analise":self.gravar("analise.md"), "motivo_sem_audio":"exemplo mudo",
                                    "quadros":["visual.png", "visual2.png", "visual3.png"]}
        for nome in self.dados["referencia"]["quadros"][1:]:
            shutil.copyfile(self.raiz / "visual.png", self.raiz / nome)
        codigo, resultado = self.executar("render")
        self.assertEqual(codigo, 2)
        self.assertTrue(any("Quadros reutilizados" in erro for erro in resultado["erros"]))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg e ffprobe necessários")
    def test_estimativa_de_tempo_reprova_e_escuta_pendente_fica_como_previa(self):
        self.preparar()
        teste = self.raiz / "master"
        subprocess.run([sys.executable, str(KIT / "ferramentas/piloto_local.py"), str(teste)],
                       stdout=subprocess.DEVNULL, check=True)
        master="master/piloto.mp4"
        srt="1\n00:00:00,100 --> 00:00:00,900\nOi, criador!\n"
        self.dados.update(master=master, relatorio_visual=self.relatorio("visual",master),
                          visualmente_conferido=True,
                          formato={"largura":180,"altura":320,"fps":24,"segundos_min":1,"segundos_max":3},
                          legenda={"modo":"por-caracteres","evidencia":self.gravar("legenda.srt",srt),
                                   "falas_esperadas":self.gravar("fala.txt","Oi, criador!")},
                          revisao_som="pendente")
        self.dados["legenda"]["relatorio"]=self.relatorio("legenda",master)
        codigo, resultado = self.executar("entrega")
        self.assertEqual(codigo, 2)
        self.assertTrue(any("sincronia" in erro for erro in resultado["erros"]))
        self.dados["legenda"]["modo"] = "revisao-manual"
        self.assertEqual(self.executar("entrega")[0], 3)
        self.dados.update(revisao_som="ouvido-e-conferido",relatorio_audio=self.relatorio("audio",master))
        self.assertEqual(self.executar("entrega")[0], 0)
        arquivo_master = self.raiz / master
        master_original = arquivo_master.read_bytes()
        with arquivo_master.open("ab") as arquivo:
            arquivo.write(b"\x00\x00\x00\x08free")
        self.assertTrue(any("SHA-256 não corresponde" in erro for erro in self.executar("entrega")[1]["erros"]))
        arquivo_master.write_bytes(master_original)
        rel=self.raiz/self.dados["legenda"]["relatorio"]
        registro=json.loads(rel.read_text(encoding="utf-8"))
        registro["alinhamento"]=[{"inicio":0.45,"fim":1.25}]
        rel.write_text(json.dumps(registro),encoding="utf-8")
        self.assertTrue(any("250 ms" in erro for erro in self.executar("entrega")[1]["erros"]))
        rel_texto=self.raiz/self.dados["relatorio_visual"]
        visual=json.loads(rel_texto.read_text(encoding="utf-8"))
        visual["projeto_id"]=str(uuid.uuid4())
        rel_texto.write_text(json.dumps(visual),encoding="utf-8")
        self.assertTrue(any("SHA-256 não corresponde" in erro for erro in self.executar("entrega")[1]["erros"]))
