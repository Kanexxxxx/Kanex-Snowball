"""Diagnóstico avançado de hardware, ambiente local/remoto e recomendação de estratégia.

Sem envio de dados para rede nem coleta de identificadores pessoais.
"""
import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any


def consulta(args: list[str], timeout: int = 12) -> str:
    if not shutil.which(args[0]):
        return ""
    try:
        p = subprocess.run(args, capture_output=True, text=True, errors="replace", timeout=timeout)
        return p.stdout.strip() if p.returncode == 0 else ""
    except (OSError, subprocess.TimeoutExpired):
        return ""


def _detectar_nvidia() -> list[dict[str, Any]]:
    raw = consulta(
        [
            "nvidia-smi",
            "--query-gpu=name,memory.total,memory.free,driver_version,utilization.gpu",
            "--format=csv,noheader,nounits",
        ]
    )
    gpus = []
    for linha in raw.splitlines():
        partes = [p.strip() for p in linha.split(",")]
        if len(partes) >= 4:
            vram_total = float(partes[1]) / 1024.0 if partes[1].replace(".", "", 1).isdigit() else None
            vram_livre = float(partes[2]) / 1024.0 if partes[2].replace(".", "", 1).isdigit() else None
            uso_pct = int(partes[4]) if len(partes) >= 5 and partes[4].isdigit() else None
            gpus.append(
                {
                    "nome": partes[0],
                    "vram_total_GiB": round(vram_total, 2) if vram_total is not None else None,
                    "vram_livre_GiB": round(vram_livre, 2) if vram_livre is not None else None,
                    "driver": partes[3],
                    "uso_atual_pct": uso_pct,
                    "backend": "CUDA",
                }
            )
    return gpus


def _detectar_ambiente_execucao() -> dict[str, Any]:
    """Diferencia máquina pessoal local de containers, CI, SSH ou ambientes em nuvem."""
    indicadores = []
    if os.environ.get("CODESPACES") == "true":
        indicadores.append("GitHub Codespaces")
    if os.environ.get("GITHUB_ACTIONS") == "true":
        indicadores.append("GitHub Actions")
    if os.environ.get("COLAB_RELEASE_TAG") or os.environ.get("COLAB_GPU"):
        indicadores.append("Google Colab")
    if os.environ.get("RUNPOD_POD_ID"):
        indicadores.append("RunPod")
    if os.environ.get("SSH_CONNECTION") or os.environ.get("SSH_CLIENT"):
        indicadores.append("Sessão SSH remota")
    if Path("/.dockerenv").exists():
        indicadores.append("Container Docker")
    if os.environ.get("WSL_DISTRO_NAME"):
        indicadores.append("WSL")
    remoto = bool(indicadores)
    return {
        "tipo": "remoto-ou-virtualizado" if remoto else "local",
        "indicadores": indicadores,
        "aviso": (
            "Ambiente remoto/virtualizado detectado: este hardware não representa necessariamente o computador pessoal do usuário."
            if remoto
            else "Execução em máquina local detectada."
        ),
    }


def _detectar_ram(sistema: str) -> tuple[float | None, float | None]:
    total = None
    livre = None
    if sistema == "Windows":
        cmd = (
            "$os = Get-CimInstance Win32_OperatingSystem; "
            "[Console]::Write(\"$($os.TotalVisibleMemorySize),$($os.FreePhysicalMemory)\")"
        )
        dados = consulta(["powershell", "-NoProfile", "-Command", cmd])
        partes = dados.split(",")
        if len(partes) == 2 and partes[0].isdigit() and partes[1].isdigit():
            total = round(int(partes[0]) / (1024 ** 2), 1)
            livre = round(int(partes[1]) / (1024 ** 2), 1)
    elif sistema == "Darwin":
        dados = consulta(["sysctl", "-n", "hw.memsize"])
        if dados.isdigit():
            total = round(int(dados) / (1024 ** 3), 1)
    elif sistema == "Linux":
        try:
            meminfo = Path("/proc/meminfo").read_text(encoding="utf-8")
            vals = {}
            for linha in meminfo.splitlines():
                if ":" in linha:
                    k, v = linha.split(":", 1)
                    num = v.strip().split()[0]
                    if num.isdigit():
                        vals[k] = int(num)
            if "MemTotal" in vals:
                total = round(vals["MemTotal"] / (1024 ** 2), 1)
            if "MemAvailable" in vals:
                livre = round(vals["MemAvailable"] / (1024 ** 2), 1)
        except OSError:
            pass
    return total, livre


