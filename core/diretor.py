"""Máquina de estados verificáveis do Diretor Universal — Kanex Snowball.

Diferencia explicitamente o que o código garante (pré-condições, transições,
hashes, registros e bloqueios) daquilo que depende de julgamento da IA ou
aprovação humana explícita.
"""
from __future__ import annotations

import json
import tempfile
from dataclasses import dataclass, field, asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ESTADOS_QUALIDADE = (
    "nao_iniciado",
    "em_desenvolvimento",
    "teste_tecnico",
    "previa",
    "revisao_pendente",
    "reprovado",
    "em_correcao",
    "validado_tecnicamente",
    "revisado_editorialmente",
    "aprovado_pelo_usuario",
)

# Etapas ordenadas com dependências verificadas por código
ETAPAS: tuple[dict[str, Any], ...] = (
    {"id": "compreensao", "nome": "Compreensão da ideia", "depende_de": [], "controle": "misto"},
    {"id": "diagnostico", "nome": "Diagnóstico humano e de hardware", "depende_de": ["compreensao"], "controle": "codigo"},
    {"id": "pesquisa", "nome": "Pesquisa de referências, mercado e ferramentas", "depende_de": ["diagnostico"], "controle": "misto"},
    {"id": "viabilidade", "nome": "Análise de viabilidade, custos e riscos", "depende_de": ["pesquisa"], "controle": "misto"},
    {"id": "planejamento", "nome": "Definição do resultado e planejamento", "depende_de": ["viabilidade"], "controle": "misto"},
    {"id": "preparacao", "nome": "Preparação autorizada do ambiente", "depende_de": ["planejamento"], "controle": "codigo"},
    {"id": "experimento", "nome": "Prova pequena / experimento representativo", "depende_de": ["preparacao"], "controle": "misto"},
    {"id": "producao", "nome": "Produção da entrega", "depende_de": ["experimento"], "controle": "misto"},
    {"id": "revisao_tecnica", "nome": "Camada 1 — Validação técnica verificável", "depende_de": ["producao"], "controle": "codigo"},
    {"id": "revisao_especializada", "nome": "Camada 2 — Revisão especializada independente", "depende_de": ["revisao_tecnica"], "controle": "misto"},
    {"id": "aprovacao_humana", "nome": "Camada 3 — Aprovação humana explícita", "depende_de": ["revisao_especializada"], "controle": "humano"},
    {"id": "entrega", "nome": "Entrega e passagem de continuidade", "depende_de": ["aprovacao_humana"], "controle": "codigo"},
    {"id": "aprendizado", "nome": "Registro de aprendizado reutilizável", "depende_de": ["entrega"], "controle": "misto"},
)

ETAPA_POR_ID = {e["id"]: e for e in ETAPAS}


def _agora() -> str:
    return datetime.now(timezone.utc).isoformat()


def _gravar_atomico(arquivo: Path, dados: dict[str, Any]) -> None:
    arquivo.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=arquivo.parent, delete=False, mode="w", encoding="utf-8") as fp:
        temp = Path(fp.name)
        json.dump(dados, fp, ensure_ascii=False, indent=2)
    try:
        temp.replace(arquivo)
    finally:
        temp.unlink(missing_ok=True)


