import hashlib
import json
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch
from urllib.parse import unquote

from setup import biblioteca


class InstalacaoHTTPTest(unittest.TestCase):
    def test_baixa_so_o_pacote_e_rejeita_conteudo_alterado(self):
        revisao = "a" * 40
        dados = {
            "AGENTE.md": b"Entrada",
            "pacotes/agentes.json": b'{"descoberta":["diretor"]}',
            "pacotes/descoberta.txt": b"briefing",
            "skills/briefing/SKILL.md": b"Briefing",
            "skills/fora-do-pacote/SKILL.md": b"Outra skill",
            "recursos/agentes/diretor.md": b"Diretor",
        }
        arvore = {"truncated": False, "tree": [
            {"path": nome, "size": len(blob), "type": "blob", "mode": "100644",
             "sha": hashlib.sha1(f"blob {len(blob)}\0".encode("ascii") + blob).hexdigest()}
            for nome, blob in dados.items()
        ]}
        requisicoes = []

        def baixar(req, timeout):
            nome = unquote(req.full_url.split(revisao + "/")[1])
            requisicoes.append(nome)
            return BytesIO(dados[nome])

        with tempfile.TemporaryDirectory() as tmp, patch.object(biblioteca, "api_json", return_value=arvore), \
                patch.object(biblioteca.urllib.request, "urlopen", side_effect=baixar):
            caixa, raiz = biblioteca.materializar_http(tmp, revisao, "descoberta", "geral")
            with caixa:
                self.assertEqual((raiz / "skills/briefing/SKILL.md").read_bytes(), b"Briefing")
                self.assertFalse((raiz / "skills/fora-do-pacote").exists())
            self.assertNotIn("skills/fora-do-pacote/SKILL.md", requisicoes)
            dados["skills/briefing/SKILL.md"] = b"Alterado"
            with self.assertRaisesRegex(ValueError, "integridade"):
                biblioteca.materializar_http(tmp, revisao, "descoberta", "geral")
            self.assertFalse(list(Path(tmp).iterdir()))
