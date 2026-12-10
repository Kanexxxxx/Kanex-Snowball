"""A CLI Python continua funcionando quando a API do GitHub responde 403 (limite por IP).

Servidor local imita os três endereços: a API (sempre 403), o Git por HTTP
(info/refs com a main) e o pacote .tar.gz da revisão.
"""
import io
import os
import sys
import tarfile
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from snowball_cli import motor  # noqa: E402

REV = "a" * 40


def pacote(arquivos: dict[str, bytes], extra=None) -> bytes:
    buf = io.BytesIO()
    with tarfile.open(fileobj=buf, mode="w:gz") as tar:
        for nome, dados in arquivos.items():
            info = tarfile.TarInfo(f"Kanex-Snowball-{REV}/{nome}")
            info.size = len(dados)
            tar.addfile(info, io.BytesIO(dados))
        if extra:
            extra(tar)
    return buf.getvalue()


class Servidor:
    def __init__(self, tar_bytes: bytes, travar_primeiro: bool = False):
        tar_ = tar_bytes
        self.pedidos: list[str] = []
        pedidos = self.pedidos
        # travar_primeiro: o primeiro pedido do pacote fica sem resposta (como o codeload às vezes faz).
        self.liberar = threading.Event()
        liberar = self.liberar
        travados: list[int] = []

        class H(BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def do_GET(self):
                pedidos.append(self.path)
                if self.path.startswith("/api/"):
                    self.send_response(403)
                    self.end_headers()
                    self.wfile.write(b'{"message":"API rate limit exceeded"}')
                elif self.path.startswith("/git/info/refs"):
                    corpo = (f"001e# service=git-upload-pack\n0000"
                             f"0050{'b' * 40} refs/heads/main-antiga\n"
                             f"003f{REV} refs/heads/main\n0000").encode()
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(corpo)
                elif self.path == f"/codeload/{REV}":
                    if travar_primeiro and not travados:
                        travados.append(1)
                        liberar.wait(5)
                        return
                    self.send_response(200)
                    self.end_headers()
                    self.wfile.write(tar_)
                else:
                    self.send_response(404)
                    self.end_headers()

        self.httpd = ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def fechar(self):
        self.liberar.set()
        self.httpd.shutdown()
        self.httpd.server_close()


class FallbackLimiteApiTest(unittest.TestCase):
    def preparar(self, tar_bytes: bytes, travar_primeiro: bool = False):
        srv = Servidor(tar_bytes, travar_primeiro)
        self.addCleanup(srv.fechar)
        ambiente = {
            "SNOWBALL_API_BASE": f"{srv.base}/api",
            "SNOWBALL_RAW_BASE": f"{srv.base}/raw",
            "SNOWBALL_GIT_BASE": f"{srv.base}/git",
            "SNOWBALL_CODELOAD_BASE": f"{srv.base}/codeload",
            # Espera curta só no teste de servidor parado; nos demais, o padrão.
            "SNOWBALL_HTTP_IDLE_MS": "600" if travar_primeiro else None,
        }
        antigos = {k: os.environ.get(k) for k in ambiente}
        for k, v in ambiente.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.addCleanup(lambda: [os.environ.pop(k, None) if v is None else os.environ.__setitem__(k, v) for k, v in antigos.items()])
        cache = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(cache, ignore_errors=True))
        return srv, cache

    def test_api_403_usa_git_e_pacote_da_revisao(self):
        srv, cache = self.preparar(pacote({"catalogo.json": b'{"ok": true}', "skills/a/SKILL.md": b"# A\n"}))
        fonte = motor.Source(cache_dir=cache)
        self.assertEqual(fonte.resolve_revision(), REV)  # ignora main-antiga
        self.assertIn("skills/a/SKILL.md", fonte.load_tree())
        self.assertEqual(fonte.read_file("catalogo.json"), b'{"ok": true}')
        # Segunda execução usa a cópia em cache, sem baixar o pacote de novo.
        antes = len([p for p in srv.pedidos if p.startswith("/codeload/")])
        motor.Source(cache_dir=cache).load_tree()
        depois = len([p for p in srv.pedidos if p.startswith("/codeload/")])
        self.assertEqual(antes, depois)

    def test_codeload_parado_tenta_de_novo(self):
        srv, cache = self.preparar(pacote({"catalogo.json": b"{}"}), travar_primeiro=True)
        self.assertIn("catalogo.json", motor.Source(cache_dir=cache).load_tree())
        self.assertEqual(len([p for p in srv.pedidos if p.startswith("/codeload/")]), 2)

    def test_pacote_com_caminho_fora_da_raiz_e_recusado(self):
        def ruim(tar):
            info = tarfile.TarInfo(f"Kanex-Snowball-{REV}/../fora.txt")
            info.size = 1
            tar.addfile(info, io.BytesIO(b"x"))

        _, cache = self.preparar(pacote({"ok.txt": b"ok"}, extra=ruim))
        fonte = motor.Source(cache_dir=cache)
        with self.assertRaises(ValueError):
            fonte.load_tree()
        self.assertFalse((cache / "snapshots" / REV / ".snowball-snapshot-ok").exists())
        self.assertFalse((cache / "fora.txt").exists())


