"""Simula pedidos, pagamento aprovado e reembolso usando SQLite e dados fictícios."""
import argparse
import sqlite3
from contextlib import closing
from pathlib import Path

TRANSICOES = {"pagar": ("pendente", "pago"), "reembolsar": ("pago", "reembolsado")}

def executar(banco, operacao, pedido, evento, centavos):
    with closing(sqlite3.connect(banco)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS pedidos (id TEXT PRIMARY KEY, centavos INTEGER, estado TEXT)")
        db.execute("CREATE TABLE IF NOT EXISTS eventos (id TEXT PRIMARY KEY, pedido TEXT, operacao TEXT)")
        db.execute("BEGIN IMMEDIATE")
        if operacao == "criar":
            db.execute("INSERT INTO pedidos VALUES (?, ?, 'pendente') ON CONFLICT(id) DO NOTHING", (pedido, centavos))
        registro = db.execute("SELECT centavos, estado FROM pedidos WHERE id=?", (pedido,)).fetchone()
        if registro is None:
            raise ValueError("Pedido ausente.")
        if operacao == "criar" and registro[0] != centavos:
            raise ValueError("O ID já existe com outro valor.")
        if operacao in TRANSICOES:
            anterior = db.execute("SELECT pedido, operacao FROM eventos WHERE id=?", (evento,)).fetchone()
            if anterior:
                if anterior != (pedido, operacao):
                    raise ValueError("ID de evento em uso por outra operação.")
                return registro
            esperado, novo = TRANSICOES[operacao]
            if registro[1] != esperado:
                raise ValueError(f"Transição inválida a partir de {registro[1]}.")
            db.execute("UPDATE pedidos SET estado=? WHERE id=?", (novo, pedido))
            db.execute("INSERT INTO eventos VALUES (?, ?, ?)", (evento, pedido, operacao))
            return registro[0], novo
        return registro

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("banco", type=Path)
    p.add_argument("operacao", choices=["criar","consultar",*TRANSICOES])
    p.add_argument("pedido")
    p.add_argument("--evento")
    p.add_argument("--centavos", type=int)
    a = p.parse_args()
    if a.operacao == "criar" and (a.centavos is None or a.centavos <= 0):
        p.error("Informe um valor positivo em centavos.")
    if a.operacao in TRANSICOES and not a.evento:
        p.error("Informe o identificador do evento.")
    try:
        valor, estado = executar(a.banco, a.operacao, a.pedido, a.evento, a.centavos)
        print(f"{a.pedido} | {valor} centavos fictícios | {estado}")
    except (sqlite3.Error, ValueError) as exc:
        p.error(str(exc))
