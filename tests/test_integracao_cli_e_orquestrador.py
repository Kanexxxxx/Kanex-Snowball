"""Testes de INTEGRAÇÃO: CLI unificada (Node/Python), multi-arquivo, rede/falhas, update, revert e orquestrador real."""
from __future__ import annotations

import hashlib
import http.server
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from core import orquestrador
from snowball_cli import motor


def _git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


class IntegracaoCliUnificadaTest(unittest.TestCase):
    def _run_py(self, *args, env=None):
        full_env = {**os.environ, "PYTHONUTF8": "1", **(env or {})}
        return subprocess.run(
            [sys.executable, "-m", "snowball_cli.cli", *args],
            cwd=str(RAIZ),
            env=full_env,
            capture_output=True,
            encoding="utf-8",
        )

    def _run_node(self, *args, env=None):
        full_env = {**os.environ, **(env or {})}
        return subprocess.run(
            [NODE, str(RAIZ / "cli/snowball.mjs"), *args],
            cwd=str(RAIZ),
            env=full_env,
            capture_output=True,
            encoding="utf-8",
        )

    @unittest.skipUnless(NODE, "Node.js ausente")
    def test_interoperabilidade_node_python_multi_arquivo_update_revert(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            kit_copia = base / "kit-copia"
            # Cria cópia mínima controlada do kit com skill multi-arquivo real (rossark-motion-skill = 18 arquivos)
            for rel in ("AGENTE.md", "AGENTS.md", "ATIVAR.md", "LICENSE", "GOVERNANCE.md", ".gitignore", "knowledge/indice.json", "recursos/indice.json", "pacotes/agentes.json", "pacotes/motion.txt"):
                dest = kit_copia / rel
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(RAIZ / rel, dest)
            for sk in ("hyperframes-cli", "hyperframes-registry", "captions-overlay", "seam-craft", "rossark-motion-skill", "algorithmic-art"):
                shutil.copytree(RAIZ / "skills" / sk, kit_copia / "skills" / sk)
            for ag in ("especialista-em-edicao.md", "revisor-de-continuidade.md"):
                dest = kit_copia / "recursos/agentes" / ag
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(RAIZ / "recursos/agentes" / ag, dest)

            proj = base / "Projeto Motion Áudio"
            # 1. Node inicializa pacote completo `motion` em formato codex (.toml)
            r1 = self._run_node("init", "--pasta", str(proj), "--pack", "motion", "--ambiente", "codex", "--fonte-local", str(kit_copia))
            self.assertEqual(r1.returncode, 0, r1.stderr + r1.stdout)
            self.assertTrue((proj / ".agents/skills/rossark-motion-skill/SKILL.md").is_file())
            self.assertGreaterEqual(len(list((proj / ".agents/skills/rossark-motion-skill").rglob("*"))), 15)
            self.assertTrue((proj / ".codex/agents/especialista-em-edicao.toml").is_file())

            # 2. Python instala skill multi-arquivo adicional (`algorithmic-art`) no projeto criado pelo Node
            r2 = self._run_py("install", "skill", "algorithmic-art", "--projeto", str(proj), "--fonte-local", str(kit_copia))
            self.assertEqual(r2.returncode, 0, r2.stderr + r2.stdout)
            self.assertIn("Recibo:", r2.stdout)
            recibo_alg = [l.split("Recibo:")[1].strip() for l in r2.stdout.splitlines() if "Recibo:" in l][0]

            # 3. Node verifica integridade completa (todos os arquivos das duas instalações)
            r3 = self._run_node("verify", str(proj))
            self.assertEqual(r3.returncode, 0, r3.stderr + r3.stdout)
            ver_data = json.loads(r3.stdout)
            self.assertTrue(ver_data["integro"])
            self.assertGreaterEqual(ver_data["total_arquivos_verificados"], 55)

            # 4. Edita 1 arquivo de algorithmic-art -> remove sem --forcar deve preservar (exit 2)
            alvo_edit = proj / ".agents/skills/algorithmic-art/SKILL.md"
            alvo_edit.write_text(alvo_edit.read_text(encoding="utf-8") + "\n<!-- editado -->\n", encoding="utf-8")
            r_rm = self._run_node("remove", "skill", "algorithmic-art", "--projeto", str(proj))
            self.assertEqual(r_rm.returncode, 2)
            self.assertTrue(alvo_edit.is_file())

            # 5. Revert do recibo preserva skill modificada localmente
            r_rev = self._run_py("revert", recibo_alg, "--projeto", str(proj))
            self.assertEqual(r_rev.returncode, 0, r_rev.stderr)
            self.assertIn("Preservado", r_rev.stdout)
            self.assertTrue(alvo_edit.is_file())

            # 6. Altera especialista na origem e roda update --aplicar -> atualiza agente intacto e preserva skill editada!
            ag_src = kit_copia / "recursos/agentes/especialista-em-edicao.md"
            ag_src.write_text(ag_src.read_text(encoding="utf-8") + "\nNota v2 atualizada.\n", encoding="utf-8")
            r_upd = self._run_node("update", "--projeto", str(proj), "--fonte-local", str(kit_copia), "--aplicar")
            self.assertEqual(r_upd.returncode, 0, r_upd.stderr + r_upd.stdout)
            self.assertIn("Nota v2 atualizada", (proj / ".codex/agents/especialista-em-edicao.toml").read_text(encoding="utf-8"))
            self.assertIn("<!-- editado -->", alvo_edit.read_text(encoding="utf-8"))

    def test_falhas_de_rede_blob_adulterado_arvore_truncada_e_cache_offline(self):
        rev = "b" * 40
        files = {
            "recursos/indice.json": b'[{"nome":"sk-net","categoria":"skill instalavel","uso":"teste","fonte":"skills/sk-net/SKILL.md","nivel_maturidade":2}]',
            "skills/sk-net/SKILL.md": b"# SK Net\n",
            "skills/sk-net/LICENSE": b"MIT\n",
            "skills/sk-net/references/guia.md": b"Referencia real\n",
        }
        state = {"truncated": False, "tamper": False, "fail_500": False}

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                if state["fail_500"]:
                    self.send_response(500)
                    self.end_headers()
                    return
                if self.path.endswith(f"/git/trees/{rev}?recursive=1"):
                    tree = [
                        {"path": k, "mode": "100644", "type": "blob", "sha": _git_blob_sha1(v), "size": len(v)}
                        for k, v in files.items()
                    ]
                    body = json.dumps({"truncated": state["truncated"], "tree": tree}).encode("utf-8")
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(body)
                    return
                prefix = f"/{rev}/"
                if self.path.startswith(prefix):
                    rel = self.path[len(prefix):]
                    if rel in files:
                        if state["tamper"] == "same_size" and rel.endswith("SKILL.md"):
                            data = b"# SK BAD\n"
                        elif state["tamper"] == "oversize" and rel.endswith("SKILL.md"):
                            data = b"X" * 50
                        else:
                            data = files[rel]
                        self.send_response(200)
                        self.end_headers()
                        self.wfile.write(data)
                        return
                self.send_response(404)
                self.end_headers()

            def log_message(self, fmt, *args):
                pass

        srv = http.server.HTTPServer(("127.0.0.1", 0), Handler)
        th = threading.Thread(target=srv.serve_forever, daemon=True)
        th.start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        base_url = f"http://127.0.0.1:{srv.server_port}"

        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            # 1. Árvore truncada deve ser recusada
            state["truncated"] = True
            with self.assertRaisesRegex(ValueError, "truncated"):
                s = motor.Source(cache_dir=t / "c1", revision=rev)
                s.repo_api = base_url
                s.raw_base = base_url
                s.load_tree()
            state["truncated"] = False

            # 2a. Blob adulterado de mesmo tamanho deve falhar na verificação SHA-1
            state["tamper"] = "same_size"
            with self.assertRaisesRegex(ValueError, "integridade"):
                s = motor.Source(cache_dir=t / "c2", revision=rev)
                s.repo_api = base_url
                s.raw_base = base_url
                s.read_file("skills/sk-net/SKILL.md")
            # 2b. Resposta acima do tamanho esperado deve falhar no limite de bytes
            state["tamper"] = "oversize"
            with self.assertRaisesRegex(ValueError, "limite"):
                s = motor.Source(cache_dir=t / "c2b", revision=rev)
                s.repo_api = base_url
                s.raw_base = base_url
                s.read_file("skills/sk-net/SKILL.md")
            state["tamper"] = False

            # 3. Falha de rede HTTP 500 falha de forma limpa
            state["fail_500"] = True
            with self.assertRaises(Exception):
                s = motor.Source(cache_dir=t / "c3", revision=rev)
                s.repo_api = base_url
                s.raw_base = base_url
                s.read_file("skills/sk-net/SKILL.md")
            state["fail_500"] = False

            # 4. Download íntegro popula cache verificado e permite execução --offline com rede desligada!
            cache_ok = t / "c-ok"
            s_ok = motor.Source(cache_dir=cache_ok, revision=rev)
            s_ok.repo_api = base_url
            s_ok.raw_base = base_url
            collected = motor.collect_skill_files(s_ok, "sk-net")
            self.assertEqual(set(collected.keys()), {"SKILL.md", "LICENSE", "references/guia.md"})

            state["fail_500"] = True  # Simula rede caída
            s_off = motor.Source(cache_dir=cache_ok, revision=rev, offline=True)
            s_off.repo_api = base_url
            s_off.raw_base = base_url
            collected_off = motor.collect_skill_files(s_off, "sk-net")
            self.assertEqual(collected_off["references/guia.md"], b"Referencia real\n")


class IntegracaoOrquestradorAutonomoTest(unittest.TestCase):
    def test_escolha_da_anfitria_conecta_objetivo_catalogo_e_memoria(self):
        objetivo = "Comparar o custo de produção de legendas para um site"
        plano = orquestrador.planejar(objetivo, pacote_anfitria="automacoes",
                                      justificativa="O site recebe o resultado de uma conferência em lote.")
        self.assertEqual(plano["pacote_selecionado"], "automacoes")
        self.assertEqual(plano["origem_selecao"], "anfitria")
        self.assertIn("fila-com-retomada", plano["skills_pacote"])
        self.assertTrue(any(item["id"] == "gen1-audiovisual-orcamento-zero-qa3"
                            for item in plano["conhecimentos_sugeridos"]))
        with self.assertRaisesRegex(ValueError, "interpretação"):
            orquestrador.planejar(objetivo, pacote_anfitria="automacoes")

    def test_entrega_real_com_injecao_de_erro_recuperacao_e_parada_antes_de_humano(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "Entrega Web Real"
            res = orquestrador.construir_entrega_web_real(
                dest,
                "Criar landing page acessível",
                injetar_falha_recuperavel=True,
                ambiente="antigravity",
            )
            self.assertTrue(res["validacao_independente_aprovada"])
            self.assertEqual(res["estado_orquestracao"], "aguardando_revisao_especializada")
            self.assertEqual(res["estado_diretor"]["revisao-especializada"]["estado"], "aguardando")
            self.assertEqual(res["estado_diretor"]["aprovacao-humana"]["estado"], "aguardando")
            rel = json.loads((dest / "relatorio-validacao-independente.json").read_text(encoding="utf-8"))
            tentativas_js = rel["historico_execucao"][1]["tentativas"]
            if shutil.which("node"):
                self.assertEqual(len(tentativas_js), 2)
                self.assertEqual(tentativas_js[0]["diagnostico"], "erro_sintaxe")
                self.assertTrue(tentativas_js[0]["recuperacao"]["executada"])
                self.assertEqual(tentativas_js[1]["status"], "sucesso")

    def test_falha_irrecuperavel_bloqueia_honestamente_sem_forjar_sucesso(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp) / "Entrega Falha Real"
            tarefas = [
                orquestrador.TarefaExecutavel(
                    id="tarefa-quebrada",
                    descricao="Falha permanente",
                    etapa_diretor="prova",
                    executar=lambda raiz, t: (1, "", "erro fatal simulado"),
                    artefatos_esperados=["nao-existe.txt"],
                    max_tentativas=2,
                )
            ]
            res = orquestrador.executar_pipeline(dest, "Criar site", tarefas)
            self.assertFalse(res["validacao_independente_aprovada"])
            self.assertEqual(res["estado_orquestracao"], "bloqueado")
            self.assertEqual(res["estado_diretor"]["prova"]["estado"], "bloqueado")


if __name__ == "__main__":
    unittest.main()
