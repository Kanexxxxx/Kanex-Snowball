"""Benchmark real de consumo de contexto: biblioteca inteira vs carregamento seletivo progressivo."""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]
if str(KIT) not in sys.path:
    sys.path.insert(0, str(KIT))

from setup.biblioteca import busca_ordenada  # noqa: E402


def _contar_arquivos(caminhos: list[Path]) -> tuple[int, int]:
    total_bytes = 0
    total_files = 0
    for p in caminhos:
        if p.is_file():
            total_bytes += p.stat().st_size
            total_files += 1
    return total_files, total_bytes


def medir(consulta: str = "quero criar um site com animacao e testar no navegador", limite: int = 4) -> dict:
    # 1. Custo de carregar integralmente skills + agentes + docs + knowledge
    todos = (
        list((KIT / "skills").glob("*/SKILL.md"))
        + list((KIT / "recursos/agentes").glob("*.md"))
        + list((KIT / "docs").glob("*.md"))
        + list((KIT / "knowledge").rglob("*.md"))
    )
    n_total, bytes_total = _contar_arquivos(todos)

    # 2. Custo do carregamento progressivo seletivo (índice leve + top-N recursos)
    indice_path = KIT / "recursos/indice.json"
    t0 = time.perf_counter()
    indice = json.loads(indice_path.read_text(encoding="utf-8"))
    selecionados = busca_ordenada(indice, consulta, limite)
    dt_ms = (time.perf_counter() - t0) * 1000.0

    arquivos_seletivos = [indice_path]
    nomes = []
    for item, _score in selecionados:
        nomes.append(item["nome"])
        fonte = item.get("fonte", "")
        if fonte and not fonte.startswith("http"):
            cand = KIT / fonte
            if cand.is_file():
                arquivos_seletivos.append(cand)
        cam = item.get("caminho", "")
        if cam:
            cand2 = KIT / cam
            if cand2.is_file() and cand2 not in arquivos_seletivos:
                arquivos_seletivos.append(cand2)

    n_sel, bytes_sel = _contar_arquivos(arquivos_seletivos)
    reducao_pct = round((1.0 - (bytes_sel / bytes_total)) * 100.0, 2) if bytes_total else 0.0

    return {
        "consulta": consulta,
        "carregamento_integral": {
            "arquivos": n_total,
            "bytes": bytes_total,
            "tokens_estimados_4chars": bytes_total // 4,
        },
        "carregamento_seletivo": {
            "arquivos": n_sel,
            "bytes": bytes_sel,
            "tokens_estimados_4chars": bytes_sel // 4,
            "latencia_busca_ms": round(dt_ms, 2),
            "recursos_selecionados": nomes,
        },
        "economia_bytes_pct": reducao_pct,
        "nota_metodologica": "Contagem real de bytes em disco; tokens estimados por aproximação (~4 caracteres/token), não faturamento de modelo.",
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("consulta", nargs="?", default="quero criar um site com animacao e testar no navegador")
    p.add_argument("--limite", type=int, default=4)
    a = p.parse_args()
    print(json.dumps(medir(a.consulta, a.limite), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
