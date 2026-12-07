import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))
if str(KIT / "ferramentas") not in sys.path:
    sys.path.insert(0, str(KIT / "ferramentas"))
if str(KIT / "setup") not in sys.path:
    sys.path.insert(0, str(KIT / "setup"))

import ambiente  # noqa: E402
import biblioteca  # noqa: E402
import novo_projeto  # noqa: E402
import recursos  # noqa: E402


class AdaptadoresBuscaEHardwareTests(unittest.TestCase):
    def setUp(self):
        td = tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        self.tmp = Path(td.name)

    def test_novo_projeto_materializa_claude_antigravity_codex_gemini(self):
        for ambiente_ia, diretorio in (("claude", ".claude"), ("antigravity", ".agents"), ("codex", ".agents"), ("gemini", ".agents")):
            destino = self.tmp / ambiente_ia
            novo_projeto.criar(destino, pacote="descoberta", tipo="geral", ambiente=ambiente_ia, revisao_ativacao="c"*40)
            ativacao = json.loads((destino / ".agente-local/ativacao.json").read_text(encoding="utf-8"))
            self.assertEqual(ativacao["ambiente"], ambiente_ia)
            self.assertEqual(ativacao["descoberta_no_host"], "pendente")
            self.assertTrue((destino / diretorio / "skills").is_dir())

    def test_busca_hibrida_entende_sinonimos_ptbr(self):
        itens = json.loads((KIT / "recursos/indice.json").read_text(encoding="utf-8"))
        nomes = {item["nome"] for item, _ in biblioteca.busca_ordenada(itens, "narração voz legenda", 10)}
        self.assertIn("Kokoro-82M", nomes)

    def test_recomendacao_hardware_para_perfis_distintos(self):
        fraco = ambiente.recomendar_estrategia({"ram_GiB": 8.0, "vram_total_GiB": None}, orcamento_mensal_brl=0.0)
        self.assertEqual(fraco["perfil"], "orcamento-zero-pc-fraco")

        jogando = ambiente.recomendar_estrategia({"ram_GiB": 32.0, "vram_total_GiB": 12.0}, orcamento_mensal_brl=0.0, meta_gpu_pct=90, uso_simultaneo=True)
        self.assertLessEqual(jogando["meta_gpu_pct"], 60)
        self.assertTrue(any("simultâneo" in m.lower() for m in jogando["medidas"]))


if __name__ == "__main__":
    unittest.main()
