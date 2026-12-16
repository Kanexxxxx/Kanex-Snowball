from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
PAINEL = RAIZ / "ferramentas" / "painel-tokens" / "painel.py"


def linha(**kw) -> str:
    return json.dumps(kw) + "\n"


class PainelTokensTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name) / "projects" / "p"
        base.mkdir(parents=True)
        agora = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
        uso = {"input_tokens": 1000, "output_tokens": 500, "cache_read_input_tokens": 9000,
               "cache_creation_input_tokens": 2000, "cache_creation": {"ephemeral_1h_input_tokens": 0}}
        msg = {"id": "m1", "model": "claude-opus-5-5", "usage": uso,
               "content": [{"type": "tool_use", "name": "mcp__drive__buscar", "input": {}}]}
        msg2 = dict(msg, content=[{"type": "tool_use", "name": "Skill", "input": {"skill": "integracao-aws"}}])
        (base / "s.jsonl").write_text(
            linha(type="user", timestamp=agora, sessionId="s1", message={"content": "segredo-que-nao-pode-vazar"})
            + linha(type="assistant", timestamp=agora, sessionId="s1", cwd="/x/MeuProjeto", message=msg)
            + linha(type="assistant", timestamp=agora, sessionId="s1", cwd="/x/MeuProjeto", message=msg2)
            + "linha quebrada\n", encoding="utf-8")
        self.pasta = base.parent

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_soma_deduplica_e_estima_custo(self) -> None:
        r = subprocess.run([sys.executable, "-I", str(PAINEL), "--pasta", str(self.pasta), "--json"], capture_output=True, text=True, encoding="utf-8", check=True)
        d = json.loads(r.stdout)
        t = d["totais"]
        self.assertEqual(t["respostas"], 1, "a mesma mensagem em duas linhas conta uma vez")
        self.assertEqual((t["entrada"], t["saida"], t["cache_leitura"], t["cache_escrita"]), (1000, 500, 9000, 2000))
        esperado = (1000 * 4 + 2000 * 4 * 1.25 + 9000 * 0.20 + 500 * 20) / 1e6
        self.assertAlmostEqual(t["custo"], esperado, places=6)
        self.assertEqual(d["mcp"][0]["nome"], "drive")
        self.assertEqual(d["skills"][0]["nome"], "integracao-aws")
        self.assertEqual(d["sessoes"][0]["pedidos"], 1)
        self.assertEqual(d["sessoes"][0]["projeto"], "MeuProjeto")

    def test_html_local_sem_texto_da_conversa(self) -> None:
        saida = Path(self.tmp.name) / "painel.html"
        subprocess.run([sys.executable, "-I", str(PAINEL), "--pasta", str(self.pasta), "--saida", str(saida), "--nao-abrir"], capture_output=True, check=True)
        html = saida.read_text(encoding="utf-8")
        self.assertNotIn("/*__DADOS__*/null", html)
        self.assertNotIn("segredo-que-nao-pode-vazar", html)
        self.assertNotIn("<script src=", html, "o painel não carrega nada de fora")
        self.assertNotIn("http://", html.split("<script>")[1])


if __name__ == "__main__":
    unittest.main()
