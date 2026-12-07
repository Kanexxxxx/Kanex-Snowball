"""Registra a preparação real do projeto, sem analisar referências nem instalar globalmente."""
import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from ambiente import detectar
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from core.adaptadores import ambiente_do_projeto, recursos_locais


def registrar(raiz, revisao, pacote):
    if not (raiz/".projeto-diretor").is_file() or not re.fullmatch("[0-9a-f]{40}",revisao):
        raise ValueError("A ativação precisa de um projeto Kanex Snowball e uma revisão Git verificada.")
    local=raiz/".agente-local"
    if not local.resolve().is_relative_to(raiz):
        raise ValueError("O registro precisa ficar dentro do projeto.")
    local.mkdir(exist_ok=True)
    recursos = recursos_locais(raiz,ambiente_do_projeto(raiz))
    skills,agentes=recursos["skills"],recursos["agentes"]
    if not skills and not agentes:
        raise ValueError("O pacote inicial precisa trazer ao menos uma skill ou um especialista.")
    registro={"protocolo":1,"revisao":revisao,"pacote_inicial":pacote,
              "verificado_em":datetime.now(timezone.utc).isoformat(),
              "diagnostico":detectar(raiz),**recursos}
    destino=local/"ativacao.json"
    with destino.open("x",encoding="utf-8") as arq:
        json.dump(registro,arq,ensure_ascii=False,indent=2)
    return registro


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("projeto",type=Path)
    p.add_argument("--revisao",required=True)
    p.add_argument("--pacote",required=True)
    a=p.parse_args()
    try:
        registro=registrar(a.projeto.resolve(),a.revisao,a.pacote)
    except (ValueError, OSError) as erro:
        p.error(str(erro))
    print(json.dumps(registro,ensure_ascii=True))


if __name__=="__main__":
    main()
