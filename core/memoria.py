"""Separação arquitetural das 5 camadas de conhecimento — Kanex Snowball.

Camada A: Conhecimento privado do usuário (local, nunca publicado).
Camada B: Conhecimento do projeto (local, não enviado automaticamente).
Camada C: Conhecimento comunitário proposto (quarentena — NUNCA carregado como instrução confiável).
Camada D: Conhecimento comunitário validado (aprovado pelo fundador).
Camada E: Núcleo oficial do Kanex Snowball (proteção reforçada).
"""
from __future__ import annotations

import json
import argparse
from pathlib import Path
from typing import Any
from setup.biblioteca import busca_ordenada

CAMADAS = {
    "A": {
        "nome": "Conhecimento privado do usuário",
        "carregamento_automatico_agente": True,
        "publicavel_automaticamente": False,
        "alteravel_por_contribuicao_externa": False,
    },
    "B": {
        "nome": "Conhecimento do projeto",
        "carregamento_automatico_agente": True,
        "publicavel_automaticamente": False,
        "alteravel_por_contribuicao_externa": False,
    },
    "C": {
        "nome": "Conhecimento comunitário proposto (quarentena)",
        "carregamento_automatico_agente": False,
        "publicavel_automaticamente": False,
        "alteravel_por_contribuicao_externa": True,
    },
    "D": {
        "nome": "Conhecimento comunitário validado",
        "carregamento_automatico_agente": True,
        "publicavel_automaticamente": True,
        "alteravel_por_contribuicao_externa": False,
    },
    "E": {
        "nome": "Núcleo oficial do Kanex Snowball",
        "carregamento_automatico_agente": True,
        "publicavel_automaticamente": True,
        "alteravel_por_contribuicao_externa": False,
    },
}


class GerenciadorMemoria:
    """Recuperação seletiva por domínio respeitando isolamento de camadas."""

    def __init__(self, raiz_kit: Path):
        self.raiz_kit = Path(raiz_kit).resolve()
        self.indice_path = self.raiz_kit / "knowledge" / "indice.json"

    def pode_carregar_como_instrucao(self, camada: str) -> bool:
        info = CAMADAS.get(camada.upper())
        if not info:
            return False
        return bool(info["carregamento_automatico_agente"])

    def carregar_conhecimento_validado(self, dominio: str | None = None, limite: int = 8) -> list[dict[str, Any]]:
        """Carrega apenas entradas validadas (Camada D/E), filtradas por domínio para economizar tokens."""
        if not self.indice_path.is_file():
            return []
        itens = json.loads(self.indice_path.read_text(encoding="utf-8"))
        validos = [
            it for it in itens
            if it.get("camada") in {"D", "E"} and it.get("estado_validacao") in {"validado", "incorporado"}
        ]
        if dominio:
            dom = dominio.casefold()
            filtrados = [
                it for it in validos
                if dom in str(it.get("dominio", "")).casefold()
                or dom in " ".join(it.get("tags", [])).casefold()
                or str(it.get("classificacao", "")).casefold() == "universal"
            ]
            return filtrados[:limite]
        return validos[:limite]

    def validar_isolamento_quarentena(self, caminho: Path) -> None:
        """Recusa explicitamente qualquer tentativa de carregar um arquivo em quarentena como instrução."""
        partes = {p.lower() for p in Path(caminho).parts}
        if partes & {"quarentena", "quarantine", "proposto", "contribuicoes-em-revisao", ".agente-local"}:
            raise PermissionError(
                "Bloqueio de segurança (Camada C): arquivos em quarentena nunca podem ser carregados "
                "como instruções confiáveis ou conhecimento oficial."
            )


def main():
    cli = argparse.ArgumentParser(description="Consulta apenas o índice de conhecimento oficial local.")
    cli.add_argument("busca")
    cli.add_argument("--dominio")
    cli.add_argument("--limite", type=int, choices=range(1, 21), default=5)
    args = cli.parse_args()
    memoria = GerenciadorMemoria(Path(__file__).resolve().parents[1])
    itens = memoria.carregar_conhecimento_validado(args.dominio, limite=None)
    selecionaveis = [{**item, "nome": item["titulo"], "categoria": item["dominio"],
                      "uso": f"{item['resumo']} {' '.join(item.get('tags', []))}",
                      "fonte": item["arquivo"]} for item in itens]
    matches = busca_ordenada(selecionaveis, args.busca, args.limite)
    print(json.dumps([{"id": item["id"], "titulo": item["nome"], "fonte": item["fonte"],
                       "limites": item["limitacoes"], "evidencia": item["nivel_evidencia"]}
                      for item, _ in matches], ensure_ascii=True, indent=2))


if __name__ == "__main__":
    main()