def detectar() -> dict[str, Any]:
    sistema = platform.system()
    ram_total, ram_livre = _detectar_ram(sistema)
    gpus_nvidia = _detectar_nvidia()
    gpu_texto = ", ".join(f"{g['nome']} ({g['vram_total_GiB']} GiB)" for g in gpus_nvidia)
    backends: list[str] = []

    if gpus_nvidia:
        backends.append("CUDA")
    if sistema == "Windows":
        if not gpu_texto:
            gpu_texto = consulta(["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_VideoController).Name"])
        backends.append("DirectML")
    elif sistema == "Darwin":
        if platform.machine() == "arm64":
            backends.append("Metal")
        if not gpu_texto:
            raw = consulta(["system_profiler", "SPDisplaysDataType", "-json"])
            if raw.startswith("{"):
                gpu_texto = ", ".join(x.get("sppci_model", "") for x in json.loads(raw).get("SPDisplaysDataType", []))
    elif sistema == "Linux":
        if shutil.which("rocm-smi"):
            backends.append("ROCm")
        if not gpu_texto:
            gpu_texto = "\n".join(
                line for line in consulta(["lspci"]).splitlines()
                if any(tag in line for tag in ("VGA", "3D controller", "Display controller"))
            )

    blender = shutil.which("blender")
    if not blender and sistema == "Windows" and os.environ.get("ProgramFiles"):
        instalados = (Path(os.environ["ProgramFiles"]) / "Blender Foundation").glob("Blender */blender.exe")
        blender = next((str(p) for p in sorted(instalados, reverse=True) if p.is_file()), None)
    versao_blender = consulta([blender, "--version"]).splitlines() if blender else []

    vram_max = max((g["vram_total_GiB"] or 0.0 for g in gpus_nvidia), default=0.0)
    vram_livre = max((g["vram_livre_GiB"] or 0.0 for g in gpus_nvidia), default=0.0)

    return {
        "sistema": sistema,
        "arquitetura": platform.machine(),
        "ambiente_execucao": _detectar_ambiente_execucao(),
        "cpu_logicas": os.cpu_count(),
        "ram_GiB": ram_total,
        "ram_disponivel_GiB": ram_livre,
        "gpu": gpu_texto or "indeterminada",
        "gpus_detalhadas": gpus_nvidia,
        "vram_total_GiB": vram_max if vram_max > 0 else None,
        "vram_livre_GiB": vram_livre if vram_livre > 0 else None,
        "backends_aceleracao": backends,
        "disco_livre_GiB": round(shutil.disk_usage(".").free / 2**30, 1),
        "blender": {
            "detectado": bool(blender),
            "executavel": blender,
            "versao": versao_blender[0] if versao_blender else None,
        },
        "python": sys.version.split()[0],
        "comandos": {
            n: bool(shutil.which(n))
            for n in (
                "claude", "codex", "antigravity", "gemini",
                "ffmpeg", "ffprobe", "git", "node", "blender",
                "ollama", "obsidian", "uv",
            )
        },
    }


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


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--orcamento", type=float, default=0.0, help="Orçamento mensal em BRL")
    p.add_argument("--meta-gpu", type=int, default=100, help="Meta orientativa de uso da GPU (20-100)")
    p.add_argument("--uso-simultaneo", action="store_true", help="Pessoa usará o PC para jogos/trabalho ao mesmo tempo")
    a = p.parse_args()
    diag = detectar()
    saida = {"diagnostico": diag, "estrategia": recomendar_estrategia(diag, a.orcamento, a.meta_gpu, a.uso_simultaneo)}
    print(json.dumps(saida, indent=2, ensure_ascii=False))
