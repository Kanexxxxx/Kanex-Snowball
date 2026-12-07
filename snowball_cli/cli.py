"""Ponto de entrada unificado do comando `snowball` em ambientes Python 3.9+ (uvx / pipx / pip)."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="snowball",
        description="Kanex Snowball — CLI universal (init, doctor, search, install, status, resume, verify, contribute).",
    )
    sub = p.add_subparsers(dest="cmd")

    p_init = sub.add_parser("init", help="Cria projeto multi-IA em pasta nova ou interativa")
    p_init.add_argument("pasta", nargs="?", default="MeuProjeto")
    p_init.add_argument("--pack", default="descoberta")
    p_init.add_argument("--tipo", choices=["geral", "canal", "jogo"], default="geral")

    sub.add_parser("doctor", help="Diagnóstico de hardware, ambiente e ferramentas")

    p_search = sub.add_parser("search", help="Busca inteligente por intenção na biblioteca")
    p_search.add_argument("termo", nargs="+")
    p_search.add_argument("--limite", type=int, default=10)

    p_info = sub.add_parser("info", help="Exibe detalhes de uma skill, agente ou modelo")
    p_info.add_argument("recurso")

    p_list = sub.add_parser("list", help="Lista skills, agents, models ou packs")
    p_list.add_argument("grupo", nargs="?", default="packs", choices=["skills", "agents", "models", "packs"])

    p_inst = sub.add_parser("install", help="Instala skill, agent ou pack em um projeto")
    p_inst.add_argument("tipo", choices=["skill", "agent", "pack"])
    p_inst.add_argument("nome")
    p_inst.add_argument("--projeto", default=".")
    p_inst.add_argument("--simular", action="store_true")

    p_status = sub.add_parser("status", help="Exibe estado do projeto atual")
    p_status.add_argument("pasta", nargs="?", default=".")

    p_resume = sub.add_parser("resume", help="Lê PASSAGEM.md e retoma o projeto")
    p_resume.add_argument("pasta", nargs="?", default=".")

    p_verify = sub.add_parser("verify", help="Verifica integridade do projeto e adaptadores")
    p_verify.add_argument("pasta", nargs="?", default=".")

    sub.add_parser("contribute", help="Orienta contribuição sanitizada sem exigir Git")
    sub.add_parser("help", help="Mostra ajuda completa")

    a = p.parse_args(argv)
    if not a.cmd or a.cmd == "help":
        p.print_help()
        return 0

    if a.cmd == "doctor":
        return subprocess.call([sys.executable, str(KIT / "ferramentas/ambiente.py")])
    if a.cmd == "init":
        return subprocess.call(
            [sys.executable, str(KIT / "ferramentas/novo_projeto.py"), a.pasta, "--tipo", a.tipo, "--pacote", a.pack]
        )
    if a.cmd == "search":
        return subprocess.call(
            [sys.executable, str(KIT / "ferramentas/recursos.py"), "buscar", " ".join(a.termo), "--limite", str(a.limite)]
        )
    if a.cmd == "info":
        indice = json.loads((KIT / "recursos/indice.json").read_text(encoding="utf-8"))
        alvo = a.recurso.casefold()
        for it in indice:
            if it["nome"].casefold() == alvo:
                print(json.dumps(it, ensure_ascii=False, indent=2))
                return 0
        print(f"Recurso não encontrado: {a.recurso}", file=sys.stderr)
        return 1
    if a.cmd == "list":
        indice = json.loads((KIT / "recursos/indice.json").read_text(encoding="utf-8"))
        if a.grupo == "skills":
            print("\n".join(x["nome"] for x in indice if x["categoria"] == "skill instalável"))
        elif a.grupo == "agents":
            print("\n".join(x["nome"] for x in indice if x["categoria"] == "agente por pacote"))
        elif a.grupo == "models":
            m = json.loads((KIT / "models/catalogo.json").read_text(encoding="utf-8")).get("modelos", [])
            print("\n".join(f"{x['id']} | {x['nome']} | {x['tipo_execucao']}" for x in m))
        else:
            print("\n".join(sorted(f.stem for f in (KIT / "pacotes").glob("*.txt"))))
        return 0
    if a.cmd == "install":
        cmd = [sys.executable, str(KIT / "ferramentas/recursos.py"), "instalar", a.projeto, a.nome]
        if a.simular:
            cmd.append("--simular")
        if a.tipo == "skill":
            cmd.extend(["--tipo", "skill"])
        elif a.tipo == "agent":
            cmd.extend(["--tipo", "agente"])
        return subprocess.call(cmd)
    if a.cmd in {"status", "resume"}:
        raiz = Path(a.pasta).resolve()
        if not (raiz / ".projeto-diretor").is_file():
            print("Nenhum projeto Kanex Snowball nesta pasta. Use 'snowball init' ou o modo chat sem pasta.")
            return 0
        ativ = raiz / ".agente-local/ativacao.json"
        if ativ.is_file():
            print(ativ.read_text(encoding="utf-8"))
        if a.cmd == "resume" and (raiz / "PASSAGEM.md").is_file():
            print((raiz / "PASSAGEM.md").read_text(encoding="utf-8"))
        return 0
    if a.cmd == "verify":
        raiz = Path(a.pasta).resolve()
        checks = {
            "marcador_projeto": (raiz / ".projeto-diretor").is_file(),
            "ativacao_json": (raiz / ".agente-local/ativacao.json").is_file(),
            "passagem_md": (raiz / "PASSAGEM.md").is_file(),
            "adaptadores": (raiz / ".agents").is_dir() or (raiz / ".claude").is_dir(),
        }
        print(json.dumps({"projeto": str(raiz), "integro": all(checks.values()), "verificacoes": checks}, ensure_ascii=False, indent=2))
        return 0 if all(checks.values()) else 2
    if a.cmd == "contribute":
        print("Contribuição voluntária: https://github.com/Kanexxxxx/Kanex-Snowball/issues/new?template=conhecimento.yml")
        return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
