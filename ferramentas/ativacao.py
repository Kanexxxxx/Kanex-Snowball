"""Registra a preparação real do projeto, sem analisar referências nem instalar globalmente."""
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from ambiente import detectar


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("projeto",type=Path)
    p.add_argument("--revisao",required=True)
    p.add_argument("--pacote",required=True)
    a=p.parse_args()
    raiz=a.projeto.resolve()
    if not (raiz/".projeto-diretor").is_file() or not re.fullmatch("[0-9a-f]{40}",a.revisao):
        p.error("A ativação precisa de um projeto do Agente e uma revisão Git verificada.")
    local=raiz/".agente-local"
    if not local.resolve().is_relative_to(raiz):
        p.error("O registro precisa ficar dentro do projeto.")
    local.mkdir(exist_ok=True)
    skills=sorted(p.parent.name for p in (raiz/".claude/skills").glob("*/SKILL.md"))
    agentes=sorted(p.stem for p in (raiz/".claude/agents").glob("*.md"))
    if not skills or not agentes:
        p.error("O pacote inicial precisa trazer skills e agentes. Use canal-dark ou descoberta.")
    registro={"protocolo":1,"revisao":a.revisao,"pacote_inicial":a.pacote,
              "verificado_em":datetime.now(timezone.utc).isoformat(),
              "diagnostico":detectar(),"skills":skills,"agentes":agentes}
    destino=local/"ativacao.json"
    if destino.exists():
        p.error("Esta pasta já tem um registro de ativação. Confira o arquivo existente.")
    with destino.open("x",encoding="utf-8") as arq:
        json.dump(registro,arq,ensure_ascii=False,indent=2)
    print(json.dumps({"ativacao":str(destino),"revisao":a.revisao,"skills":skills,"agentes":agentes,
                      "ferramentas":registro["diagnostico"]["comandos"]},ensure_ascii=True))


if __name__=="__main__":
    main()
