"""Testes isolados do bootstrap; não acessam a rede."""
import contextlib
import importlib.util
import io
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("snowball", Path(__file__).resolve().parents[1] / "setup" / "snowball.py")
snowball = importlib.util.module_from_spec(spec)
spec.loader.exec_module(snowball)
REV = "a" * 40


class BootstrapTest(unittest.TestCase):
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

    def test_execucao_fixa_revisao_e_exige_registro(self):
        with tempfile.TemporaryDirectory() as pasta, patch.object(snowball.shutil, "which", return_value="git"), patch.object(snowball, "resolver_revisao", return_value=REV), patch.object(snowball, "baixar_biblioteca", return_value=b"# fixture"), patch.object(snowball.subprocess, "run") as run:
            destino = Path(pasta) / "novo"
            self.assertEqual(snowball.main([str(destino), "--sim"]), 1)
            comando = run.call_args.args[0]
            self.assertEqual(comando[2:5], ["--revisao", REV, "ativar"])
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
