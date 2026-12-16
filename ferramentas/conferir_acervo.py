"""Confere se cada skill de um acervo local tem destino no kit.

Uso:
    python -I ferramentas/conferir_acervo.py <pasta-do-acervo>

Para cada SKILL.md do acervo, procura, nesta ordem:
  1. uma skill do kit com o mesmo conteúdo (mesmo SHA-256);
  2. uma pasta do kit com o mesmo nome (pelo nome da pasta ou pelo `name:` do cabeçalho);
  3. um registro em recursos/acervo-referencias.json (pelo nome, pelo nome da pasta ou pelo
     campo `pasta_no_acervo`, usado quando a skill foi registrada com outro nome).

Mostra o total e lista o que ficou sem destino. Sai com código 1 se faltar algum.
Só lê arquivos; não copia nada.
"""
import hashlib
import json
import sys
from pathlib import Path

KIT = Path(__file__).resolve().parents[1]


def nome_do_cabecalho(texto):
    if not texto.startswith("---"):
        return None
    for linha in texto.split("---", 2)[1].splitlines():
        if linha.strip().startswith("name:"):
            return linha.split(":", 1)[1].strip().strip("\"'")
    return None


def main(pasta):
    raiz = Path(pasta)
    if not raiz.is_dir():
        sys.exit(f"Pasta não encontrada: {pasta}")
    kit_hash = {hashlib.sha256(p.read_bytes()).hexdigest() for p in (KIT / "skills").glob("*/SKILL.md")}
    kit_nomes = {p.parent.name for p in (KIT / "skills").glob("*/SKILL.md")}
    registros = json.loads((KIT / "recursos/acervo-referencias.json").read_text(encoding="utf-8"))
    refs = {r["nome"] for r in registros}
    # skills registradas com outro nome (por exemplo, para não expor um cliente) apontam a pasta de origem
    pastas_ref = {r["pasta_no_acervo"] for r in registros if r.get("pasta_no_acervo")}

    vistos, sem_destino = {}, {}
    for arq in sorted(raiz.rglob("SKILL.md")):
        texto = arq.read_text(encoding="utf-8", errors="replace")
        nome = nome_do_cabecalho(texto) or arq.parent.name
        candidatos = {nome, arq.parent.name}
        ok = (hashlib.sha256(arq.read_bytes()).hexdigest() in kit_hash
              or candidatos & kit_nomes or candidatos & refs
              or arq.parent.relative_to(raiz).as_posix() in pastas_ref)
        vistos.setdefault(nome, ok)
        if ok:
            vistos[nome] = True
            sem_destino.pop(nome, None)
        elif not vistos[nome]:
            sem_destino[nome] = arq.relative_to(raiz).as_posix()

    print(f"{len(vistos)} nomes únicos no acervo; {len(vistos) - len(sem_destino)} com destino no kit.")
    for nome, caminho in sorted(sem_destino.items()):
        print(f"  sem destino: {nome}  ({caminho})")
    return 1 if sem_destino else 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1]))
