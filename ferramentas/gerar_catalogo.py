"""Recria o catálogo e valida pacotes, avisos e atribuições das skills."""
import hashlib
import json
import re
from pathlib import Path
kit = Path(__file__).resolve().parents[1]
skills = {p.parent.name: p for p in (kit / "skills").glob("*/SKILL.md")}
atribuicoes = json.loads((kit / "recursos/atribuicoes-skills.json").read_text(encoding="utf-8"))
registros = {item["nome"]: item for item in atribuicoes}
if len(registros) != len(atribuicoes) or registros.keys() != skills.keys():
    raise ValueError("Cada skill precisa de um único registro de atribuição.")
indice = json.loads((kit / "recursos/indice.json").read_text(encoding="utf-8"))
# o acervo (skills trazidas de fora em lote) fica num arquivo à parte, para o índice continuar leve
if (kit / "recursos/acervo.json").is_file():
    indice += json.loads((kit / "recursos/acervo.json").read_text(encoding="utf-8"))
skills_indice = {item["nome"]: item for item in indice if item["categoria"] == "skill instalável"}
uso = {s: [] for s in skills}
for pacote in sorted((kit / "pacotes").glob("*.txt")):
    for s in pacote.read_text(encoding="utf-8-sig").splitlines():
        if s.strip() and not s.startswith("#"):
            uso[s].append(pacote.stem)
linhas = ["# Catálogo de skills", "", "Cada pacote instala somente a seleção indicada. Consulte [origens](ORIGENS.md) e [opções externas](EXTERNAS.md).", "", "| Skill | Procedimento | Pacotes |", "|---|---|---|"]
for nome, p in sorted(skills.items()):
    if not (p.parent / "LICENSE").exists():
        raise ValueError(f"Falta licença para {nome}")
    atrib = registros[nome]
    manifesto = p.relative_to(kit).as_posix()
    aviso = (kit / atrib["aviso"]).resolve()
    if atrib["caminho"] != manifesto or aviso.parent != p.parent or not aviso.is_file():
        raise ValueError(f"Caminho ou aviso de licença inválido para {nome}")
    sha = hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
    if atrib["sha256_manifesto"] != sha or skills_indice.get(nome, {}).get("sha256_manifesto") != sha:
        raise ValueError(f"Atualize o SHA-256 de {manifesto} nos catálogos de recursos.")
    fm = p.read_text(encoding="utf-8-sig").split("---", 2)[1]
    descricao = re.search(r"^description:\s*(.*?)(?=^\w[\w-]*:|\Z)", fm, re.M | re.S).group(1)
    descricao = " ".join(descricao.strip(" >-|'\n\"").split()).replace("|", "/")
    linhas.append(f"| [{nome}]({nome}/SKILL.md) | {descricao} | {', '.join(uso[nome])} |")
(kit / "skills/CATALOGO.md").write_text("\n".join(linhas)+"\n", encoding="utf-8")
print(f"{len(skills)} skills catalogadas.")
