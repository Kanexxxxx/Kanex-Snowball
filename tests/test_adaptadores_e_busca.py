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
        destino = self.tmp / "MeuProjetoMultiIA"
        novo_projeto.criar(destino, pacote="descoberta", tipo="geral", plataformas="todas")
        self.assertTrue((destino / ".claude/skills").is_dir())
        self.assertTrue((destino / ".agents/skills").is_dir())
        self.assertTrue((destino / ".agents/agents").is_dir())
        self.assertTrue((destino / "GEMINI.md").is_file())
        self.assertTrue((destino / "AGENTS.md").is_file())
        self.assertTrue((destino / "CLAUDE.md").is_file())
        self.assertTrue((destino / ".agente-local/estado-projeto.json").is_file())

        rev = "c" * 40
        proc = subprocess.run(
            [sys.executable, str(destino / "ferramentas/ativacao.py"), str(destino), "--revisao", rev, "--pacote", "descoberta"],
            capture_output=True, text=True, encoding="utf-8", check=True,
            env={**os.environ, "PYTHONUTF8": "1"},
        )
        self.assertIn(rev, proc.stdout)
        ativ = json.loads((destino / ".agente-local/ativacao.json").read_text(encoding="utf-8"))
        self.assertEqual(ativ["ecossistema"], "Kanex Snowball")
        self.assertIn("antigravity", ativ["adaptadores"])
        self.assertFalse(ativ["adaptadores"]["antigravity"]["integracao_nativa_verificada"])

    def test_instalar_e_reverter_sincroniza_claude_e_agents(self):
        destino = self.tmp / "ProjetoReversao"
        novo_projeto.criar(destino, pacote="projeto-geral", tipo="geral", plataformas="todas")
        recursos.instalar(destino, "sites")
        self.assertTrue((destino / ".claude/skills/briefing-de-site/SKILL.md").is_file())
        self.assertTrue((destino / ".agents/skills/briefing-de-site/SKILL.md").is_file())
        recibos = list((destino / ".agente-local/instalacoes").glob("*.json"))
        self.assertEqual(len(recibos), 1)
        recursos.reverter(destino, recibos[0].stem, simular=False)
        self.assertFalse((destino / ".claude/skills/briefing-de-site").exists())
        self.assertFalse((destino / ".agents/skills/briefing-de-site").exists())

    def test_busca_hibrida_entende_sinonimos_ptbr(self):
        indice_data = json.loads((KIT / "recursos/indice.json").read_text(encoding="utf-8"))
        dados = {"versao": "d" * 40, "oficial": indice_data, "curadoria": []}
        res_voz = biblioteca.buscar_itens(dados, "quero narracao em portugues e legendas sincronizadas", limite=10)
        nomes_voz = [r[2] for r in res_voz]
        self.assertTrue(any("voz" in n or "narracao" in n or "kokoro" in n.lower() or "sincronia" in n for n in nomes_voz))

        res_pix = recursos.ranquear_recursos(indice_data, "checkout pix sandbox pagamento")
        self.assertTrue(len(res_pix) >= 2)

    def test_recomendacao_hardware_para_perfis_distintos(self):
        fraco = ambiente.recomendar_estrategia({"ram_GiB": 8.0, "vram_total_GiB": None}, orcamento_mensal_brl=0.0)
        self.assertEqual(fraco["perfil"], "orcamento-zero-pc-fraco")

        jogando = ambiente.recomendar_estrategia({"ram_GiB": 32.0, "vram_total_GiB": 12.0}, orcamento_mensal_brl=0.0, meta_gpu_pct=90, uso_simultaneo=True)
        self.assertLessEqual(jogando["meta_gpu_pct"], 60)
        self.assertTrue(any("simultâneo" in m.lower() for m in jogando["medidas"]))


if __name__ == "__main__":
    unittest.main()
