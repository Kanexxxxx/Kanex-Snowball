"""Testes isolados do bootstrap; não acessam a rede."""
import contextlib
import hashlib
import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("snowball", RAIZ / "setup" / "snowball.py")
snowball = importlib.util.module_from_spec(spec)
spec.loader.exec_module(snowball)
REV = "a" * 40
OFICIAL_PS1 = "irm https://github.com/Kanexxxxx/Kanex-Snowball/releases/latest/download/install.ps1 | iex"
UNIVERSAL = 'set x "\\";irm kanexxxxx.github.io/Kanex-Snowball/w.txt|iex;#";curl -fsSL kanexxxxx.github.io/Kanex-Snowball/l.txt|sh'
OFICIAL_SH = "curl -fsSL https://github.com/Kanexxxxx/Kanex-Snowball/releases/latest/download/install.sh | sh"


class BootstrapTest(unittest.TestCase):
    def test_entrada_publica_breve_e_distribuicao_verificavel(self):
        guia = (RAIZ / "docs/comecar/instalacao.md").read_text(encoding="utf-8")
        for plataforma in ("windows", "linux"):
            for arquitetura in ("amd64", "arm64"):
                self.assertIn(f"snowball-{plataforma}-{arquitetura}", guia)
        self.assertIn("Get-FileHash", guia)
        self.assertIn("sha256sum -c", guia)
        for caminho in ("README.md", "docs/comecar/comece-aqui.md", "site/index.html", "site/instalar.html"):
            texto = (RAIZ / caminho).read_text(encoding="utf-8")
            self.assertNotIn("Invoke-WebRequest -UseBasicParsing", texto)
            self.assertNotIn("mktemp ", texto)
            self.assertNotIn("kanexxxxx.github.io/Kanex-Snowball/instalar.ps1", texto, f"Dependência indevida do Pages em {caminho}")
            self.assertNotIn("kanexxxxx.github.io/Kanex-Snowball/instalar.sh", texto, f"Dependência indevida do Pages em {caminho}")
            self.assertNotIn("python -I -c \"import hashlib", texto, f"Comando inline legado ainda presente em {caminho}")
            # Só a Release oficial pode ser canalizada ao shell: o script fica anexado à própria
            # Release (imutável por tag) e confere o SHA-256 do binário antes de instalar.
            for oficial in (UNIVERSAL, OFICIAL_PS1, OFICIAL_SH):
                texto = texto.replace(oficial, "")
            self.assertNotIn("| sh", texto, f"Remote pipe fora da Release oficial em {caminho}")
            self.assertNotIn("| iex", texto, f"Remote pipe fora da Release oficial em {caminho}")
        self.assertTrue((RAIZ / "setup/instalar.ps1").is_file())
        self.assertTrue((RAIZ / "setup/instalar.sh").is_file())
        # Os atalhos do comando universal só repassam para a Release oficial.
        for atalho, oficial in (("site/l.txt", OFICIAL_SH), ("site/w.txt", "releases/latest/download/install.ps1")):
            corpo = (RAIZ / atalho).read_text(encoding="utf-8")
            self.assertIn(oficial, corpo)
            self.assertLess(len(corpo.splitlines()), 12, f"{atalho} deve continuar curto e auditável")
        self.assertIn(UNIVERSAL, (RAIZ / "docs/comecar/comece-aqui.md").read_text(encoding="utf-8"))
        self.assertFalse((RAIZ / "site/instalar.ps1").exists(), "site/instalar.ps1 não deve duplicar setup/instalar.ps1")
        self.assertFalse((RAIZ / "site/instalar.sh").exists(), "site/instalar.sh não deve duplicar setup/instalar.sh")

    def test_simulacao_nao_acessa_rede(self):
        with tempfile.TemporaryDirectory() as pasta, patch.object(snowball.shutil, "which", return_value="git"), patch.object(snowball, "resolver_revisao") as resolver, patch.object(snowball, "baixar_biblioteca") as baixar:
            destino = Path(pasta) / "novo"
            self.assertEqual(snowball.main([str(destino), "--simular"]), 0)
            resolver.assert_not_called()
            baixar.assert_not_called()
            self.assertFalse(destino.exists())

    def test_cancelamento(self):
        with tempfile.TemporaryDirectory() as pasta, patch.object(snowball.shutil, "which", return_value="git"), patch.object(snowball, "resolver_revisao", return_value=REV), patch("builtins.input", return_value="n"), patch.object(snowball, "baixar_biblioteca") as baixar:
            self.assertEqual(snowball.main([str(Path(pasta) / "novo")]), 1)
            baixar.assert_not_called()

    def test_destino_existente_rejeitado(self):
        with tempfile.TemporaryDirectory() as pasta, contextlib.redirect_stderr(io.StringIO()):
            with self.assertRaises(SystemExit):
                snowball.main([pasta, "--simular"])

    def test_console_interativo_protege_destino_e_cancela_ao_interromper(self):
        with tempfile.TemporaryDirectory() as pasta, patch.object(snowball, "resolver_revisao_http") as resolver:
            existente = Path(pasta) / "Produção com espaço"
            existente.mkdir()
            with patch("builtins.input", return_value=str(existente)), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit):
                    snowball.main(["--interativo", "--sem-git"])
            with patch("builtins.input", side_effect=KeyboardInterrupt), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(snowball.main(["--interativo", "--sem-git"]), 1)
            resolver.assert_not_called()
            self.assertEqual(list(existente.iterdir()), [])

    def test_biblioteca_verifica_identidade_antes_de_executar(self):
        dados = b"# Em distribuicao"
        blob = hashlib.sha1(f"blob {len(dados)}\0".encode("ascii") + dados).hexdigest()
        meta = {"type": "file", "size": len(dados), "sha": blob}
        with patch.object(snowball, "consultar_json", return_value=meta) as consultar, \
                patch.object(snowball.urllib.request, "urlopen", return_value=io.BytesIO(dados)) as baixar:
            self.assertEqual(snowball.baixar_biblioteca(REV), dados)
            self.assertTrue(consultar.call_args.args[0].endswith(f"?ref={REV}"))
            self.assertIn(f"/{REV}/", baixar.call_args.args[0])
        with patch.object(snowball, "consultar_json", return_value=meta), \
                patch.object(snowball.urllib.request, "urlopen", return_value=io.BytesIO(dados.upper())):
            with self.assertRaisesRegex(ValueError, "Falha de integridade"):
                snowball.baixar_biblioteca(REV)

    def test_execucao_fixa_revisao_e_exige_registro(self):
        with tempfile.TemporaryDirectory() as pasta, patch.object(snowball.shutil, "which", return_value="git"), patch.object(snowball, "resolver_revisao", return_value=REV), patch.object(snowball, "baixar_biblioteca", return_value=b"# fixture"), patch.object(snowball.subprocess, "run") as run:
            destino = Path(pasta) / "novo"
            self.assertEqual(snowball.main([str(destino), "--sim"]), 1)
            comando = run.call_args.args[0]
            self.assertEqual(comando[1], "-I")
            self.assertEqual(comando[3:6], ["--revisao", REV, "--cache"])
            self.assertEqual(comando[7], "ativar")
            self.assertIn("descoberta", comando)
            self.assertEqual(comando[-1], "geral")
            def executar(*args, **kwargs):
                registro = destino / ".agente-local" / "ativacao.json"
                registro.parent.mkdir(parents=True)
                registro.write_text(json.dumps({"revisao": REV, "pacote_inicial": "descoberta", "skills": ["teste"], "agentes": ["teste"], "diagnostico": {}}), encoding="utf-8")
                return subprocess.CompletedProcess(args[0], 0)
            run.side_effect = executar
            self.assertEqual(snowball.main([str(destino), "--sim"]), 0)


if __name__ == "__main__":
    unittest.main()
