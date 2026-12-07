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

import argparse
import hashlib
import json
import re
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.request import Request, urlopen

FUNDADOR_OFICIAL = "Kanexxxxx"
API_GITHUB = "https://api.github.com/repos/Kanexxxxx/Kanex-Snowball"


def consultar_github(caminho):
    pedido = Request(f"{API_GITHUB}/{caminho}", headers={"User-Agent": "Kanex-Snowball/1"})
    with urlopen(pedido, timeout=20) as resposta:
        return json.load(resposta)


def confirmar_decisao(numero, comentario, decisao, sha, revisao, incorporacao=False):
    if (type(numero) is not int or numero < 1 or type(comentario) is not int or comentario < 1
            or not isinstance(revisao, str) or not re.fullmatch(r"[0-9a-f]{40}", revisao)):
        raise PermissionError("Informe PR, comentário do fundador e revisão Git exata.")
    pr = consultar_github(f"pulls/{numero}")
    registro = consultar_github(f"issues/comments/{comentario}")
    if (pr.get("head", {}).get("sha") != revisao
            or pr.get("base", {}).get("ref") != "main"
            or pr.get("base", {}).get("repo", {}).get("full_name", "").casefold() != "kanexxxxx/kanex-snowball"
            or registro.get("issue_url") != f"{API_GITHUB}/issues/{numero}"
            or registro.get("user", {}).get("login", "").casefold() != FUNDADOR_OFICIAL.casefold()
            or registro.get("user", {}).get("type") != "User"
            or registro.get("body", "").strip() != f"snowball {decisao} {revisao} {sha}"):
        raise PermissionError("A decisão autenticada do fundador não corresponde ao conteúdo e à revisão atuais.")
    if incorporacao and (not pr.get("merged")
                         or (pr.get("merged_by") or {}).get("login", "").casefold() != FUNDADOR_OFICIAL.casefold()):
        raise PermissionError("Incorporação oficial depende de merge confirmado por Kanex no GitHub.")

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
        if not isinstance(contrib_id, str) or not re.fullmatch(r"[a-z0-9][a-z0-9-]{0,79}", contrib_id):
            raise ValueError("Identificador de contribuição inválido.")
        arquivo = self.dir / f"{contrib_id}.quarentena.json"
        if arquivo.is_symlink():
            raise ValueError("Registro de quarentena inválido.")
        return arquivo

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
        with self._arquivo(cid).open("x", encoding="utf-8") as destino:
            json.dump(registro, destino, ensure_ascii=False, indent=2)
        return registro

    def carregar(self, contrib_id: str) -> dict[str, Any]:
        arq = self._arquivo(contrib_id)
        if not arq.is_file():
            raise FileNotFoundError(f"Contribuição não encontrada na quarentena: {contrib_id}")
        return json.loads(arq.read_text(encoding="utf-8"))

    def _salvar(self, registro: dict[str, Any]) -> None:
        destino = self._arquivo(registro["id"])
        with tempfile.NamedTemporaryFile(dir=self.dir, delete=False, mode="w", encoding="utf-8") as arquivo:
            temporario = Path(arquivo.name)
            try:
                json.dump(registro, arquivo, ensure_ascii=False, indent=2)
                arquivo.close()
                temporario.replace(destino)
            finally:
                temporario.unlink(missing_ok=True)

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
        if reg["estado"] in {"aprovada_fundador", "incorporada", "revogada", "recusada_fundador"}:
            raise PermissionError("A etapa de recomendação já foi encerrada.")
        if reg.get("bloqueio_seguranca") and not falha_critica_seguranca:
            raise PermissionError("O bloqueio exige uma nova revisão de conteúdo.")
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
        *, pr=None, comentario=None, revisao=None,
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
        if decisao == "aprovar" and reg["estado"] != "recomendada_aprovacao":
            raise PermissionError("A aprovação exige recomendação para a revisão atual.")
        confirmar_decisao(pr, comentario, decisao, sha_atual, revisao)
        novo_estado = DECISOES_FUNDADOR[decisao]
        reg["estado"] = novo_estado
        reg["contribuicao"]["estado_validacao"] = novo_estado
        reg["decisao_fundador"] = {
            "ator": ator,
            "decisao": decisao,
            "sha_autorizado": sha_autorizado,
            "data": _agora(),
            "justificativa": justificativa,
            "pr": pr, "comentario": comentario, "revisao": revisao,
        }
        reg["historico"].append(
            {"data": _agora(), "estado": novo_estado, "ator": f"fundador:{ator}", "nota": justificativa or decisao}
        )
        self._salvar(reg)
        return reg

    def atualizar_conteudo(self, contrib_id: str, novo_conteudo: dict[str, Any]) -> dict[str, Any]:
        """Se o conteúdo mudar após aprovação, invalida automaticamente a aprovação anterior."""
        reg = self.carregar(contrib_id)
        if novo_conteudo.get("id") != contrib_id:
            raise ValueError("A nova revisão precisa preservar o identificador.")
        if reg["estado"] in {"incorporada", "revogada"}:
            raise PermissionError("Registre uma nova contribuição para substituir a versão incorporada ou revogada.")
        novo_sha = calcular_sha_conteudo(novo_conteudo)
        if novo_sha != reg["sha_conteudo"]:
            reg["sha_conteudo"] = novo_sha
            reg["contribuicao"] = dict(novo_conteudo)
            reg["contribuicao"]["camada"] = "C"
            reg["contribuicao"]["sha_avaliado"] = novo_sha
            reg.update(estado="em_quarentena", decisao_fundador=None, bloqueio_seguranca=False,
                       motivos_bloqueio=[], pontuacao_apoio=None)
            reg["contribuicao"]["estado_validacao"] = "em_quarentena"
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
        confirmar_decisao(dec.get("pr"), dec.get("comentario"), "aprovar", sha_atual,
                         dec.get("revisao"), incorporacao=True)
        reg["estado"] = "incorporada"
        reg["camada"] = "D"
        reg["carregavel_por_agentes"] = False
        reg["contribuicao"]["camada"] = "D"
        reg["contribuicao"]["estado_validacao"] = "incorporada"
        reg["contribuicao"]["data_revisao"] = _agora()
        reg["historico"].append({"data": _agora(), "estado": "incorporada", "ator": f"fundador:{ator}", "nota": "Promovida para Camada D."})
        self._salvar(reg)
        return reg

    def revogar(self, contrib_id: str, ator: str, motivo: str, *, comentario=None) -> dict[str, Any]:
        """Suspende e revoga uma contribuição previamente aprovada caso surja vulnerabilidade posterior."""
        if ator != FUNDADOR_OFICIAL:
            raise PermissionError(f"Somente {FUNDADOR_OFICIAL} pode revogar oficialmente uma contribuição.")
        if not motivo or len(motivo.strip()) < 10:
            raise ValueError("Informe motivo detalhado para o registro de incidente/revogação.")
        reg = self.carregar(contrib_id)
        dec = reg.get("decisao_fundador") or {}
        confirmar_decisao(dec.get("pr"), comentario, "revogar", calcular_sha_conteudo(reg["contribuicao"]),
                         dec.get("revisao"))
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


