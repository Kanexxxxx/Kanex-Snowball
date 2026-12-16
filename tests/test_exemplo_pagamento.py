"""O exemplo de código da skill pagamento-em-sandbox roda e cumpre o que promete."""
from __future__ import annotations

import hashlib
import hmac
import os
import re
import sqlite3
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills" / "pagamento-em-sandbox" / "SKILL.md"


class ExemploPagamentoTest(unittest.TestCase):
    def setUp(self) -> None:
        codigo = re.search(r"```python\n(.*?)```", SKILL.read_text(encoding="utf-8"), re.S).group(1)
        self.pasta = tempfile.TemporaryDirectory()
        self.antes = os.getcwd()
        os.chdir(self.pasta.name)
        self.g: dict = {}
        exec(codigo, self.g)  # noqa: S102 - código do próprio repositório, conferido aqui
        self.assinar = lambda corpo: hmac.new(b"segredo", corpo, hashlib.sha256).hexdigest()

    def tearDown(self) -> None:
        self.g["db"].close()
        os.chdir(self.antes)
        self.pasta.cleanup()

    def estado(self, pedido: str) -> str:
        return self.g["db"].execute("SELECT estado FROM pedido WHERE id=?", (pedido,)).fetchone()[0]

    def test_botao_duas_vezes_gera_um_pedido(self) -> None:
        self.assertEqual(self.g["criar_pedido"]("k1", "p1", 2200), "p1")
        self.assertEqual(self.g["criar_pedido"]("k1", "p2", 2200), "p1")
        self.assertEqual(self.g["db"].execute("SELECT COUNT(*) FROM pedido").fetchone()[0], 1)

    def test_aviso_assinado_repetido_e_falso(self) -> None:
        self.g["criar_pedido"]("k1", "p1", 2200)
        self.assertEqual(self.g["receber_aviso"](b"{}", "falsa", b"segredo", "e1", "p1"), 401)
        self.assertEqual(self.estado("p1"), "aguardando")
        for _ in range(2):
            self.assertEqual(self.g["receber_aviso"](b"{}", self.assinar(b"{}"), b"segredo", "e1", "p1"), 200)
        self.assertEqual(self.estado("p1"), "pago")
        self.assertEqual(self.g["db"].execute("SELECT COUNT(*) FROM auditoria").fetchone()[0], 1)

    def test_aviso_depois_do_prazo_nao_vira_pago(self) -> None:
        self.g["criar_pedido"]("k1", "p1", 100, prazo_s=-1)
        self.g["receber_aviso"](b"{}", self.assinar(b"{}"), b"segredo", "e1", "p1")
        self.assertEqual(self.estado("p1"), "expirado")

    def test_estorno_unico_e_valor_zero_recusado(self) -> None:
        self.g["criar_pedido"]("k1", "p1", 100)
        self.g["receber_aviso"](b"{}", self.assinar(b"{}"), b"segredo", "e1", "p1")
        self.assertTrue(self.g["mudar_estado"]("p1", "estornado", "teste"))
        self.assertFalse(self.g["mudar_estado"]("p1", "estornado", "teste"))
        with self.assertRaises(sqlite3.IntegrityError):
            self.g["criar_pedido"]("k2", "p2", 0)
        self.assertEqual(self.g["criar_pedido"]("k3", "p3", 100), "p3", "a transação não pode ficar presa")


if __name__ == "__main__":
    unittest.main()
