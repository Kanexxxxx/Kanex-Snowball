"""Inventário local do criador, sem rede ou identificadores pessoais."""
import json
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
            "disco_livre_GiB": round(shutil.disk_usage(pasta).free / 2**30, 1),
            "blender": {"detectado":bool(blender), "executavel":blender,
                        "versao":versao_blender[0] if versao_blender else None},
            "python": sys.version.split()[0], "comandos": {n: bool(shutil.which(n)) for n in
            ("claude", "codex", "agy", "gemini", "ffmpeg", "ffprobe", "git", "node", "blender", "obsidian", "uv")}}

if __name__ == "__main__":
    print(json.dumps(detectar(), indent=2, ensure_ascii=False))