def main():
    cli = argparse.ArgumentParser(description="Registra a revisão comunitária local e confere decisões no GitHub.")
    cli.add_argument("--diretorio", type=Path, default=Path(".agente-local/quarentena"))
    acoes = cli.add_subparsers(dest="acao", required=True)
    receber = acoes.add_parser("receber")
    receber.add_argument("proposta", type=Path)
    for nome in ("situacao", "avaliar", "decidir", "incorporacao", "revogar"):
        acao = acoes.add_parser(nome)
        acao.add_argument("id")
        if nome in {"decidir", "revogar"}:
            acao.add_argument("--comentario", type=int, required=True)
            acao.add_argument("--nota", default="")
        if nome == "decidir":
            acao.add_argument("--decisao", choices=DECISOES_FUNDADOR, required=True)
            acao.add_argument("--pr", type=int, required=True)
            acao.add_argument("--revisao", required=True)
            acao.add_argument("--sha", required=True)
    args = cli.parse_args()
    try:
        pasta = QuarentenaSnowball(args.diretorio)
        if args.acao == "receber":
            registro = pasta.registrar_recebimento(json.loads(args.proposta.read_text(encoding="utf-8-sig")))
        elif args.acao == "decidir":
            registro = pasta.registrar_decisao_fundador(args.id, FUNDADOR_OFICIAL, args.decisao, args.sha,
                                                        args.nota, pr=args.pr, comentario=args.comentario, revisao=args.revisao)
        elif args.acao == "incorporacao":
            registro = pasta.validar_para_incorporacao(args.id, FUNDADOR_OFICIAL)
        elif args.acao == "revogar":
            registro = pasta.revogar(args.id, FUNDADOR_OFICIAL, args.nota, comentario=args.comentario)
        else:
            registro = pasta.carregar(args.id)
            if args.acao == "avaliar":
                from ferramentas.avaliar_contribuicao import avaliar
                parecer = avaliar(registro["contribuicao"])
                # Triagem automática indica pendências. Uma recomendação final vem da revisão humana ou especializada.
                recomendacao = parecer["recomendacao_agentes"]
                if recomendacao == "recomendada_aprovacao":
                    recomendacao = "aguardando_evidencias"
                registro = pasta.registrar_avaliacao_agente(args.id, "triagem-automatica", recomendacao,
                                                            parecer["seguranca"]["falha_critica_ou_alta"],
                                                            parecer["bloqueios"])
        print(json.dumps({chave: registro[chave] for chave in ("id", "estado", "sha_conteudo", "bloqueio_seguranca")},
                         ensure_ascii=True, indent=2))
    except (KeyError, ValueError, OSError, TypeError) as erro:
        cli.error(str(erro))


if __name__ == "__main__":
    main()
