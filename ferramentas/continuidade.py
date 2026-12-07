"""Reserva tarefas temporariamente e registra a passagem entre agentes num arquivo compartilhado."""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from setup.biblioteca import gravar_json


ESTADOS = ("reservada", "em-execucao", "bloqueada", "implementada", "em-revisao",
           "testada", "aguardando-fundador", "reprovada", "reaberta", "disponivel")


def alterar(registro, args):
    agora = datetime.now(timezone.utc)
    if args.acao == "reservar":
        if registro and datetime.fromisoformat(registro["reserva_ate"]) > agora:
            raise ValueError(f"Tarefa reservada por {registro['agente']} até {registro['reserva_ate']}.")
        if not re.fullmatch("[a-f0-9]{40}", args.base):
            raise ValueError("Informe o SHA completo da revisão base.")
        registro = {
            "id": args.tarefa, "agente": args.agente, "objetivo": args.objetivo, "prioridade": args.prioridade,
            "branch": args.branch, "sha_base": args.base, "workspace": args.workspace, "arquivos": args.arquivo,
            "dependencias": args.dependencia, "estado": "reservada", "evidencias": [], "testes": [],
            "bloqueios": [], "proxima_acao": args.objetivo, "revisao_independente": True,
            "reserva_ate": (agora + timedelta(hours=args.horas)).isoformat(),
            "historico": registro["historico"] if registro else [],
        }
    else:
        if not registro or registro["agente"] != args.agente or datetime.fromisoformat(registro["reserva_ate"]) <= agora:
            raise ValueError("Uma reserva válida do agente é necessária para atualizar a tarefa.")
        registro.update(estado=args.estado, proxima_acao=args.proxima)
        registro["evidencias"].extend(args.evidencia)
        registro["testes"].extend(args.teste)
        registro["bloqueios"].extend(args.bloqueio)
        if args.estado in {"disponivel", "aguardando-fundador", "reprovada"}:
            registro["reserva_ate"] = agora.isoformat()
    registro["atualizado"] = agora.isoformat()
    registro["historico"].append({"agente": args.agente, "estado": registro["estado"], "utc": registro["atualizado"]})
    return registro


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--registro", type=Path, default=Path(".agente-local/continuidade.json"))
    comandos = cli.add_subparsers(dest="acao", required=True)
    comandos.add_parser("listar")
    nova = comandos.add_parser("reservar")
    atual = comandos.add_parser("atualizar")
    for comando in (nova, atual):
        comando.add_argument("tarefa")
        comando.add_argument("--agente", required=True)
    nova.add_argument("--base", required=True)
    nova.add_argument("--branch", required=True)
    nova.add_argument("--objetivo", required=True)
    nova.add_argument("--workspace", required=True)
    nova.add_argument("--prioridade", choices=("critica", "alta", "normal"), default="normal")
    nova.add_argument("--horas", type=int, choices=range(1, 25), default=4)
    nova.add_argument("--arquivo", action="append", default=[])
    nova.add_argument("--dependencia", action="append", default=[])
    atual.add_argument("--estado", choices=ESTADOS, required=True)
    atual.add_argument("--proxima", required=True)
    for campo in ("evidencia", "teste", "bloqueio"):
        atual.add_argument(f"--{campo}", action="append", default=[])
    args = cli.parse_args()
    arquivo = args.registro
    try:
        if args.acao == "listar":
            print(arquivo.read_text(encoding="utf-8") if arquivo.exists() else "{}")
            return
        arquivo.parent.mkdir(parents=True, exist_ok=True)
        trava = arquivo.with_suffix(arquivo.suffix + ".lock")
        trava.touch(exist_ok=False)
        try:
            tarefas = json.loads(arquivo.read_text(encoding="utf-8")) if arquivo.exists() else {}
            tarefas[args.tarefa] = alterar(tarefas.get(args.tarefa), args)
            gravar_json(arquivo, tarefas)
        finally:
            trava.unlink()
    except (ValueError, OSError) as erro:
        cli.error(str(erro))


if __name__ == "__main__":
    main()
