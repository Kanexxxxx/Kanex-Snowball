"""Melhorias vindas de dois testes externos longos: entrevista calibrada, portões, versão curta e busca leiga."""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))

from snowball_cli import motor  # noqa: E402

INTENCOES = json.loads((RAIZ / "recursos" / "intencoes.json").read_text(encoding="utf-8"))

# Buscas reais dos avaliadores que davam zero no portal ou resultados sem próximo passo.
BUSCAS_LEIGAS = {
    "acabou o papel depois que a cliente aprovou": "imprevisto",
    "entregar uma parte antes da festa e o resto depois": "imprevisto",
    "cliente abriu a proposta antiga": "imprevisto",
    "só tenho celular e não posso gastar": "so-celular",
    "renda sem computador": "renda",
    "loja celular login cliente pagamento": "cobrar-online",
    "pagamento pix sandbox": "cobrar-online",
    "quero vender marmita congelada": "comida",
    "preciso de alvará para vender bolo?": "regras",
    "quanto cobrar pela minha aula": "preco",
}


def buscar(q: str) -> str:
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(RAIZ / "snowball_cli" / "cli.py"), "search", q, "--fonte-local", str(RAIZ),
                        "--offline", "--limite", "5"], cwd=RAIZ, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise AssertionError(r.stderr)
    return r.stdout


class MetodoTest(unittest.TestCase):
    def test_agents_tem_entrevista_calibrada_e_portoes(self) -> None:
        texto = (RAIZ / "AGENTS.md").read_text(encoding="utf-8")
        for trecho in ("**Leve**", "**Padrão**", "**Profundo**", "Regra de parada", "Quatro portões",
                       "A conta fecha", "Tente quebrar antes de mostrar", "Regra do setor conferida",
                       "Quem responde pelo sistema", "Etapa 3 com gente de verdade"):
            self.assertIn(trecho, texto)

    def test_guias_citados_existem(self) -> None:
        for arquivo in ("AGENTS.md", "AGENTS-CURTO.md"):
            for alvo in re.findall(r"\]\(([^)#]+\.md)", (RAIZ / arquivo).read_text(encoding="utf-8")):
                self.assertTrue((RAIZ / alvo).is_file(), f"{arquivo} cita {alvo}, que não existe")

    def test_versao_curta_cabe_no_chat(self) -> None:
        corpo = (RAIZ / "AGENTS-CURTO.md").read_text(encoding="utf-8").split("---", 1)[1]
        self.assertLess(len(corpo), 4500, "a versão curta precisa caber numa IA gratuita de celular")
        self.assertIn("primeira resposta é uma pergunta", corpo)
        self.assertIn("Se não conseguiu abrir um link", corpo)


class BuscaLeigaTest(unittest.TestCase):
    def test_cada_intencao_aponta_para_guia_existente(self) -> None:
        for it in INTENCOES["intencoes"]:
            self.assertTrue((RAIZ / it["guia"]).is_file(), it["id"])

    def test_buscas_dos_avaliadores_ganham_ponto_de_partida(self) -> None:
        for q, esperada in BUSCAS_LEIGAS.items():
            ids = [it["id"] for it in motor.intencoes_da_busca(q, INTENCOES)]
            self.assertIn(esperada, ids, q)

    def test_busca_tecnica_nao_ganha_intencao_falsa(self) -> None:
        self.assertEqual(motor.intencoes_da_busca("godot", INTENCOES), [])
        self.assertEqual(motor.intencoes_da_busca("animação 3d blender", INTENCOES), [])

    def test_cli_mostra_guia_e_acerta_os_primeiros(self) -> None:
        saida = buscar("loja celular login cliente pagamento")
        self.assertIn("Ponto de partida: Receber pagamento com segurança", saida)
        primeiros = re.findall(r"^- (\S+)", saida, re.M)[:3]
        self.assertIn("pagamento-em-sandbox", primeiros)
        self.assertIn("login-seguro", primeiros)
        self.assertEqual(re.findall(r"^- (\S+)", buscar("pagamento pix sandbox"), re.M)[0], "pagamento-em-sandbox")


if __name__ == "__main__":
    unittest.main()
