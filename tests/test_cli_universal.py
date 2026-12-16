"""Testes da CLI universal, avaliador 8D, eficiencia de contexto, portal multi-pagina e SVGs."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")

PAGINAS_ESPERADAS = [
    "index.html",
    "skills.html",
    "agentes.html",
    "modelos.html",
    "pacotes.html",
    "ferramentas.html",
    "conhecimento.html",
    "instalar.html",
    "documentacao.html",
    "seguranca.html",
    "licencas.html",
    "comunidade.html",
    "atualizacoes.html",
    "direcoes.html",
]


class CliUniversalTest(unittest.TestCase):
    @unittest.skipUnless(NODE, "Node.js nao encontrado no ambiente")
    def test_sintaxe_js_cli_e_portal(self):
        for rel in ("cli/snowball.mjs", "site/app.js"):
            r = subprocess.run([NODE, "--check", str(RAIZ / rel)], capture_output=True, encoding="utf-8")
            self.assertEqual(r.returncode, 0, f"Erro de sintaxe em {rel}: {r.stderr}")

    @unittest.skipUnless(NODE, "Node.js nao encontrado no ambiente")
    def test_node_cli_doctor_e_search_sem_ruido(self):
        r_doc = subprocess.run([NODE, str(RAIZ / "cli/snowball.mjs"), "doctor"], capture_output=True, encoding="utf-8")
        self.assertEqual(r_doc.returncode, 0, r_doc.stderr)
        self.assertIn("Node.js", r_doc.stdout)

        r_search = subprocess.run(
            [NODE, str(RAIZ / "cli/snowball.mjs"), "search", "quero animar uma personagem 3d"],
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(r_search.returncode, 0, r_search.stderr)
        self.assertNotIn("ideia-em-uma-frase", r_search.stdout)

    @unittest.skipUnless(NODE, "Node.js nao encontrado no ambiente")
    def test_node_cli_init_espacos_acentos_e_existente(self):
        with tempfile.TemporaryDirectory() as tmp:
            destino = Path(tmp) / "Projeto Áudio & Vídeo"
            r_init = subprocess.run(
                [NODE, str(RAIZ / "cli/snowball.mjs"), "init", "site editorial", "--pasta", str(destino)],
                capture_output=True,
                encoding="utf-8",
            )
            self.assertEqual(r_init.returncode, 0, r_init.stderr + r_init.stdout)
            self.assertTrue(destino.exists())

            # Testa --existente preservando arquivo do usuario
            destino_ex = Path(tmp) / "Pasta Existente"
            destino_ex.mkdir()
            sentinela = destino_ex / "meu_arquivo.txt"
            sentinela.write_text("conteudo original intacto", encoding="utf-8")
            r_ex = subprocess.run(
                [
                    NODE,
                    str(RAIZ / "cli/snowball.mjs"),
                    "init",
                    "melhorar projeto",
                    "--existente",
                    "--pasta",
                    str(destino_ex),
                ],
                capture_output=True,
                encoding="utf-8",
            )
            self.assertEqual(r_ex.returncode, 0, r_ex.stderr + r_ex.stdout)
            self.assertEqual(sentinela.read_text(encoding="utf-8"), "conteudo original intacto")

    def test_python_cli_list_e_info(self):
        r_list = subprocess.run(
            [sys.executable, "-m", "snowball_cli.cli", "list", "packs"],
            cwd=str(RAIZ),
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(r_list.returncode, 0, r_list.stderr)
        self.assertIn("sites", r_list.stdout)

        r_info = subprocess.run(
            [sys.executable, "-m", "snowball_cli.cli", "info", "rossark-motion-skill"],
            cwd=str(RAIZ),
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(r_info.returncode, 0, r_info.stderr)
        self.assertIn("rossark-motion-skill", r_info.stdout)


class QualidadeEContextoTest(unittest.TestCase):
    def test_avaliador_8_dimensoes_e_bloqueadores(self):
        sys.path.insert(0, str(RAIZ))
        from core.avaliacao import avaliar_qualidade

        dims = {
            "qualidade_visual_e_identidade": {"nota": 9.0, "evidencias": ["Aurora Glacial + 3 direcoes"]},
            "experiencia_do_usuario": {"nota": 9.0, "evidencias": ["Testado em desktop e mobile"]},
            "instalacao_e_acessibilidade": {"nota": 9.0, "evidencias": ["CLI universal + chat sem pasta"]},
            "inteligencia_e_autonomia_operacional": {"nota": 9.0, "evidencias": ["Carregamento seletivo -81.4%"]},
            "compatibilidade_multi_ia": {"nota": 9.0, "evidencias": ["Adaptadores + modo portatil"]},
            "validacao_em_projetos_reais": {"nota": 9.0, "evidencias": ["Portal Piloto 1 + Blender 5.2"]},
            "seguranca_e_confiabilidade": {"nota": 9.5, "evidencias": ["Scanner 0 criticos + SHA-256"]},
            "documentacao_e_organizacao": {"nota": 9.0, "evidencias": ["README + guias completos"]},
        }
        ok = avaliar_qualidade(dims, bloqueios_ativos=[], avaliacao_visual_fundador="aprovado")
        self.assertEqual(ok["estado"], "aprovado_pelo_fundador")
        self.assertTrue(ok["aprovavel_tecnicamente"])
        self.assertGreaterEqual(ok["nota_ponderada"], 8.5)

        bloq = avaliar_qualidade(dims, bloqueios_ativos=["dados_falsos"], avaliacao_visual_fundador="aprovado")
        self.assertEqual(bloq["estado"], "bloqueado")
        self.assertFalse(bloq["aprovavel_tecnicamente"])

        sem_fundador = avaliar_qualidade(dims, bloqueios_ativos=[], avaliacao_visual_fundador="pendente")
        self.assertEqual(sem_fundador["estado"], "aguardando_avaliacao_do_fundador")

    def test_medir_contexto_reducao_real(self):
        r = subprocess.run(
            [sys.executable, str(RAIZ / "ferramentas/medir_contexto.py")],
            cwd=str(RAIZ),
            env={**os.environ, "PYTHONIOENCODING": "utf-8"},
            capture_output=True,
            encoding="utf-8",
        )
        self.assertEqual(r.returncode, 0, r.stderr)
        dados = json.loads(r.stdout)
        self.assertGreater(dados["economia_bytes_pct"], 70.0)


class PortalESvgTest(unittest.TestCase):
    def test_todas_paginas_portal_e_links_internos(self):
        site_dir = RAIZ / "site"
        for pag in PAGINAS_ESPERADAS:
            arq = site_dir / pag
            self.assertTrue(arq.exists(), f"Pagina ausente: site/{pag}")
            html = arq.read_text(encoding="utf-8")
            self.assertIn('id="site-header"', html)
            self.assertIn('id="site-footer"', html)
            self.assertIn('src="app.js"', html)
            for href in re.findall(r'href="([^"#?]+\.html)"', html):
                if not href.startswith("http"):
                    self.assertTrue((site_dir / href).exists(), f"Link quebrado {href} em site/{pag}")

        self.assertFalse((site_dir / "apoie.html").exists(), "Doações foram removidas do projeto")
        self.assertFalse((RAIZ / ".github/FUNDING.yml").exists())
        for path in [RAIZ / "README.md", site_dir / "app.js", *site_dir.glob("*.html")]:
            self.assertNotIn("github.com/sponsors/", path.read_text(encoding="utf-8"))
        for j in ("catalogo.json", "skills.json", "agentes.json", "modelos.json", "pacotes.json", "ferramentas.json", "conhecimento.json"):
            dados = json.loads((site_dir / "data" / j).read_text(encoding="utf-8"))
            self.assertIsInstance(dados, dict)

    def test_identidade_visual_real_e_midia_portal(self):
        readme = (RAIZ / "README.md").read_text(encoding="utf-8")
        # README estruturado (requisitos, etapas, limitações, contribuição), mas sem virar manual: o detalhe vai para docs/.
        self.assertLessEqual(len(readme.splitlines()), 220, "README voltou a ficar excessivamente longo")
        for rel in (
            "assets/brand/bola-de-neve.gif",
            "assets/brand/bola-de-neve.jpg",
        ):
            self.assertIn(rel, readme, f"Midia visual ausente no README: {rel}")
            path = RAIZ / rel
            self.assertTrue(path.exists() and path.stat().st_size > 10_000, f"Midia invalida ou ausente: {rel}")
        # A animação do README é renderizada por um script versionado, e a anterior continua guardada.
        for rel in ("assets/brand/bola-de-neve.mp4", "assets/brand/ponte.gif", "modelos/projetos/bola_de_neve.py"):
            self.assertTrue((RAIZ / rel).exists(), f"Arquivo ausente: {rel}")

        # Portal deve ter vídeo real (WebM + MP4 + imagem de espera) da bola de neve e o banner social
        for rel in (
            "site/media/bola-de-neve.mp4",
            "site/media/bola-de-neve.webm",
            "site/media/bola-de-neve.webp",
            "site/media/banner-rastro.jpg",
        ):
            path = RAIZ / rel
            self.assertTrue(path.exists() and path.stat().st_size > 10_000, f"Midia do portal ausente: {rel}")

        # Nenhuma mídia solta: todo arquivo de site/media é usado por alguma página, script ou folha de estilo.
        paginas = "".join(p.read_text(encoding="utf-8") for p in (RAIZ / "site").glob("*.*") if p.suffix in {".html", ".js", ".css"})
        soltas = [m.name for m in (RAIZ / "site/media").iterdir() if m.name not in paginas]
        self.assertEqual(soltas, [], "Mídia sem uso no portal")

        # A abertura do portal usa a mesma animação da bola de neve que abre o README.
        portal = (RAIZ / "site/index.html").read_text(encoding="utf-8")
        for rel in ("media/bola-de-neve.webm", "media/bola-de-neve.mp4", "media/bola-de-neve.webp"):
            self.assertIn(rel, portal, f"Abertura do portal sem {rel}")

        # A Rastro é a marca em uso: três versões, ícone de todas as páginas do portal e logo do README.
        for rel in ("assets/brand/rastro.svg", "assets/brand/rastro-claro.svg", "assets/brand/rastro-transparente.svg", "site/assets/rastro.svg", "ferramentas/gerar_banner_rastro.py"):
            self.assertTrue((RAIZ / rel).exists(), f"Arquivo ausente: {rel}")
        self.assertIn("assets/rastro.svg", (RAIZ / "site/direcoes.html").read_text(encoding="utf-8"))
        for pagina in sorted((RAIZ / "site").glob("*.html")):
            html = pagina.read_text(encoding="utf-8")
            if 'rel="icon"' in html:
                self.assertIn('<link rel="icon" href="assets/rastro.svg"', html, f"Ícone fora da marca em {pagina.name}")
        self.assertIn('url("assets/rastro.svg")', (RAIZ / "site/styles.css").read_text(encoding="utf-8"))
        self.assertIn("assets/brand/rastro", (RAIZ / "README.md").read_text(encoding="utf-8").split("</h1>")[0])

        # SVGs remanescentes em assets/brand/ continuam sendo XML válidos
        for svg in sorted((RAIZ / "assets/brand").glob("*.svg")):
            ET.parse(svg)


class AjudaDosSubcomandosTest(unittest.TestCase):
    """`snowball init --help` deve mostrar a ajuda, nunca criar um projeto."""

    def test_init_help_nao_cria_projeto(self) -> None:
        comandos = [[sys.executable, str(RAIZ / "setup" / "snowball.pyz")]]
        if shutil.which("node"):
            comandos.append(["node", str(RAIZ / "cli" / "snowball.mjs")])
        for base in comandos:
            with tempfile.TemporaryDirectory() as tmp:
                r = subprocess.run(base + ["init", "--help"], cwd=tmp, capture_output=True, text=True, timeout=60)
                self.assertEqual(r.returncode, 0, r.stderr)
                self.assertIn("init", r.stdout)
                self.assertEqual(os.listdir(tmp), [], f"{base[-1]} criou arquivos com --help")


if __name__ == "__main__":
    unittest.main()
