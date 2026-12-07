import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))

from core.diretor import DiretorProjeto, PerfilHumano
from core.memoria import GerenciadorMemoria


class CoreDiretorEMemoriaTests(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.raiz = Path(td.name)

    def test_precondicoes_impedem_pular_etapas(self):
        d = DiretorProjeto(self.raiz, dominio="sites")
        with self.assertRaises(ValueError):
            d.concluir_etapa("producao", evidencias=["site-criado"])

    def test_agente_nao_pode_declarar_aprovacao_humana(self):
        d = DiretorProjeto(self.raiz, dominio="geral")
        etapas_previas = [
            "compreensao", "diagnostico", "pesquisa", "viabilidade",
            "planejamento", "preparacao", "experimento", "producao",
            "revisao_tecnica", "revisao_especializada",
        ]
        for et in etapas_previas:
            d.concluir_etapa(et, evidencias=[f"evidencia-{et}"])
        with self.assertRaises(PermissionError):
            d.concluir_etapa("aprovacao_humana", evidencias=["auto-aprovado"], ator="agente")
        d.registrar_aprovacao_humana("usuario-real", observacao="Conferi e aprovei")
        self.assertEqual(d.dados["estado_qualidade"], "aprovado_pelo_usuario")

    def test_retomada_preserva_estado_e_orcamento_bloqueia_gasto_nao_autorizado(self):
        d = DiretorProjeto(self.raiz, dominio="canal")
        perfil = PerfilHumano(
            objetivo="Canal educativo",
            orcamento_mensal_brl=0.0,
            preferencias_declaradas=["linguagem simples"],
            hipoteses_inferidas=["prefere vídeo curto"],
        )
        perfil.confirmar_hipotese("prefere vídeo curto")
        d.atualizar_perfil(perfil)
        d.concluir_etapa("compreensao", evidencias=["tese-definida"])
        d.registrar_falha("diagnostico", "GPU indisponível", "Usar CPU e gravação própria")

        retomado = DiretorProjeto(self.raiz)
        prox = retomado.proxima_etapa_retomada()
        self.assertEqual(prox["proxima_etapa"], "diagnostico")
        self.assertEqual(prox["status_atual"], "reprovada")
        ver_gasto = retomado.verificar_orcamento(49.90)
        self.assertTrue(ver_gasto["requer_confirmacao_humana"])
        self.assertFalse(ver_gasto["permitido_sem_nova_autorizacao"])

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
