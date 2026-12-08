"""Inventário local do criador, sem rede ou identificadores pessoais."""
from __future__ import annotations
from typing import Any
import argparse
import json
import math
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


def consulta(args):
    if not shutil.which(args[0]):
        return ""
    try:
        p = subprocess.run(args, capture_output=True, text=True, errors="replace", timeout=12)
        return p.stdout.strip() if p.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def detectar(pasta="."):
    sistema = platform.system()
    gpu = consulta(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"])
    detalhes_gpu = consulta(["nvidia-smi","--query-gpu=name,driver_version,memory.total,memory.free,utilization.gpu",
                             "--format=csv,noheader,nounits"])
    amostras = []
    for linha in detalhes_gpu.splitlines():
        partes = [x.strip() for x in linha.split(",")]
        if len(partes) == 5:
            nome,driver,total,livre,carga = partes
            amostras.append({"nome":nome,"driver":driver,"vram_mib":int(total) if total.isdigit() else None,
                             "vram_livre_mib":int(livre) if livre.isdigit() else None,
                             "carga_pct":int(carga) if carga.isdigit() else None})
    ram = None
    disponivel = None
    cpu = platform.processor() or platform.machine()
    if sistema == "Windows":
        dados = consulta(["powershell", "-NoProfile", "-Command", "[Console]::Write((Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory)"])
        ram = int(dados) if dados.isdigit() else None
        livre = consulta(["powershell","-NoProfile","-Command","[Console]::Write((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory)"])
        disponivel = int(livre)*1024 if livre.isdigit() else None
        cpu = consulta(["powershell","-NoProfile","-Command","(Get-CimInstance Win32_Processor | Select-Object -First 1).Name"]) or cpu
        gpu = gpu or consulta(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_VideoController).Name"])
    elif sistema == "Darwin":
        dados = consulta(["sysctl", "-n", "hw.memsize"])
        ram = int(dados) if dados.isdigit() else None
        gpu = gpu or consulta(["system_profiler", "SPDisplaysDataType", "-json"])
        if gpu.startswith("{"):
            gpu = ", ".join(x.get("sppci_model", "") for x in json.loads(gpu).get("SPDisplaysDataType", []))
    elif sistema == "Linux":
        ram = os.sysconf("SC_PHYS_PAGES") * os.sysconf("SC_PAGE_SIZE")
        meminfo = Path("/proc/meminfo")
        if meminfo.is_file():
            saida = next((l.split()[1] for l in meminfo.read_text(encoding="ascii").splitlines()
                          if l.startswith("MemAvailable:")), "")
            disponivel = int(saida)*1024 if saida.isdigit() else None
        gpu = gpu or "\n".join(line for line in consulta(["lspci"]).splitlines() if any(tag in line for tag in ("VGA", "3D controller", "Display controller")))
    blender = shutil.which("blender")
    if not blender and sistema == "Windows" and os.environ.get("ProgramFiles"):
        instalados = (Path(os.environ["ProgramFiles"]) / "Blender Foundation").glob("Blender */blender.exe")
        blender = next((str(p) for p in sorted(instalados, reverse=True) if p.is_file()), None)
    versao_blender = consulta([blender, "--version"]).splitlines() if blender else []
    remoto = bool(os.environ.get("SSH_CONNECTION") or os.environ.get("CODESPACES") or os.environ.get("REMOTE_CONTAINERS"))
    ambiente = "indicador de execução remota" if remoto else "origem local ou remota indeterminada"
    return {"escopo": "máquina que executou este comando", "indicador_do_ambiente": ambiente,
            "sistema": sistema, "arquitetura": platform.machine(), "cpu":cpu, "cpu_logicas": os.cpu_count(),
            "ram_GiB": round(ram / 2**30, 1) if ram else None, "gpu": gpu or "indeterminada",
            "ram_disponivel_GiB":round(disponivel/2**30,1) if disponivel is not None else None,
            "gpus_nvidia":amostras,
            "vram_total_GiB": max((gpu["vram_mib"] or 0 for gpu in amostras), default=0) / 1024 or None,
            "disco_livre_GiB": round(shutil.disk_usage(pasta).free / 2**30, 1),
            "blender": {"detectado":bool(blender), "executavel":blender,
                        "versao":versao_blender[0] if versao_blender else None},
            "python": sys.version.split()[0], "comandos": {n: bool(shutil.which(n)) for n in
            ("claude", "codex", "agy", "gemini", "ffmpeg", "ffprobe", "git", "node", "blender", "obsidian", "uv")}}

def recomendar_estrategia(
    diagnostico: dict[str, Any],
    orcamento_mensal_brl: float = 0.0,
    meta_gpu_pct: int = 100,
    uso_simultaneo: bool = False,
) -> dict[str, Any]:
    """Calcula perfil de execução honesto com base em RAM, VRAM, orçamento e coexistência."""
    ram = float(diagnostico.get("ram_GiB") or 0.0)
    vram = float(diagnostico.get("vram_total_GiB") or 0.0)
    meta_pct = max(20, min(100, int(meta_gpu_pct)))
    if uso_simultaneo and meta_pct > 60:
        meta_pct = 60
    vram_efetiva = round(vram * (meta_pct / 100.0), 2) if vram > 0 else 0.0

    if vram >= 12.0 and ram >= 23.0:
        perfil = "producao-local-potente"
        lotes = "concorrência moderada (1-2 tarefas pesadas ou fila em lote)"
        quantizacao = "FP16 / Q6_K-Q8_0 quando suportado"
    elif vram >= 6.0 and ram >= 14.5:
        perfil = "orcamento-zero-gpu-intermediaria" if orcamento_mensal_brl == 0 else "hibrido-gpu-intermediaria"
        lotes = "fila sequencial (1 tarefa pesada por vez) com pausa/retomada"
        quantizacao = "Q4_K_M / FP8 ou resolução reduzida em prévias"
    else:
        perfil = "orcamento-zero-pc-fraco" if orcamento_mensal_brl == 0 else "nuvem-ou-apis-controladas"
        lotes = "somente tarefas leves em CPU, gravação própria ou processamento em nuvem com teto"
        quantizacao = "modelos leves em CPU (<= 3B-4B Q4) ou ferramentas tradicionais sem IA"

    medidas = [
        f"Estratégia de fila: {lotes}.",
        f"Quantização/precisão sugerida: {quantizacao}.",
    ]
    if uso_simultaneo:
        medidas.append(
            "Uso simultâneo ativo (jogos/trabalho): reduzir prioridade de processo (BelowNormal/nice), "
            "executar apenas 1 job em fila e pausar renders pesados durante atividades interativas."
        )
    if orcamento_mensal_brl == 0:
        medidas.append("Orçamento zero: priorizar ferramentas gratuitas locais, voz própria e serviços com cota gratuita documentada.")
    else:
        medidas.append(f"Orçamento informado (R$ {orcamento_mensal_brl:.2f}/mês): exigir confirmação antes de qualquer chamada paga.")

    return {
        "perfil": perfil,
        "ram_GiB": ram,
        "vram_total_GiB": vram,
        "meta_gpu_pct": meta_pct,
        "vram_referencia_GiB": vram_efetiva,
        "orcamento_mensal_brl": float(orcamento_mensal_brl),
        "uso_simultaneo": bool(uso_simultaneo),
        "medidas": medidas,
        "aviso_honesto": (
            "Meta de utilização de GPU é orientação de planejamento (fila, lote, resolução e prioridade de processo), "
            "não um limitador rígido garantido por hardware ou driver."
        ),
    }



def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--orcamento", type=float, default=0.0, help="Teto mensal em reais")
    cli.add_argument("--meta-gpu", type=int, choices=range(20, 101), default=100, metavar="20–100")
    cli.add_argument("--uso-simultaneo", action="store_true")
    args = cli.parse_args()
    if not math.isfinite(args.orcamento) or args.orcamento < 0:
        cli.error("O orçamento mensal deve ser finito e igual ou superior a zero.")
    inventario = detectar()
    inventario["estrategia_de_execucao"] = recomendar_estrategia(
        inventario, args.orcamento, args.meta_gpu, args.uso_simultaneo
    )
    print(json.dumps(inventario, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()
