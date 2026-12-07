"""Sistema de avaliação de qualidade em 8 dimensões com bloqueios obrigatórios — Kanex Snowball.

Nenhuma pontuação técnica compensa experiência ruim, falha crítica de segurança,
dados falsos ou ausência de avaliação visual pelo fundador.
"""
from __future__ import annotations

from typing import Any

PESOS_DIMENSOES: dict[str, float] = {
    "qualidade_visual_e_identidade": 0.15,
    "experiencia_do_usuario": 0.15,
    "instalacao_e_acessibilidade": 0.15,
    "inteligencia_e_autonomia_operacional": 0.15,
    "compatibilidade_multi_ia": 0.10,
    "validacao_em_projetos_reais": 0.15,
    "seguranca_e_confiabilidade": 0.10,
    "documentacao_e_organizacao": 0.05,
}

BLOQUEIOS_OBRIGATORIOS = (
    "falha_critica_seguranca",
    "incompatibilidade_ocultada",
    "dados_falsos",
    "funcionalidade_simulada",
    "perda_arquivos",
    "violacao_licenca",
    "aprovacao_humana_simulada",
    "qualidade_nao_comprovada",
)


def avaliar_qualidade(
    dimensoes: dict[str, dict[str, Any]],
    bloqueios_ativos: list[str] | None = None,
    avaliacao_visual_fundador: str = "pendente",
) -> dict[str, Any]:
    """Calcula avaliação ponderada exigindo evidência por dimensão e respeitando bloqueios rígidos."""
    bloqueios = [b for b in (bloqueios_ativos or []) if b in BLOQUEIOS_OBRIGATORIOS]
    faltas = []
    ponderada = 0.0
    detalhes = {}

    for chave, peso in PESOS_DIMENSOES.items():
        item = dimensoes.get(chave)
        if not isinstance(item, dict) or "nota" not in item or not item.get("evidencias"):
            faltas.append(f"Dimensão sem nota ou sem evidência verificável: {chave}")
            detalhes[chave] = {"peso": peso, "nota": None, "status": "sem_evidencia"}
            continue
        nota = float(item["nota"])
        if not 0.0 <= nota <= 10.0:
            raise ValueError(f"Nota fora do intervalo 0..10 em {chave}: {nota}")
        ponderada += nota * peso
        detalhes[chave] = {
            "peso": peso,
            "nota": round(nota, 2),
            "evidencias": list(item["evidencias"]),
            "status": "avaliada",
        }

    aprovavel_tecnicamente = (not bloqueios) and (not faltas)
    estado_final = (
        "bloqueado"
        if bloqueios
        else "incompleto"
        if faltas
        else "aprovado_pelo_fundador"
        if avaliacao_visual_fundador == "aprovado"
        else "aguardando_avaliacao_do_fundador"
    )
    return {
        "nota_ponderada": round(ponderada, 2) if not faltas else None,
        "estado": estado_final,
        "aprovavel_tecnicamente": aprovavel_tecnicamente,
        "avaliacao_visual_fundador": avaliacao_visual_fundador,
        "bloqueios_ativos": bloqueios,
        "faltas": faltas,
        "dimensoes": detalhes,
    }