NODE = __import__("shutil").which("node")


@unittest.skipUnless(NODE, "Node não instalado")
class FallbackLimiteApiNodeTest(FallbackLimiteApiTest):
    """A CLI Node (cli/snowball.mjs) segue o mesmo caminho alternativo."""

    def rodar(self, cache: Path, *args: str):
        # Cópia fora do repositório: sem recursos/ ao lado, a CLI usa a fonte remota.
        pasta = Path(tempfile.mkdtemp())
        self.addCleanup(lambda: __import__("shutil").rmtree(pasta, ignore_errors=True))
        (pasta / "cli").mkdir()
        (pasta / "cli" / "snowball.mjs").write_bytes((RAIZ / "cli" / "snowball.mjs").read_bytes())
        return __import__("subprocess").run(
            [NODE, str(pasta / "cli" / "snowball.mjs"), *args],
            env={**os.environ, "SNOWBALL_CACHE": str(cache)},
            capture_output=True, encoding="utf-8", timeout=60,
        )

    def test_api_403_usa_git_e_pacote_da_revisao(self):
        arquivos = {"pacotes/descoberta.txt": b"skill:a\n", "pacotes/sites.txt": b"skill:b\n", "README.md": b"# ok\n"}
        srv, cache = self.preparar(pacote(arquivos))
        r = self.rodar(cache, "list", "packs")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(r.stdout.split(), ["descoberta", "sites"])
        self.assertTrue((cache / "snapshots" / REV / ".snowball-snapshot-ok").exists())
        antes = len([p for p in srv.pedidos if p.startswith("/codeload/")])
        r2 = self.rodar(cache, "list", "packs")
        self.assertEqual(r2.returncode, 0, r2.stderr + r2.stdout)
        self.assertEqual(antes, len([p for p in srv.pedidos if p.startswith("/codeload/")]))

    def test_codeload_parado_tenta_de_novo(self):
        srv, cache = self.preparar(pacote({"pacotes/a.txt": b"skill:a\n"}), travar_primeiro=True)
        r = self.rodar(cache, "list", "packs")
        self.assertEqual(r.returncode, 0, r.stderr + r.stdout)
        self.assertEqual(r.stdout.split(), ["a"])
        self.assertEqual(len([p for p in srv.pedidos if p.startswith("/codeload/")]), 2)

    def test_pacote_com_caminho_fora_da_raiz_e_recusado(self):
        def ruim(tar):
            info = tarfile.TarInfo(f"Kanex-Snowball-{REV}/../fora.txt")
            info.size = 1
            tar.addfile(info, io.BytesIO(b"x"))

        _, cache = self.preparar(pacote({"pacotes/a.txt": b"ok"}, extra=ruim))
        r = self.rodar(cache, "list", "packs")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("fora.txt", r.stderr + r.stdout)
        self.assertFalse((cache / "snapshots" / REV / ".snowball-snapshot-ok").exists())
        self.assertFalse((cache / "fora.txt").exists())
        self.assertFalse((cache / "snapshots" / "fora.txt").exists())


if __name__ == "__main__":
    unittest.main()
