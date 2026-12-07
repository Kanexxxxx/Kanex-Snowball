import json
import tempfile
import unittest
from pathlib import Path

from core import conhecimento, diretor
from setup.biblioteca import busca_ordenada


class DiretorTest(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.raiz = Path(pasta.name).resolve()
        (self.raiz/".projeto-diretor").touch()
        (self.raiz/"prova.md").write_text("Problema observado no ambiente de teste.",encoding="utf-8")

    def registrar(self, etapa, estado="concluido", responsavel="diretor"):
        return diretor.registrar(self.raiz,etapa,estado,"Evidência local",["prova.md"] if estado=="concluido" else [],responsavel)

    def test_retomada_e_invalidacao_por_mudanca(self):
        with self.assertRaisesRegex(ValueError,"Pré-condição"):
            self.registrar("viabilidade")
        self.registrar("descoberta")
        self.registrar("viabilidade")
        self.assertEqual(diretor.estado(self.raiz)["viabilidade"]["estado"],"concluido")
        (self.raiz/"prova.md").write_text("Novo objetivo.",encoding="utf-8")
        self.assertEqual(diretor.estado(self.raiz)["descoberta"]["estado"],"revalidar")
        self.assertEqual(diretor.estado(self.raiz)["viabilidade"]["estado"],"revalidar")
        self.registrar("descoberta")
        self.registrar("viabilidade")
        self.assertEqual(diretor.estado(self.raiz)["viabilidade"]["estado"],"concluido")

    def test_decisao_humana_requer_responsavel_declarado(self):
        for etapa in list(diretor.ETAPAS)[:8]:
            self.registrar(etapa,responsavel="revisor" if etapa=="revisao-especializada" else "diretor")
        with self.assertRaisesRegex(ValueError,"humana"):
            self.registrar("aprovacao-humana")
        self.registrar("aprovacao-humana",responsavel="humano")
        self.assertEqual(diretor.estado(self.raiz)["aprovacao-humana"]["estado"],"concluido")

    def test_prova_fora_da_raiz_e_rejeitada(self):
        with self.assertRaises(ValueError):
            diretor.registrar(self.raiz,"descoberta","concluido","Conteúdo privado",["../prova.md"],"diretor")

    def test_diario_aceita_caminho_alternativo_da_mesma_pasta(self):
        subpasta = self.raiz / "subpasta"
        subpasta.mkdir()
        mesma_raiz = subpasta / ".."
        diretor.registrar(mesma_raiz, "descoberta", "concluido", "Evidência local", ["prova.md"], "diretor")
        self.assertEqual(diretor.estado(mesma_raiz)["descoberta"]["estado"], "concluido")

    def test_contribuicao_exige_consentimento_e_ausencia_de_dados_privados(self):
        proposta = self.raiz / "proposta.json"
        dados = dict.fromkeys(conhecimento.CAMPOS_PUBLICOS, "Exemplo sintético de teste.")
        dados["consentimento_para_propor"] = False
        proposta.write_text(json.dumps(dados), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Autorize"):
            conhecimento.preparar_para_revisao(self.raiz, proposta.name)
        dados["consentimento_para_propor"] = True
        dados["contexto"] = "Pessoa sintética, contato " + "teste@" + "example.invalid."
        proposta.write_text(json.dumps(dados), encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "sanitizado"):
            conhecimento.preparar_para_revisao(self.raiz, proposta.name)
        dados["contexto"] = "Exemplo com dados fictícios de um livro local."
        proposta.write_text(json.dumps(dados), encoding="utf-8")
        ident = conhecimento.preparar_para_revisao(self.raiz, proposta.name)
        quarentena = self.raiz / ".agente-local/contribuicoes-em-revisao" / (ident + ".json")
        self.assertEqual(json.loads(quarentena.read_text(encoding="utf-8"))["estado"], "aguarda-revisao")

    def test_busca_cobre_equivalencias_no_catalogo_real(self):
        raiz = Path(__file__).resolve().parents[1]
        dados = json.loads((raiz/"recursos/indice.json").read_text(encoding="utf-8"))
        consultas = {"sincronizar legenda e locução":"qa-narracao-sync",
                     "pagamento com gateway":"Mercado Pago","jogo roblox":"Roblox Studio"}
        for pergunta, esperado in consultas.items():
            with self.subTest(pergunta=pergunta):
                self.assertIn(esperado,{item["nome"] for item,_ in busca_ordenada(dados,pergunta,6)})
