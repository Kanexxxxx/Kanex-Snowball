"""Sem duplicidades: nomes únicos, famílias coerentes e busca que mostra cada família uma vez só."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
FAMILIAS = json.loads((RAIZ / "recursos/familias.json").read_text(encoding="utf-8"))["familias"]


def nome_do_cabecalho(texto: str) -> str | None:
    m = re.search(r"^name:\s*['\"]?([^'\"\n]+?)['\"]?\s*$", texto.split("---", 2)[1], re.M) if texto.startswith("---") else None
    return m.group(1) if m else None


class DuplicidadesTest(unittest.TestCase):
    def test_nome_do_cabecalho_igual_ao_da_pasta(self):
        diferentes = []
        for p in sorted((RAIZ / "skills").glob("*/SKILL.md")):
            nome = nome_do_cabecalho(p.read_text(encoding="utf-8-sig"))
            if nome and nome != p.parent.name:
                diferentes.append(f"{p.parent.name} -> {nome}")
        self.assertEqual(diferentes, [], "Duas skills com o mesmo nome confundem a IA que as carrega")

    def test_nenhuma_skill_com_texto_identico_a_outra(self):
        vistos: dict[str, str] = {}
        repetidas = []
        for p in sorted((RAIZ / "skills").glob("*/SKILL.md")):
            corpo = p.read_text(encoding="utf-8-sig").split("---", 2)[-1].strip()
            h = hashlib.sha256(corpo.encode("utf-8")).hexdigest()
            if h in vistos:
                repetidas.append(f"{p.parent.name} = {vistos[h]}")
            vistos.setdefault(h, p.parent.name)
        self.assertEqual(repetidas, [])

    def test_familias_apontam_para_skills_que_existem_e_nao_se_repetem(self):
        membros: list[str] = []
        for f in FAMILIAS:
            self.assertTrue(f.get("por_que"), f["id"])
            for nome in [f["recomendada"], *f["alternativas"]]:
                self.assertTrue((RAIZ / "skills" / nome / "SKILL.md").is_file(), nome)
                membros.append(nome)
        repetidos = sorted({m for m in membros if membros.count(m) > 1})
        self.assertEqual(repetidos, [], "Cada skill entra em uma família só")

    def test_pacote_nao_leva_duas_skills_da_mesma_familia(self):
        familia_de = {m: f["id"] for f in FAMILIAS for m in [f["recomendada"], *f["alternativas"]]}
        for pacote in sorted((RAIZ / "pacotes").glob("*.txt")):
            linhas = [l.strip() for l in pacote.read_text(encoding="utf-8-sig").splitlines()]
            ids = [familia_de[l] for l in linhas if l in familia_de]
            self.assertEqual(len(ids), len(set(ids)), pacote.name)

    def test_portal_guarda_as_alternativas_atras_da_recomendada(self):
        skills = {s["nome"]: s for s in json.loads((RAIZ / "site/data/skills.json").read_text(encoding="utf-8"))["skills"]}
        for f in FAMILIAS:
            self.assertEqual(skills[f["recomendada"]].get("outras_versoes"), f["alternativas"])
            for alt in f["alternativas"]:
                self.assertEqual(skills[alt].get("versao_de"), f["recomendada"])


class BuscaPorFamiliaTest(unittest.TestCase):
    def _checar(self, saida: str):
        nomes = re.findall(r"^- (\S+) \[", saida, re.M)
        self.assertIn("test-driven-development", nomes)
        self.assertNotIn("tdd", nomes)
        self.assertNotIn("tdd-workflow", nomes)
        self.assertIn("Outras versões: tdd, tdd-workflow", saida)

    def test_cli_python(self):
        r = subprocess.run([sys.executable, "-X", "utf8", "-m", "snowball_cli.cli", "--fonte-local", str(RAIZ),
                            "search", "tdd", "teste", "--limite", "30"],
                           cwd=RAIZ, capture_output=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        self._checar(r.stdout)

    @unittest.skipUnless(NODE, "Node.js não encontrado")
    def test_cli_node(self):
        r = subprocess.run([NODE, str(RAIZ / "cli/snowball.mjs"), "search", "tdd", "teste", "--limite", "30",
                            "--fonte-local", str(RAIZ)], cwd=RAIZ, capture_output=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0, r.stderr)
        self._checar(r.stdout)


if __name__ == "__main__":
    unittest.main()
