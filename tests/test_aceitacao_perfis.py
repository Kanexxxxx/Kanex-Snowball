"""Bateria de testes de aceitação para os 12 perfis reais (Prompt Mestre §27 e Auditoria §10)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))
if str(KIT / "ferramentas") not in sys.path:
    sys.path.insert(0, str(KIT / "ferramentas"))

import ambiente  # noqa: E402
import novo_projeto  # noqa: E402
import recursos  # noqa: E402
from core.diretor import DiretorProjeto, PerfilHumano  # noqa: E402

PERFIS_ACEITACAO = [
    ("01_iniciante_pc_fraco_zero", "geral", "descoberta", "indefinido", {"ram_GiB": 8.0, "vram_total_GiB": None}, 0.0, False, "pt-BR", "orcamento-zero-pc-fraco"),
    ("02_canal_dark_gpu_potente", "canal", "canal-dark", "indefinido", {"ram_GiB": 32.0, "vram_total_GiB": 16.0}, 0.0, False, "pt-BR", "producao-local-potente"),
    ("03_animacao_infantil_3d", "canal", "infantil-gratis", "indefinido", {"ram_GiB": 16.0, "vram_total_GiB": 8.0}, 0.0, False, "pt-BR", "orcamento-zero-gpu-intermediaria"),
    ("04_primeiro_site", "geral", "sites", "indefinido", {"ram_GiB": 8.0, "vram_total_GiB": None}, 0.0, False, "pt-BR", "orcamento-zero-pc-fraco"),
    ("05_jogo_independente_web", "jogo", "jogos", "web", {"ram_GiB": 16.0, "vram_total_GiB": 6.0}, 0.0, False, "pt-BR", "orcamento-zero-gpu-intermediaria"),
    ("06_empreendedor_sistema_vendas", "geral", "apis", "indefinido", {"ram_GiB": 16.0, "vram_total_GiB": None}, 100.0, False, "pt-BR", "nuvem-ou-apis-controladas"),
    ("07_conteudo_outro_idioma", "canal", "shorts-faceless", "indefinido", {"ram_GiB": 16.0, "vram_total_GiB": 8.0}, 0.0, False, "es-ES", "orcamento-zero-gpu-intermediaria"),
    ("08_computador_em_nuvem", "geral", "ia-na-nuvem", "indefinido", {"ram_GiB": 32.0, "vram_total_GiB": 24.0}, 150.0, False, "pt-BR", "producao-local-potente"),
    ("09_retomando_projeto_interrompido", "geral", "lotes-e-contexto", "indefinido", {"ram_GiB": 16.0, "vram_total_GiB": None}, 0.0, False, "pt-BR", "orcamento-zero-pc-fraco"),
    ("10_ideia_fora_do_catalogo", "geral", "descoberta", "indefinido", {"ram_GiB": 16.0, "vram_total_GiB": None}, 0.0, False, "pt-BR", "orcamento-zero-pc-fraco"),
    ("11_pc_simultaneo_jogos_trabalho", "canal", "ia-local", "indefinido", {"ram_GiB": 32.0, "vram_total_GiB": 12.0}, 0.0, True, "pt-BR", "producao-local-potente"),
    ("12_ideia_vaga_sem_conhecimento_tecnico", "geral", "projeto-geral", "indefinido", {"ram_GiB": 8.0, "vram_total_GiB": None}, 0.0, False, "pt-BR", "orcamento-zero-pc-fraco"),
]


class AceitacaoDozePerfisTests(unittest.TestCase):
    def test_todos_os_12_perfis_de_aceitacao(self):
        indice_data = json.loads((KIT / "recursos/indice.json").read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as td:
            base = Path(td)
            for nome, tipo, pacote, motor, hw, orcamento, simultaneo, idioma, perfil_esperado in PERFIS_ACEITACAO:
                with self.subTest(perfil=nome):
                    destino = base / nome
                    novo_projeto.criar(destino, pacote=pacote, tipo=tipo, motor=motor, plataformas="todas")
                    self.assertTrue((destino / ".projeto-diretor").is_file())
                    self.assertTrue((destino / "GEMINI.md").is_file())
                    self.assertTrue((destino / "AGENTS.md").is_file())
                    self.assertTrue((destino / "PASSAGEM.md").is_file())

                    estrategia = ambiente.recomendar_estrategia(hw, orcamento_mensal_brl=orcamento, uso_simultaneo=simultaneo)
                    self.assertEqual(estrategia["perfil"], perfil_esperado)
                    if simultaneo:
                        self.assertLessEqual(estrategia["meta_gpu_pct"], 60)

                    diretor = DiretorProjeto(destino, dominio=tipo)
                    diretor.atualizar_perfil(
                        PerfilHumano(
                            objetivo=f"Cenário de aceitação: {nome}",
                            idioma=idioma,
                            orcamento_mensal_brl=orcamento,
                            uso_simultaneo_pc=simultaneo,
                        )
                    )
                    diretor.concluir_etapa("compreensao", evidencias=[f"tese-{nome}"])
                    diretor.concluir_etapa("diagnostico", evidencias=[f"perfil-{estrategia['perfil']}"])
                    # Simula retomada real lendo do disco
                    retomado = DiretorProjeto(destino)
                    self.assertEqual(retomado.proxima_etapa_retomada()["proxima_etapa"], "pesquisa")
                    self.assertEqual(retomado.dados["perfil_humano"]["idioma"], idioma)

                    # Verifica busca relevante para ideias fora do catálogo
                    if nome == "10_ideia_fora_do_catalogo":
                        achados = recursos.ranquear_recursos(indice_data, "pesquisar ferramenta nova alternativa")
                        self.assertTrue(len(achados) >= 1)


if __name__ == "__main__":
    unittest.main()
