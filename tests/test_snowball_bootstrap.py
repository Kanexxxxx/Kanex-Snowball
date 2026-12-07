"""Testes isolados do bootstrap; não acessam a rede."""
import contextlib
import hashlib
import importlib.util
import io
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path
from html import unescape
from unittest.mock import patch

RAIZ = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("snowball", RAIZ / "setup" / "snowball.py")
snowball = importlib.util.module_from_spec(spec)
spec.loader.exec_module(snowball)
REV = "a" * 40


class BootstrapTest(unittest.TestCase):
    def test_comando_publicado_e_unico_e_confere_com_bootstrap(self):
        cmd_win_safe = "$ErrorActionPreference='Stop'; $f=Join-Path $env:TEMP 'snowball-instalar.ps1'; Invoke-WebRequest -UseBasicParsing 'https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/main/setup/instalar.ps1' -OutFile $f; & $f"
        cmd_win_safe_html = cmd_win_safe.replace("&", "&amp;")
        cmd_unix_safe = "f=$(mktemp \"${TMPDIR:-/tmp}/snowball-instalar.XXXXXX.sh\") && curl -fsSL 'https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball/main/setup/instalar.sh' -o \"$f\" && sh \"$f\""
        cmd_unix_safe_html = cmd_unix_safe.replace("&&", "&amp;&amp;")
        # README.md e site/index.html devem usar obrigatoriamente os comandos seguros desacoplados do Pages
        for caminho in ("README.md", "site/index.html"):
            texto = (RAIZ / caminho).read_text(encoding="utf-8")
            esp_win = cmd_win_safe_html if caminho.endswith(".html") else cmd_win_safe
            esp_unix = cmd_unix_safe_html if caminho.endswith(".html") else cmd_unix_safe
            self.assertIn(esp_win, texto, f"Comando Windows seguro ausente em {caminho}")
            self.assertIn(esp_unix, texto, f"Comando macOS/Linux seguro ausente em {caminho}")
            self.assertNotIn("kanexxxxx.github.io/Kanex-Snowball/instalar.", texto, f"Dependencia do Pages ainda presente em {caminho}")
        for caminho in ("README.md", "COMECE-AQUI.md", "site/index.html", "site/instalar.html"):
            texto = (RAIZ / caminho).read_text(encoding="utf-8")
            self.assertNotIn("python -I -c \"import hashlib", texto, f"Comando inline legado ainda presente em {caminho}")
            self.assertNotIn("| sh", texto, f"Remote pipe inseguro presente em {caminho}")
            self.assertNotIn("| iex", texto, f"Remote pipe inseguro presente em {caminho}")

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
