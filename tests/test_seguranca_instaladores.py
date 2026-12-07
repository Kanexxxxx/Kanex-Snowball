"""Testes de SEGURANÇA dos instaladores (instalar.ps1 / instalar.sh): hashes, tamanho, sobrescrita e links."""
from __future__ import annotations

import hashlib
import http.server
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def _git_blob_sha1(data: bytes) -> str:
    return hashlib.sha1(f"blob {len(data)}\0".encode("ascii") + data).hexdigest()


class SegurancaInstaladoresTest(unittest.TestCase):
    def test_instalar_sh_contem_controles_obrigatorios_de_seguranca(self):
        sh_text = (RAIZ / "setup/instalar.sh").read_text(encoding="utf-8")
        for must in (
            "check_node_version",
            "check_python_version",
            "git_blob_sha1_file",
            "sha256_file",
            "--max-filesize",
            "check_no_symlink",
            "trap cleanup EXIT INT TERM",
            "KANEX-SNOWBALL-MANAGED",
            "SHA256SUMS.txt",
        ):
            self.assertIn(must, sh_text, f"Proteção ausente em setup/instalar.sh: {must}")

    @unittest.skipUnless(os.name == "nt" and shutil.which("powershell"), "Teste executável do instalar.ps1 requer PowerShell no Windows")
    def test_instalar_ps1_valida_hash_rejeita_adulteracao_e_protege_sobrescrita(self):
        rev = "c" * 40
        payload = b"#!/usr/bin/env node\nconsole.log('snowball ok');\n"
        blob_sha = _git_blob_sha1(payload)
        good_sha256 = hashlib.sha256(payload).hexdigest()
        mode = {"tamper": False}

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path.endswith("/releases/latest"):
                    self.send_response(404)
                    self.end_headers()
                    return
                if self.path.endswith("/git/ref/heads/main"):
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps({"object": {"sha": rev}}).encode("utf-8"))
                    return
                if "/contents/" in self.path:
                    self.send_response(200)
                    self.send_header("Content-Type", "application/json")
                    self.end_headers()
                    self.wfile.write(json.dumps({"type": "file", "sha": blob_sha, "size": len(payload)}).encode("utf-8"))
                    return
                if self.path.startswith(f"/{rev}/"):
                    body = b"#!/usr/bin/env node\nconsole.log('HACKED!!!');\n" if mode["tamper"] else payload
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(body)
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
        env = {**os.environ, "SNOWBALL_API_BASE": base_url, "SNOWBALL_RAW_BASE": base_url}
        ps1 = str(RAIZ / "setup/instalar.ps1")

        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)

            # 1. Payload adulterado deve falhar e NÃO gravar snowball.cmd
            mode["tamper"] = True
            inst_bad = base / "inst-bad"
            r_bad = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1, "-InstallRoot", str(inst_bad), "-Revisao", rev, "-Sim", "-ModoScript"],
                env=env, capture_output=True, text=True, timeout=30,
            )
            self.assertNotEqual(r_bad.returncode, 0, "Instalador aceitou payload adulterado!")
            self.assertFalse((inst_bad / "bin/snowball.cmd").exists())

            # 2. Payload íntegro com -Sha256Esperado errado deve falhar
            mode["tamper"] = False
            inst_sha = base / "inst-sha"
            r_sha = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1, "-InstallRoot", str(inst_sha), "-Revisao", rev, "-Sha256Esperado", "0" * 64, "-Sim", "-ModoScript"],
                env=env, capture_output=True, text=True, timeout=30,
            )
            self.assertNotEqual(r_sha.returncode, 0)

            # 3. Payload íntegro com -Sha256Esperado exato passa e grava marcador KANEX-SNOWBALL-MANAGED
            inst_ok = base / "inst-ok"
            r_ok = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1, "-InstallRoot", str(inst_ok), "-Revisao", rev, "-Sha256Esperado", good_sha256, "-Sim", "-ModoScript"],
                env=env, capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(r_ok.returncode, 0, r_ok.stderr + r_ok.stdout)
            wrap = inst_ok / "bin/snowball.cmd"
            self.assertTrue(wrap.is_file())
            self.assertIn("KANEX-SNOWBALL-MANAGED", wrap.read_text(encoding="utf-8"))

            # 4. Arquivo snowball.cmd pré-existente de terceiros NÃO deve ser sobrescrito sem -Forcar
            inst_protect = base / "inst-protect"
            (inst_protect / "bin").mkdir(parents=True)
            (inst_protect / "bin/snowball.cmd").write_text("@echo off\necho outro programa\n", encoding="utf-8")
            r_prot = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1, "-InstallRoot", str(inst_protect), "-Revisao", rev, "-Sim", "-ModoScript"],
                env=env, capture_output=True, text=True, timeout=30,
            )
            self.assertNotEqual(r_prot.returncode, 0)
            self.assertIn("outro programa", (inst_protect / "bin/snowball.cmd").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
