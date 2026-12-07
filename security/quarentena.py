"""Quarentena lógica e máquina de estados de contribuições — Kanex Snowball.

Regras arquiteturais aplicadas por código:
1. Toda contribuição externa inicia em quarentena (Camada C) e nunca é carregada como instrução oficial.
2. Nenhuma pontuação técnica ou aprovação de agente pode incorporar ou aprovar definitivamente.
3. Falha crítica de segurança mantém o item bloqueado independentemente de nota técnica.
4. Decisão definitiva exige identidade exclusiva do fundador (@Kanexxxxx) vinculada ao SHA-256 exato.
5. Qualquer alteração de conteúdo após aprovação invalida automaticamente a aprovação anterior.
6. Contribuições incorporadas podem ser revogadas de maneira rastreável se surgir vulnerabilidade posterior.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

FUNDADOR_OFICIAL = "Kanexxxxx"

ESTADOS_CONTRIBUICAO = (
    "recebida",
    "aguardando_triagem",
    "em_investigacao",
    "em_quarentena",
    "aguardando_evidencias",
    "em_teste",
    "aguardando_correcoes",
    "recomendada_aprovacao",
    "recomendada_rejeicao",
    "aguardando_decisao_fundador",
    "aprovada_fundador",
    "recusada_fundador",
    "incorporada",
    "revogada",
    "obsoleta",
)

DECISOES_FUNDADOR = {
    "aprovar": "aprovada_fundador",
    "aprovar_com_correcoes": "aguardando_correcoes",
    "solicitar_informacoes": "aguardando_evidencias",
    "adiar": "aguardando_decisao_fundador",
    "recusar": "recusada_fundador",
}


def _agora() -> str:
    return datetime.now(timezone.utc).isoformat()


def calcular_sha_conteudo(dados: dict[str, Any]) -> str:
    """Calcula SHA-256 determinístico do conteúdo avaliado (ignorando metadados de trilha)."""
    copia = {k: v for k, v in dados.items() if k not in {"estado_validacao", "camada", "data_revisao", "sha_avaliado"}}
    bruto = json.dumps(copia, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(bruto).hexdigest()


class QuarentenaSnowball:
    """Gerencia ciclo de vida isolado de contribuições comunitárias."""

    def __init__(self, diretorio_quarentena: Path):
        self.dir = Path(diretorio_quarentena).resolve()
        self.dir.mkdir(parents=True, exist_ok=True)

    def _arquivo(self, contrib_id: str) -> Path:
        return self.dir / f"{contrib_id}.quarentena.json"

    def registrar_recebimento(self, contribuicao: dict[str, Any]) -> dict[str, Any]:
        cid = contribuicao["id"]
        sha = calcular_sha_conteudo(contribuicao)
        contribuicao_iso = dict(contribuicao)
        contribuicao_iso["camada"] = "C"
        contribuicao_iso["estado_validacao"] = "em_quarentena"
        contribuicao_iso["sha_avaliado"] = sha
        registro = {
            "id": cid,
            "sha_conteudo": sha,
            "estado": "em_quarentena",
            "camada": "C",
            "carregavel_por_agentes": False,
            "bloqueio_seguranca": False,
            "motivos_bloqueio": [],
            "decisao_fundador": None,
            "historico": [{"data": _agora(), "estado": "em_quarentena", "ator": "sistema", "nota": "Recebida em quarentena (Camada C)."}],
            "contribuicao": contribuicao_iso,
        }
        self._arquivo(cid).write_text(json.dumps(registro, ensure_ascii=False, indent=2), encoding="utf-8")
        return registro

    def carregar(self, contrib_id: str) -> dict[str, Any]:
        arq = self._arquivo(contrib_id)
        if not arq.is_file():
            raise FileNotFoundError(f"Contribuição não encontrada na quarentena: {contrib_id}")
        return json.loads(arq.read_text(encoding="utf-8"))

    def _salvar(self, registro: dict[str, Any]) -> None:
        self._arquivo(registro["id"]).write_text(json.dumps(registro, ensure_ascii=False, indent=2), encoding="utf-8")

    def registrar_avaliacao_agente(
        self,
        contrib_id: str,
        agente: str,
        recomendacao: str,
        falha_critica_seguranca: bool,
        motivos_bloqueio: list[str] | None = None,
        pontuacao_apoio: float | None = None,
    ) -> dict[str, Any]:
        """Agente avaliador/auditor recomenda, mas NUNCA aprova definitivamente nem faz merge."""
        if recomendacao not in {"recomendada_aprovacao", "recomendada_rejeicao", "aguardando_evidencias", "aguardando_correcoes"}:
            raise ValueError(f"Agente não pode definir estado '{recomendacao}'. Somente recomendação é permitida.")
        reg = self.carregar(contrib_id)
        reg["bloqueio_seguranca"] = bool(falha_critica_seguranca)
        reg["motivos_bloqueio"] = list(motivos_bloqueio or [])
        estado_final = "em_quarentena" if falha_critica_seguranca else recomendacao
        reg["estado"] = estado_final
        reg["contribuicao"]["estado_validacao"] = estado_final
        reg["pontuacao_apoio"] = pontuacao_apoio
        reg["historico"].append(
            {
                "data": _agora(),
                "estado": estado_final,
                "ator": f"agente:{agente}",
                "nota": (
                    "Bloqueada por falha crítica de segurança (pontuação não compensa risco)."
                    if falha_critica_seguranca
                    else f"Recomendação registrada: {recomendacao}."
                ),
            }
        )
        self._salvar(reg)
        return reg

    def registrar_decisao_fundador(
        self,
        contrib_id: str,
        ator: str,
        decisao: str,
        sha_autorizado: str,
        justificativa: str = "",
    ) -> dict[str, Any]:
        if ator != FUNDADOR_OFICIAL:
            raise PermissionError(
                f"Acesso negado: somente o fundador oficial ({FUNDADOR_OFICIAL}) pode decidir sobre contribuições. Recebido: {ator}."
            )
        if decisao not in DECISOES_FUNDADOR:
            raise ValueError(f"Decisão inválida: {decisao}")
        reg = self.carregar(contrib_id)
        sha_atual = calcular_sha_conteudo(reg["contribuicao"])
        if sha_autorizado != sha_atual:
            raise ValueError("SHA autorizado diverge do conteúdo atual da contribuição. Reavaliação obrigatória.")
        if decisao == "aprovar" and reg.get("bloqueio_seguranca"):
            raise PermissionError(
                "Bloqueio de segurança ativo: resolva os riscos críticos e reavalie antes de aprovar."
            )
        novo_estado = DECISOES_FUNDADOR[decisao]
        reg["estado"] = novo_estado
        reg["contribuicao"]["estado_validacao"] = novo_estado
        reg["decisao_fundador"] = {
            "ator": ator,
            "decisao": decisao,
            "sha_autorizado": sha_autorizado,
            "data": _agora(),
            "justificativa": justificativa,
        }
        reg["historico"].append(
            {"data": _agora(), "estado": novo_estado, "ator": f"fundador:{ator}", "nota": justificativa or decisao}
        )
        self._salvar(reg)
        return reg

    def atualizar_conteudo(self, contrib_id: str, novo_conteudo: dict[str, Any]) -> dict[str, Any]:
        """Se o conteúdo mudar após aprovação, invalida automaticamente a aprovação anterior."""
        reg = self.carregar(contrib_id)
        novo_sha = calcular_sha_conteudo(novo_conteudo)
        if novo_sha != reg["sha_conteudo"]:
            reg["sha_conteudo"] = novo_sha
            reg["contribuicao"] = dict(novo_conteudo)
            reg["contribuicao"]["camada"] = "C"
            reg["contribuicao"]["sha_avaliado"] = novo_sha
            if reg["estado"] in {"aprovada_fundador", "recomendada_aprovacao"}:
                reg["estado"] = "em_quarentena"
                reg["contribuicao"]["estado_validacao"] = "em_quarentena"
                reg["decisao_fundador"] = None
                reg["historico"].append(
                    {
                        "data": _agora(),
                        "estado": "em_quarentena",
                        "ator": "sistema",
                        "nota": "Conteúdo modificado após revisão/aprovação: aprovação anterior invalidada automaticamente.",
                    }
                )
            self._salvar(reg)
        return reg

    def validar_para_incorporacao(self, contrib_id: str, ator: str) -> dict[str, Any]:
        if ator != FUNDADOR_OFICIAL:
            raise PermissionError(f"Somente {FUNDADOR_OFICIAL} pode autorizar incorporação oficial na biblioteca.")
        reg = self.carregar(contrib_id)
        if reg.get("bloqueio_seguranca"):
            raise PermissionError("Contribuição possui bloqueio crítico de segurança.")
        dec = reg.get("decisao_fundador") or {}
        if reg["estado"] != "aprovada_fundador" or dec.get("decisao") != "aprovar":
            raise PermissionError(
                f"Incorporação negada: estado atual '{reg['estado']}' não corresponde a aprovação definitiva do fundador."
            )
        sha_atual = calcular_sha_conteudo(reg["contribuicao"])
        if dec.get("sha_autorizado") != sha_atual:
            raise PermissionError("Incorporação negada: conteúdo foi alterado depois da aprovação.")
        reg["estado"] = "incorporada"
        reg["camada"] = "D"
        reg["carregavel_por_agentes"] = True
        reg["contribuicao"]["camada"] = "D"
        reg["contribuicao"]["estado_validacao"] = "incorporada"
        reg["contribuicao"]["data_revisao"] = _agora()
        reg["historico"].append({"data": _agora(), "estado": "incorporada", "ator": f"fundador:{ator}", "nota": "Promovida para Camada D."})
        self._salvar(reg)
        return reg

    def revogar(self, contrib_id: str, ator: str, motivo: str) -> dict[str, Any]:
        """Suspende e revoga uma contribuição previamente aprovada caso surja vulnerabilidade posterior."""
        if ator != FUNDADOR_OFICIAL:
            raise PermissionError(f"Somente {FUNDADOR_OFICIAL} pode revogar oficialmente uma contribuição.")
        if not motivo or len(motivo.strip()) < 10:
            raise ValueError("Informe motivo detalhado para o registro de incidente/revogação.")
        reg = self.carregar(contrib_id)
        reg["estado"] = "revogada"
        reg["camada"] = "C"
        reg["carregavel_por_agentes"] = False
        reg["bloqueio_seguranca"] = True
        reg["motivos_bloqueio"].append(f"REVOGADA: {motivo.strip()}")
        reg["contribuicao"]["camada"] = "C"
        reg["contribuicao"]["estado_validacao"] = "revogada"
        reg["historico"].append({"data": _agora(), "estado": "revogada", "ator": f"fundador:{ator}", "nota": motivo.strip()})
        self._salvar(reg)
        return reg
