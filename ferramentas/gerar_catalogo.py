"""Recria o catálogo a partir das skills e valida todas as listas de pacotes."""
import re
from pathlib import Path
kit = Path(__file__).resolve().parents[1]
skills = {p.parent.name: p for p in (kit / "skills").glob("*/SKILL.md")}
uso = {s: [] for s in skills}
for pacote in sorted((kit / "pacotes").glob("*.txt")):
    for s in pacote.read_text(encoding="utf-8-sig").splitlines():
        if s.strip() and not s.startswith("#"):
            uso[s].append(pacote.stem)
linhas = ["# Catálogo de skills", "", "Cada pacote instala somente a seleção indicada. Consulte [origens](ORIGENS.md) e [opções externas](EXTERNAS.md).", "", "| Skill | Procedimento | Pacotes |", "|---|---|---|"]
for nome, p in sorted(skills.items()):
    if not (p.parent / "LICENSE").exists():
        raise ValueError(f"Falta licença para {nome}")
    fm = p.read_text(encoding="utf-8-sig").split("---", 2)[1]
    descricao = re.search(r"^description:\s*(.*?)(?=^\w[\w-]*:|\Z)", fm, re.M | re.S).group(1)
    descricao = " ".join(descricao.strip(" >-|'\n\"").split()).replace("|", "/")
    linhas.append(f"| [{nome}]({nome}/SKILL.md) | {descricao} | {', '.join(uso[nome])} |")
(kit / "skills/CATALOGO.md").write_text("\n".join(linhas)+"\n", encoding="utf-8")
print(f"{len(skills)} skills catalogadas.")
