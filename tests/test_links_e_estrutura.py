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


if __name__ == "__main__":
    unittest.main()