@dataclass
class PerfilHumano:
    """Separa preferências declaradas pela pessoa de hipóteses inferidas."""

    objetivo: str = ""
    experiencia: str = "iniciante"
    idioma: str = "pt-BR"
    orcamento_mensal_brl: float = 0.0
    tempo_disponivel_horas_semana: float | None = None
    uso_simultaneo_pc: bool = False
    preferencias_declaradas: list[str] = field(default_factory=list)
    rejeicoes_declaradas: list[str] = field(default_factory=list)
    hipoteses_inferidas: list[str] = field(default_factory=list)
    acessibilidade: list[str] = field(default_factory=list)
    tolerancia_risco: str = "baixa"
    autonomia_desejada: str = "confirmar_acoes_criticas"

    def confirmar_hipotese(self, hipotese: str) -> None:
        if hipotese in self.hipoteses_inferidas:
            self.hipoteses_inferidas.remove(hipotese)
        if hipotese not in self.preferencias_declaradas:
            self.preferencias_declaradas.append(hipotese)

    def corrigir_hipotese(self, hipotese: str, substituicao: str | None = None) -> None:
        if hipotese in self.hipoteses_inferidas:
            self.hipoteses_inferidas.remove(hipotese)
        if substituicao and substituicao not in self.preferencias_declaradas:
            self.preferencias_declaradas.append(substituicao)


