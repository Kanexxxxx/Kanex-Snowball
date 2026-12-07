"""Validação e identificação de arquivos locais do projeto."""
import hashlib
import json
from pathlib import Path
import uuid


def arquivo_do_projeto(raiz, nome):
    if not isinstance(nome, str) or not nome.strip():
        raise ValueError("Informe um caminho relativo do projeto.")
    relativo = Path(nome)
    if relativo.anchor or ".." in relativo.parts or caminho_protegido(relativo):
        raise ValueError("Use um artefato do projeto em caminho permitido.")
    caminho = (raiz / relativo).resolve(strict=True)
    if not caminho.is_relative_to(raiz) or not caminho.is_file() or not caminho.stat().st_size:
        raise ValueError(f"Arquivo ausente, vazio ou fora do projeto: {nome}")
    if caminho_protegido(caminho.relative_to(raiz)):
        raise ValueError("Use um artefato fora de diretórios protegidos.")
    return caminho


def caminho_protegido(caminho):
    return any(parte.lower().startswith(".env") or parte.lower() in {".git", ".ssh", ".aws"}
               for parte in caminho.parts)


def impressao(arquivo):
    digest = hashlib.sha256()
    with arquivo.open("rb") as stream:
        for bloco in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(bloco)
    return digest.hexdigest()


def objeto_json(arquivo, limite=1024 * 1024):
    if arquivo.stat().st_size > limite:
        raise ValueError(f"JSON acima do limite permitido: {arquivo.name}")
    dados = json.loads(arquivo.read_text(encoding="utf-8-sig"))
    if not isinstance(dados, dict):
        raise ValueError(f"{arquivo.name} precisa conter um objeto JSON.")
    return dados


def identidade(raiz):
    manifesto = raiz / "projeto.json"
    registrado = objeto_json(manifesto).get("projeto_id") if manifesto.is_file() else None
    if registrado:
        return str(uuid.UUID(registrado))
    # Projetos antigos podem assinar uma revisão local sem reescrever o manifesto.
    return str(uuid.uuid5(uuid.NAMESPACE_URL, raiz.as_uri()))
