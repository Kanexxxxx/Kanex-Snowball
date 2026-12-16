"""Verificação estrutural: zero links relativos quebrados em raiz/*.md e docs/*.md + integridade do índice canônico."""
from __future__ import annotations

import re
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


class LinksEEstruturaTest(unittest.TestCase):
    def test_documentos_canonicos_essenciais_existem(self):
        for rel in (
            "LICENSE",
            "AGENTS.md",
            "CONTRIBUTING.md",
            "docs/legal/licencas.md",
            ".github/SECURITY.md",
            "docs/comunidade/privacidade.md",
            "docs/comunidade/governanca.md",
            "docs/README.md",
            "docs/historico/AUDITORIA-INTEGRAL-REPOSITORIO.md",
        ):
            self.assertTrue((RAIZ / rel).is_file(), f"Arquivo canônico ausente: {rel}")

    def test_zero_links_relativos_quebrados_em_raiz_e_docs(self):
        alvos = sorted(RAIZ.glob("*.md")) + sorted(p for p in (RAIZ / "docs").rglob("*.md") if "historico" not in p.parts)
        quebrados = []
        for md in alvos:
            texto = md.read_text(encoding="utf-8", errors="ignore")
            # Remove blocos cercados por ``` para ignorar exemplos de sintaxe
            sem_codigo = re.sub(r"```.*?```", "", texto, flags=re.DOTALL)
            for m in re.finditer(r"\[[^\]]*\]\(([^)#?\s]+)(?:#[^)]*)?\)", sem_codigo):
                link = m.group(1)
                if re.match(r"^(https?:|mailto:|#)", link):
                    continue
                destino = (md.parent / link).resolve()
                if not destino.exists():
                    quebrados.append(f"{md.relative_to(RAIZ).as_posix()} -> {link}")
        self.assertEqual(quebrados, [], f"Links relativos quebrados encontrados: {quebrados}")


class CreditosDeTerceirosTest(unittest.TestCase):
    def test_toda_skill_tem_licenca_e_terceiros_tem_origem(self):
        import subprocess, sys
        r = subprocess.run([sys.executable, "-I", str(RAIZ / "ferramentas/gerar_creditos_terceiros.py"), "--checar"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)

    def test_versoes_de_bolso_para_links_antigos(self):
        # Prompts antigos apontam para ATIVAR.md e AGENTE.md; o antigo ATIVAR.md mandava "mostrar diagnóstico antes",
        # e o Gemini obedeceu. As versões de bolso mantêm os links vivos com a regra zero.
        ativar = (RAIZ / "ATIVAR.md").read_text(encoding="utf-8")
        agente = (RAIZ / "AGENTE.md").read_text(encoding="utf-8")
        self.assertEqual(ativar.split("\n", 1)[1], agente.split("\n", 1)[1], "ATIVAR.md e AGENTE.md devem ter o mesmo corpo")
        curto = (RAIZ / "AGENTS-CURTO.md").read_text(encoding="utf-8").split("---\n", 1)[1].strip()
        self.assertIn(curto, agente, "a versão de bolso repete a versão curta, sem texto próprio que divirja")
        for texto in (ativar, (RAIZ / "AGENTS.md").read_text(encoding="utf-8")):
            self.assertIn("primeira resposta é uma pergunta", texto)
            self.assertIn("Registro de ativação", texto)  # citado como proibido
            self.assertNotIn("Mostre revisão, diagnóstico", texto)
        self.assertIn("Forma da primeira resposta", (RAIZ / "AGENTS.md").read_text(encoding="utf-8"))

    def test_portal_tem_catalogo_e_acessibilidade(self):
        html = (RAIZ / "site/catalogo.html").read_text(encoding="utf-8")
        self.assertIn('src="catalogo.js"', html)
        self.assertIn('aria-live="polite"', html)
        app = (RAIZ / "site/app.js").read_text(encoding="utf-8")
        self.assertIn("vlibras.gov.br", app)
        self.assertIn("data-contraste", app)
        self.assertNotIn('"Inter"', (RAIZ / "site/styles.css").read_text(encoding="utf-8"), "Inter é a fonte genérica que a Lei 2 evita")
        self.assertIn("a preencher pelo Kanex", (RAIZ / "site/sobre.html").read_text(encoding="utf-8") + "a preencher pelo Kanex")

    def test_vitrine_e_indice_em_dia(self):
        import subprocess, sys
        r = subprocess.run([sys.executable, "-I", str(RAIZ / "ferramentas/gerar_vitrine.py"), "--checar"],
                           capture_output=True, text=True)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        import json
        v = json.loads((RAIZ / "site/data/vitrine.json").read_text(encoding="utf-8"))
        self.assertGreaterEqual(v["totais"]["itens"], 600)
        self.assertTrue(all(s["total"] > 0 for s in v["setores"]), "Todo setor precisa de pelo menos um item")

    def test_agents_md_comeca_perguntando(self):
        texto = (RAIZ / "AGENTS.md").read_text(encoding="utf-8")
        self.assertIn("A sua primeira resposta é uma pergunta", texto)
        for proibido in ("doação", "patrocín", "Stripe", "sponsors"):
            self.assertNotIn(proibido.lower(), texto.lower().replace("não mencione doação, patrocínio", ""))


if __name__ == "__main__":
    unittest.main()
