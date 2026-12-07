#!/usr/bin/env bash
# Instalador Universal do Kanex Snowball para macOS, Linux, WSL e Termux (sem sudo, sem Python obrigatorio)
# Inspecione antes de executar: https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/setup/instalar.sh
set -euo pipefail

API_REF="https://api.github.com/repos/Kanexxxxx/Kanex-Snowball/git/ref/heads/main"
RAW_BASE="https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball"
INSTALL_ROOT="${HOME}/.local/share/kanex-snowball"
BIN_DIR="${HOME}/.local/bin"

printf "\n  KANEX SNOWBALL | Instalador Universal (macOS / Linux / WSL)\n"

HAS_NODE=0
HAS_PY=0
PY_CMD=""
command -v node >/dev/null 2>&1 && HAS_NODE=1
if command -v python3 >/dev/null 2>&1; then HAS_PY=1; PY_CMD="python3"
elif command -v python >/dev/null 2>&1; then HAS_PY=1; PY_CMD="python"; fi

printf "  - Node.js (CLI sem Python): %s\n" "$([ "$HAS_NODE" -eq 1 ] && echo "encontrado" || echo "nao encontrado")"
printf "  - Python (scripts completos): %s\n" "$([ "$HAS_PY" -eq 1 ] && echo "encontrado ($PY_CMD)" || echo "nao encontrado")"

if [ "$HAS_NODE" -eq 0 ] && [ "$HAS_PY" -eq 0 ]; then
  printf "\n  Nenhum runtime local (Node.js ou Python 3.9+) encontrado.\n"
  printf "  Opcao 1 (sem instalar nada): use o modo chat em https://kanexxxxx.github.io/Kanex-Snowball/instalar.html\n"
  printf "  Opcao 2: instale Node.js (brew/apt) ou Python 3.9+ e execute este instalador novamente.\n"
  exit 1
fi

SHA="$(curl -fsSL -H "User-Agent: Kanex-Snowball-Installer/2.0" "$API_REF" | grep -oE '[0-9a-f]{40}' | head -n 1)"
if [ -z "$SHA" ]; then
  echo "Erro: nao foi possivel resolver a revisao oficial do GitHub." >&2
  exit 1
fi

printf "\n  Origem oficial : https://github.com/Kanexxxxx/Kanex-Snowball\n"
printf "  Revisao fixada : %s\n" "$SHA"
printf "  Destino local  : %s (sem sudo)\n" "$BIN_DIR/snowball"
printf "  Autoriza baixar e instalar o comando 'snowball' dessa revisao oficial? [s/N] "
read -r RESP </dev/tty || RESP=""
case "$(printf '%s' "$RESP" | tr '[:upper:]' '[:lower:]')" in
  s|sim) ;;
  *) echo "  Instalacao cancelada."; exit 1 ;;
esac

mkdir -p "$INSTALL_ROOT" "$BIN_DIR"

if [ "$HAS_NODE" -eq 1 ]; then
  curl -fsSL "$RAW_BASE/$SHA/cli/snowball.mjs" -o "$INSTALL_ROOT/snowball.mjs"
  cat > "$BIN_DIR/snowball" <<EOF
#!/usr/bin/env bash
exec node "$INSTALL_ROOT/snowball.mjs" "\$@"
EOF
else
  curl -fsSL "$RAW_BASE/$SHA/setup/snowball.py" -o "$INSTALL_ROOT/snowball.py"
  cat > "$BIN_DIR/snowball" <<EOF
#!/usr/bin/env bash
exec "$PY_CMD" "$INSTALL_ROOT/snowball.py" "\$@"
EOF
fi

chmod +x "$BIN_DIR/snowball"
printf "\n  Pronto! Garanta que %s esteja no PATH e execute:\n" "$BIN_DIR"
printf "    snowball doctor\n    snowball init\n    snowball search \"criar um site com animacao\"\n\n"
