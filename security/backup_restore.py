"""Backup verificável com manifesto SHA-256 e teste real de restauração — Kanex Snowball."""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
import re
from typing import Any

IGNORAR_PASTAS = {".git", "__pycache__", ".agente-cache", ".agente-local", ".venv", "node_modules", "quarentena"}


def caminho_seguro(raiz, nome):
    relativo = PurePosixPath(nome)
    if (not relativo.parts or relativo.is_absolute() or ".." in relativo.parts
            or any(":" in parte or "\\" in parte for parte in relativo.parts)):
        raise ValueError("Caminho inválido no manifesto.")
    alvo = raiz.joinpath(*relativo.parts)
    if alvo.resolve() != alvo or not alvo.is_relative_to(raiz):
        raise ValueError("O backup não aceita redirecionamento por link.")
    return alvo


def sha256_bytes(caminho: Path) -> str:
    h = hashlib.sha256()
    with caminho.open("rb") as fp:
        for bloco in iter(lambda: fp.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def criar_backup(origem: Path, destino: Path) -> dict[str, Any]:
    origem = Path(origem).resolve()
    destino = Path(destino).resolve()
    if not origem.is_dir() or destino.is_relative_to(origem) or origem.is_relative_to(destino):
        raise ValueError("Use pastas de origem e destino independentes.")
    if destino.exists() and any(destino.iterdir()):
        raise ValueError("Escolha uma pasta vazia ou nova para o backup.")
    arquivos_dir = destino / "arquivos"
    arquivos_dir.mkdir(parents=True, exist_ok=True)

    manifesto: dict[str, str] = {}
    for arq in sorted(origem.rglob("*")):
        if not arq.is_file():
            continue
        rel = arq.relative_to(origem)
        if (any(parte in IGNORAR_PASTAS or parte.startswith(".env") for parte in rel.parts)
                or arq.resolve() != arq):
            continue
        alvo = arquivos_dir / rel
        alvo.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(arq, alvo)
        manifesto[rel.as_posix()] = sha256_bytes(alvo)

    meta = {
        "ecossistema": "Kanex Snowball",
        "criado_em": datetime.now(timezone.utc).isoformat(),
        "total_arquivos": len(manifesto),
        "checksums_sha256": manifesto,
    }
    (destino / "manifesto-backup.json").write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")
    return meta


def verificar_backup(pasta_backup: Path) -> dict[str, Any]:
    pasta_backup = Path(pasta_backup).resolve()
    meta = json.loads((pasta_backup / "manifesto-backup.json").read_text(encoding="utf-8"))
    arquivos_dir = pasta_backup / "arquivos"
    if arquivos_dir.resolve() != arquivos_dir:
        raise ValueError("O diretório de dados do backup precisa ser local.")
    erros = []
    for rel, esperado in meta["checksums_sha256"].items():
        arq = caminho_seguro(arquivos_dir, rel)
        if not isinstance(esperado, str) or not re.fullmatch("[a-f0-9]{64}", esperado):
            raise ValueError("Checksum inválido no manifesto.")
        if not arq.is_file():
            erros.append(f"Ausente no backup: {rel}")
        elif sha256_bytes(arq) != esperado:
            erros.append(f"Checksum divergente no backup: {rel}")
    return {"integro": not erros, "total_verificado": len(meta["checksums_sha256"]), "erros": erros}


def restaurar_backup(pasta_backup: Path, destino_restauracao: Path) -> dict[str, Any]:
    ver = verificar_backup(pasta_backup)
    if not ver["integro"]:
        raise ValueError(f"Backup corrompido, restauração abortada: {ver['erros'][:5]}")
    pasta_backup = Path(pasta_backup).resolve()
    destino_restauracao = Path(destino_restauracao).resolve()
    if destino_restauracao.exists() and any(destino_restauracao.iterdir()):
        raise ValueError("Restaure sempre em uma pasta vazia para não sobrescrever dados.")
    destino_restauracao.mkdir(parents=True, exist_ok=True)
    meta = json.loads((pasta_backup / "manifesto-backup.json").read_text(encoding="utf-8"))
    arquivos_dir = pasta_backup / "arquivos"
    for rel, esperado in meta["checksums_sha256"].items():
        src = caminho_seguro(arquivos_dir, rel)
        dst = caminho_seguro(destino_restauracao, rel)
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        if sha256_bytes(dst) != esperado:
            raise ValueError(f"Falha de integridade após copiar {rel}")
    return {"restaurado": True, "destino": str(destino_restauracao), "arquivos": len(meta["checksums_sha256"])}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="acao", required=True)
    c = sub.add_parser("criar")
    c.add_argument("origem", type=Path)
    c.add_argument("destino", type=Path)
    v = sub.add_parser("verificar")
    v.add_argument("backup", type=Path)
    r = sub.add_parser("restaurar")
    r.add_argument("backup", type=Path)
    r.add_argument("destino", type=Path)
    a = p.parse_args()
    if a.acao == "criar":
        res = criar_backup(a.origem, a.destino)
    elif a.acao == "verificar":
        res = verificar_backup(a.backup)
    else:
        res = restaurar_backup(a.backup, a.destino)
    print(json.dumps(res, ensure_ascii=False, indent=2))
    if a.acao == "verificar" and not res["integro"]:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
