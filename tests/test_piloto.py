import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
import zlib
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
REV = "a" * 40


def criar_png_valido(caminho: Path, cor_rgb=(10, 20, 30)):
    """Gera um arquivo PNG 2x2 real e decodificável usando apenas stdlib."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    r, g, b = cor_rgb
    raw = b"".join(b"\x00" + bytes([r, g, b]) * 2 for _ in range(2))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", 2, 2, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b"")
    caminho.write_bytes(png)


def criar_wav_valido(caminho: Path):
    """Gera um arquivo WAV PCM 16-bit real usando apenas stdlib."""
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(caminho), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(b"\x00\x00" * 1600)


class EvidenciasDoPiloto(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name)
        self.ficha = self.raiz / "ficha.json"
        self.dados = json.loads((KIT / "templates/piloto-evidencias.json").read_text(encoding="utf-8"))

    def gravar(self, caminho, texto="Evidência técnica estruturada e verificada no piloto."):
        arquivo = self.raiz / caminho
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        arquivo.write_text(texto, encoding="utf-8")
        return caminho

    def executar(self, fase):
        self.ficha.write_text(json.dumps(self.dados, ensure_ascii=False), encoding="utf-8")
        proc = subprocess.run(
            [sys.executable, str(KIT / "ferramentas/piloto_gate.py"), fase, str(self.ficha), "--projeto", str(self.raiz)],
            capture_output=True, text=True, encoding="utf-8",
            env={**os.environ, "PYTHONUTF8": "1"},
        )
        return proc.returncode, json.loads(proc.stdout)

    def preparar(self):
        self.gravar(
            ".agente-local/ativacao.json",
            json.dumps({"revisao": REV, "diagnostico": {"sistema": "teste"}, "skills": ["teste"], "agentes": ["teste"]}),
        )
        criar_png_valido(self.raiz / "amostra_visual.png", (10, 40, 80))
        criar_wav_valido(self.raiz / "amostra_voz.wav")
        self.dados.update(
            revisao_biblioteca=REV,
            id="ensaio",
            referencia={"modo": "dispensada-pelo-criador", "decisao_criador": "exemplo verificado"},
            direcao=self.gravar("direcao.md"),
            roteiro=self.gravar("roteiro.md"),
            amostra_visual="amostra_visual.png",
            amostra_de_voz="amostra_voz.wav",
            direitos_e_custo=self.gravar("direitos.md"),
            decisao_editorial="prova conferida",
            recurso_visual="FFmpeg",
            provedor_voz="voz própria",
            modelo_voz="gravação",
            revisao_da_amostra="conferida",
        )

    def test_link_sem_observacao_nao_libera_render(self):
        self.preparar()
        self.dados["referencia"] = {"modo": "observada", "url": "https://example.org/"}
        codigo, resultado = self.executar("render")
        self.assertEqual(codigo, 2)
        self.assertTrue(any("três quadros" in erro for erro in resultado["erros"]))

    def test_revisao_nao_confere_com_ativacao(self):
        self.preparar()
        self.dados["revisao_biblioteca"] = "b" * 40
        codigo, resultado = self.executar("render")
        self.assertEqual(codigo, 2)
        self.assertTrue(any("revisão" in erro for erro in resultado["erros"]))

    def test_prova_real_libera_render_e_separa_tres_camadas(self):
        self.preparar()
        codigo, resultado = self.executar("render")
        self.assertEqual(codigo, 0)
        self.assertEqual(resultado["camadas"]["camada_1_tecnica"], "aprovada")
        self.assertEqual(resultado["camadas"]["camada_2_revisao_especializada"], "conferida")
        self.assertEqual(resultado["camadas"]["camada_3_aprovacao_humana"], "pendente")

    def test_negativo_texto_renomeado_para_png_rejeitado(self):
        self.preparar()
        self.gravar("falso.png", "isto nao e uma imagem png, apenas texto")
        self.dados["amostra_visual"] = "falso.png"
        codigo, resultado = self.executar("render")
        self.assertEqual(codigo, 2)
        self.assertTrue(any("PNG inválido" in e for e in resultado["erros"]))

    def test_negativo_texto_renomeado_para_wav_rejeitado(self):
        self.preparar()
        self.gravar("falso.wav", "isto nao e um audio wav, apenas texto")
        self.dados["amostra_de_voz"] = "falso.wav"
        codigo, resultado = self.executar("render")
        self.assertEqual(codigo, 2)
        self.assertTrue(any("WAV inválido" in e for e in resultado["erros"]))

    def test_negativo_quadros_falsos_e_duplicados_rejeitados(self):
        self.preparar()
        criar_png_valido(self.raiz / "q1.png", (1, 2, 3))
        criar_png_valido(self.raiz / "q2.png", (1, 2, 3))  # igual a q1!
        self.gravar("q3.png", "texto fingindo ser png")
        self.dados["referencia"] = {
            "modo": "observada",
            "url": "https://example.org/ref",
            "analise": self.gravar("analise.md"),
            "quadros": ["q1.png", "q2.png", "q3.png"],
            "motivo_sem_audio": "referência muda",
        }
        codigo, resultado = self.executar("render")
        self.assertEqual(codigo, 2)
        self.assertTrue(any("PNG inválido" in e for e in resultado["erros"]))
        self.assertTrue(any("reutilizados" in e for e in resultado["erros"]))

    def test_negativo_arquivo_alterado_apos_revisao_hash_divergente(self):
        self.preparar()
        hash_original = hashlib.sha256((self.raiz / "amostra_visual.png").read_bytes()).hexdigest()
        self.dados["hashes_revisados"] = {"amostra_visual.png": hash_original}
        self.assertEqual(self.executar("render")[0], 0)
        # Modifica o artefato depois da revisão
        criar_png_valido(self.raiz / "amostra_visual.png", (200, 10, 10))
        codigo, resultado = self.executar("render")
        self.assertEqual(codigo, 2)
        self.assertTrue(any("alterado após a revisão" in e for e in resultado["erros"]))

    def test_negativo_relatorio_vazio_e_caminho_externo(self):
        self.preparar()
        self.gravar("direcao.md", "   ")
        self.dados["roteiro"] = "../fora-do-projeto.md"
        codigo, resultado = self.executar("render")
        self.assertEqual(codigo, 2)
        self.assertTrue(any("vazio ou insuficiente" in e for e in resultado["erros"]))
        self.assertTrue(any("roteiro" in e for e in resultado["erros"]))

    @unittest.skipUnless(shutil.which("ffmpeg") and shutil.which("ffprobe"), "ffmpeg e ffprobe necessários")
    def test_estimativa_de_tempo_reprova_e_escuta_pendente_fica_como_previa(self):
        self.preparar()
        teste = self.raiz / "master"
        subprocess.run([sys.executable, str(KIT / "ferramentas/piloto_local.py"), str(teste)], stdout=subprocess.DEVNULL, check=True)
        self.dados.update(
            master="master/piloto.mp4",
            relatorio_visual=self.gravar("qa.md", "00:00-00:02: cena conferida sem defeitos visuais."),
            visualmente_conferido=True,
            formato={"largura": 180, "altura": 320, "fps": 24, "segundos_min": 1, "segundos_max": 3},
            legenda={"modo": "por-caracteres", "evidencia": self.gravar("legenda.srt", "1\n00:00:00,000 --> 00:00:01,000\nOi")},
            revisao_som="pendente",
        )
        codigo, resultado = self.executar("entrega")
        self.assertEqual(codigo, 2)
        self.assertTrue(any("sincronia" in erro for erro in resultado["erros"]))
        self.dados["legenda"]["modo"] = "revisao-manual"
        self.assertEqual(self.executar("entrega")[0], 3)
        self.dados.update(
            revisao_som="ouvido-e-conferido",
            relatorio_audio=self.gravar("audicao.md", "00:00-00:02: voz clara sem clipping."),
            aprovacao_humana={"aprovado": True, "aprovado_por": "criador-teste"},
        )
        codigo_final, res_final = self.executar("entrega")
        self.assertEqual(codigo_final, 0)
        self.assertEqual(res_final["camadas"]["camada_3_aprovacao_humana"], "aprovada")


if __name__ == "__main__":
    unittest.main()
