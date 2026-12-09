"""Testes críticos de instalação: System32 sem admin, HTTP 404 sem execução posterior, integridade e POSIX sh."""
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


class InstalacaoCriticaTest(unittest.TestCase):
    def test_instalar_sh_e_posix_puro_sem_bashismos(self):
        sh_text = (RAIZ / "setup/instalar.sh").read_text(encoding="utf-8")
        self.assertTrue(sh_text.startswith("#!/bin/sh\n"), "setup/instalar.sh deve usar #!/bin/sh")
        self.assertNotIn("pipefail", sh_text, "pipefail quebra em POSIX /bin/sh (dash)")
        self.assertNotIn("[[ ", sh_text, "[[ ]] é bashismo incompatível com POSIX /bin/sh")
        import re
        self.assertIsNone(re.search(r"^\s*local\s+", sh_text, re.MULTILINE), "keyword bash 'local' não é garantida em POSIX sh estrito")
        for must in ("git_blob_sha1_file", "sha256_file", "--max-filesize", "trap cleanup EXIT INT TERM", "KANEX-SNOWBALL-MANAGED"):
            self.assertIn(must, sh_text)

    def test_instalar_ps1_e_ascii_puro_para_irm_iex(self):
        # "irm .../install.ps1 | iex": o PowerShell 5.1 decodifica o download como Latin-1 e o 7
        # mantém o BOM como caractere; qualquer byte fora do ASCII quebra o param() ou o texto.
        dados = (RAIZ / "setup/instalar.ps1").read_bytes()
        self.assertFalse(dados.startswith(b"\xef\xbb\xbf"), "setup/instalar.ps1 não pode ter BOM")
        fora = sorted({b for b in dados if b > 127})
        self.assertEqual(fora, [], "setup/instalar.ps1 deve ser ASCII puro (escreva sem acentos)")

    def test_release_anexa_instaladores_de_uma_linha(self):
        wf = (RAIZ / ".github/workflows/release-cli.yml").read_text(encoding="utf-8")
        self.assertIn("cp setup/instalar.ps1 release-files/install.ps1", wf)
        self.assertIn("cp setup/instalar.sh release-files/install.sh", wf)
        self.assertIn("install.ps1 install.sh | sort -k2 > SHA256SUMS.txt", wf)

    @unittest.skipUnless(os.name == "nt" and shutil.which("powershell"), "Requer Windows PowerShell 5.1+")
    def test_fluxo_real_em_system32_aborta_no_404_e_instala_no_200(self):
        rev = "d" * 40
        payload = b"#!/usr/bin/env node\nconsole.log('ok');\n"
        blob_sha = _git_blob_sha1(payload)
        good_sha256 = hashlib.sha256(payload).hexdigest()
        mode = {"tamper": False}

        class Handler(http.server.BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path == "/404.ps1" or self.path.endswith("/releases/latest"):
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
                    data = b"#!/usr/bin/env node\nconsole.log('NO');\n" if mode["tamper"] else payload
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
        sys32 = Path(os.environ.get("SystemRoot", r"C:\Windows")) / "System32"
        cwd_teste = str(sys32) if sys32.is_dir() else str(RAIZ)

        # 1. Simula exatamente o comando do README a partir de C:\WINDOWS\system32 contra um HTTP 404:
        #    NÃO pode tentar executar o arquivo após falha do download!
        with tempfile.TemporaryDirectory() as tmp:
            sentinel = Path(tmp) / "nao-executar.ps1"
            cmd_404 = (
                "$ErrorActionPreference='Stop'; "
                f"$f='{sentinel}'; "
                f"Invoke-WebRequest -UseBasicParsing '{base_url}/404.ps1' -OutFile $f; "
                "Write-Output 'EXECUTOU_INDEVIDAMENTE'"
            )
            r_404 = subprocess.run(
                ["powershell", "-NoProfile", "-Command", cmd_404],
                cwd=cwd_teste, capture_output=True, text=True, timeout=20,
            )
            self.assertNotEqual(r_404.returncode, 0)
            self.assertNotIn("EXECUTOU_INDEVIDAMENTE", r_404.stdout)
            self.assertFalse(sentinel.exists())

            # 2. Execução do setup/instalar.ps1 a partir de C:\WINDOWS\system32 com payload adulterado -> falha limpa
            env = {**os.environ, "SNOWBALL_API_BASE": base_url, "SNOWBALL_RAW_BASE": base_url}
            ps1 = str(RAIZ / "setup/instalar.ps1")
            mode["tamper"] = True
            inst_bad = Path(tmp) / "inst-bad"
            r_bad = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1, "-InstallRoot", str(inst_bad), "-Revisao", rev, "-Sim", "-ModoScript"],
                cwd=cwd_teste, env=env, capture_output=True, text=True, timeout=30,
            )
            self.assertNotEqual(r_bad.returncode, 0)
            self.assertFalse((inst_bad / "bin/snowball.cmd").exists())

            # 3. Execução íntegra a partir de C:\WINDOWS\system32 com -Sha256Esperado -> sucesso fora de System32!
            mode["tamper"] = False
            inst_ok = Path(tmp) / "inst-ok"
            r_ok = subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps1, "-InstallRoot", str(inst_ok), "-Revisao", rev, "-Sha256Esperado", good_sha256, "-Sim", "-ModoScript"],
                cwd=cwd_teste, env=env, capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(r_ok.returncode, 0, r_ok.stderr + r_ok.stdout)
            self.assertIn("KANEX-SNOWBALL-MANAGED", (inst_ok / "bin/snowball.cmd").read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
