"""Informa os conectores declarados no projeto, sem expor configuração ou credenciais."""
from pathlib import Path
import json
p = Path(".mcp.json")
if p.is_file():
    print("Conectores locais:", ", ".join(sorted(json.loads(p.read_text(encoding="utf-8-sig")).get("mcpServers", {}))))
else:
    print("Sem conector declarado no projeto. A montagem local funciona offline.")