class DiretorProjeto:
    """Gerencia estado, dependências, retomada e aprovações verificáveis de um projeto."""

    def __init__(self, raiz: Path, dominio: str = "geral", revisao: str = "copia-local"):
        self.raiz = Path(raiz).resolve()
        self.arquivo_estado = self.raiz / ".agente-local" / "estado-projeto.json"
        if self.arquivo_estado.is_file():
            self.dados = json.loads(self.arquivo_estado.read_text(encoding="utf-8"))
        else:
            self.dados = {
                "protocolo_diretor": 2,
                "dominio": dominio,
                "revisao_biblioteca": revisao,
                "criado_em": _agora(),
                "atualizado_em": _agora(),
                "estado_qualidade": "nao_iniciado",
                "perfil_humano": asdict(PerfilHumano()),
                "orcamento": {"teto_brl": 0.0, "gasto_estimado_brl": 0.0, "autorizacao_gasto": False},
                "etapas": {
                    e["id"]: {
                        "status": "pendente",
                        "controle": e["controle"],
                        "evidencias": [],
                        "atualizado_em": None,
                        "notas": "",
                    }
                    for e in ETAPAS
                },
                "aprovacao_humana": {
                    "aprovado": False,
                    "aprovado_por": None,
                    "aprovado_em": None,
                    "observacao": "",
                },
                "decisoes": [],
                "falhas_e_recuperacao": [],
            }

    def salvar(self) -> Path:
        self.dados["atualizado_em"] = _agora()
        _gravar_atomico(self.arquivo_estado, self.dados)
        return self.arquivo_estado

    def atualizar_perfil(self, perfil: PerfilHumano) -> None:
        self.dados["perfil_humano"] = asdict(perfil)
        self.dados["orcamento"]["teto_brl"] = float(perfil.orcamento_mensal_brl)
        self.salvar()

    def registrar_decisao(self, titulo: str, escolha: str, motivo: str, alternativas: list[str] | None = None) -> None:
        self.dados["decisoes"].append(
            {
                "data": _agora(),
                "titulo": titulo,
                "escolha": escolha,
                "motivo": motivo,
                "alternativas": alternativas or [],
            }
        )
        self.salvar()

    def registrar_falha(self, etapa_id: str, erro: str, acao_recuperacao: str) -> None:
        if etapa_id not in ETAPA_POR_ID:
            raise ValueError(f"Etapa desconhecida: {etapa_id}")
        self.dados["etapas"][etapa_id]["status"] = "reprovada"
        self.dados["etapas"][etapa_id]["atualizado_em"] = _agora()
        self.dados["estado_qualidade"] = "em_correcao"
        self.dados["falhas_e_recuperacao"].append(
            {
                "data": _agora(),
                "etapa": etapa_id,
                "erro": erro,
                "acao_recuperacao": acao_recuperacao,
            }
        )
        self.salvar()

    def verificar_precondicoes(self, etapa_id: str) -> list[str]:
        if etapa_id not in ETAPA_POR_ID:
            return [f"Etapa desconhecida: {etapa_id}"]
        faltas = []
        for dep in ETAPA_POR_ID[etapa_id]["depende_de"]:
            if self.dados["etapas"][dep]["status"] != "concluida":
                faltas.append(f"Etapa prévia obrigatória não concluída: {dep}")
        return faltas

    def concluir_etapa(
        self,
        etapa_id: str,
        evidencias: list[str],
        notas: str = "",
        ator: str = "agente",
    ) -> None:
        faltas = self.verificar_precondicoes(etapa_id)
        if faltas:
            raise ValueError("; ".join(faltas))
        if not evidencias:
            raise ValueError(f"A etapa '{etapa_id}' exige pelo menos uma evidência verificável.")
        if etapa_id == "aprovacao_humana":
            if ator != "humano" or not self.dados["aprovacao_humana"].get("aprovado"):
                raise PermissionError(
                    "Aprovação humana não pode ser declarada automaticamente por um agente. "
                    "Use registrar_aprovacao_humana() após confirmação explícita da pessoa."
                )
        self.dados["etapas"][etapa_id] = {
            "status": "concluida",
            "controle": ETAPA_POR_ID[etapa_id]["controle"],
            "evidencias": list(evidencias),
            "atualizado_em": _agora(),
            "notas": notas,
        }
        mapa_qualidade = {
            "producao": "em_desenvolvimento",
            "revisao_tecnica": "validado_tecnicamente",
            "revisao_especializada": "revisado_editorialmente",
            "aprovacao_humana": "aprovado_pelo_usuario",
        }
        if etapa_id in mapa_qualidade:
            self.dados["estado_qualidade"] = mapa_qualidade[etapa_id]
        self.salvar()

    def registrar_aprovacao_humana(self, aprovador: str, observacao: str = "", evidencias: list[str] | None = None) -> None:
        if not aprovador or not aprovador.strip():
            raise ValueError("Identifique quem confirmou a aprovação humana.")
        faltas = self.verificar_precondicoes("aprovacao_humana")
        if faltas:
            raise ValueError("; ".join(faltas))
        self.dados["aprovacao_humana"] = {
            "aprovado": True,
            "aprovado_por": aprovador.strip(),
            "aprovado_em": _agora(),
            "observacao": observacao.strip(),
        }
        self.concluir_etapa(
            "aprovacao_humana",
            evidencias=evidencias or [f"confirmacao-humana:{aprovador.strip()}"],
            notas=observacao,
            ator="humano",
        )

    def verificar_orcamento(self, custo_previsto_brl: float) -> dict[str, Any]:
        teto = float(self.dados["orcamento"].get("teto_brl", 0.0))
        acumulado = float(self.dados["orcamento"].get("gasto_estimado_brl", 0.0))
        novo_total = acumulado + float(custo_previsto_brl)
        autorizado = novo_total <= teto or (custo_previsto_brl == 0.0)
        return {
            "teto_brl": teto,
            "acumulado_brl": acumulado,
            "custo_previsto_brl": float(custo_previsto_brl),
            "novo_total_brl": novo_total,
            "permitido_sem_nova_autorizacao": autorizado,
            "requer_confirmacao_humana": not autorizado,
        }

    def proxima_etapa_retomada(self) -> dict[str, Any]:
        for e in ETAPAS:
            st = self.dados["etapas"][e["id"]]["status"]
            if st != "concluida":
                return {
                    "proxima_etapa": e["id"],
                    "nome": e["nome"],
                    "status_atual": st,
                    "estado_qualidade": self.dados["estado_qualidade"],
                    "concluidas": [x["id"] for x in ETAPAS if self.dados["etapas"][x["id"]]["status"] == "concluida"],
                    "total_etapas": len(ETAPAS),
                }
        return {
            "proxima_etapa": None,
            "nome": "Todas as etapas concluídas",
            "status_atual": "concluida",
            "estado_qualidade": self.dados["estado_qualidade"],
            "concluidas": [x["id"] for x in ETAPAS],
            "total_etapas": len(ETAPAS),
        }
