#!/bin/sh
# Instalador do Kanex Snowball para Linux, WSL e Termux (POSIX sh puro, sem sudo).
# Uma linha no terminal:
#   curl -fsSL https://github.com/Kanexxxxx/Kanex-Snowball/releases/latest/download/install.sh | sh
# Opções (passe depois de "sh -s --"): --simular (mostra o plano), --sim (automação,
# sem mexer no perfil do shell), --forcar, --revisao <sha>, --sha256 <hash>, --modo-script.
# Fonte: https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/setup/instalar.sh
set -eu

API_BASE="${SNOWBALL_API_BASE:-https://api.github.com/repos/Kanexxxxx/Kanex-Snowball}"
RAW_BASE="${SNOWBALL_RAW_BASE:-https://raw.githubusercontent.com/Kanexxxxx/Kanex-Snowball}"
# Caminhos sem a API REST (que aceita só 60 consultas por hora por IP sem login):
# a página de Releases e o Git por HTTP.
RELEASES_URL="${SNOWBALL_RELEASES_URL:-https://github.com/Kanexxxxx/Kanex-Snowball/releases}"
GIT_BASE="${SNOWBALL_GIT_BASE:-https://github.com/Kanexxxxx/Kanex-Snowball}"
USER_AGENT="Kanex-Snowball-Installer/2.4"
INSTALL_ROOT="${SNOWBALL_INSTALL_ROOT:-${HOME}/.local/share/kanex-snowball}"
BIN_DIR="${SNOWBALL_BIN_DIR:-${HOME}/.local/bin}"
MAX_SCRIPT_BYTES=2500000
MAX_RELEASE_BYTES=26214400

REVISAO=""
SHA256_ESPERADO=""
SIMULAR=0
FORCAR=0
SIM=0
MODO_SCRIPT=0

while [ "$#" -gt 0 ]; do
  case "$1" in
    --revisao) REVISAO="${2:-}"; shift 2 ;;
    --sha256) SHA256_ESPERADO="${2:-}"; shift 2 ;;
    --simular) SIMULAR=1; shift ;;
    --forcar) FORCAR=1; shift ;;
    --sim) SIM=1; shift ;;
    --modo-script) MODO_SCRIPT=1; shift ;;
    *) printf 'Erro: opção desconhecida: %s\n' "$1" >&2; exit 2 ;;
  esac
done

STAGE_DIR=""
cleanup() {
  if [ -n "$STAGE_DIR" ] && [ -d "$STAGE_DIR" ]; then
    rm -rf "$STAGE_DIR"
  fi
}
trap cleanup EXIT INT TERM

fail() {
  printf 'Erro: %s\n' "$*" >&2
  exit 1
}

check_no_symlink() {
  case "$1" in
    /*) check_path="$1" ;;
    *) check_path="$PWD/$1" ;;
  esac
  while [ "$check_path" != "/" ]; do
    if [ -L "$check_path" ]; then
      fail "Link simbólico não permitido no caminho de instalação: $check_path"
    fi
    check_path="$(dirname "$check_path")"
  done
}

quote_shell_path() {
  printf "'%s'" "$(printf '%s' "$1" | sed "s/'/'\\\\''/g")"
}

sha256_file() {
  if command -v sha256sum >/dev/null 2>&1; then
    sha256sum "$1" | awk '{print $1}'
  elif command -v shasum >/dev/null 2>&1; then
    shasum -a 256 "$1" | awk '{print $1}'
  else
    fail "Nem sha256sum nem shasum disponíveis para verificar integridade."
  fi
}

git_blob_sha1_file() {
  sz="$(wc -c < "$1" | tr -d '[:space:]')"
  if command -v sha1sum >/dev/null 2>&1; then
    (printf 'blob %s\0' "$sz"; cat "$1") | sha1sum | awk '{print $1}'
  elif command -v shasum >/dev/null 2>&1; then
    (printf 'blob %s\0' "$sz"; cat "$1") | shasum -a 1 | awk '{print $1}'
  else
    fail "Nem sha1sum nem shasum disponíveis para verificar integridade de blob Git."
  fi
}

download_limited() {
  url="$1"
  out="$2"
  limit="$3"
  curl -fsSL -H "User-Agent: $USER_AGENT" --max-time 25 --max-filesize "$limit" "$url" -o "$out" \
    || fail "Falha ao baixar (ou tamanho acima de ${limit} bytes): $url"
  actual="$(wc -c < "$out" | tr -d '[:space:]')"
  if [ "$actual" -le 0 ] || [ "$actual" -gt "$limit" ]; then
    fail "Arquivo baixado inválido ou acima do limite seguro (${actual} bytes)."
  fi
}

NODE_OK=0
NODE_VER="ausente"
if command -v node >/dev/null 2>&1; then
  NODE_VER="$(node -v 2>/dev/null || printf '')"
  maj="$(printf '%s' "$NODE_VER" | sed -n 's/^v\([0-9][0-9]*\)\..*/\1/p')"
  if [ -n "$maj" ] && [ "$maj" -ge 18 ]; then
    NODE_OK=1
  else
    NODE_VER="${NODE_VER} (exige >= v18)"
  fi
fi

PY_OK=0
PY_CMD=""
PY_VER="ausente"
for cand in python3 python; do
  if command -v "$cand" >/dev/null 2>&1; then
    ver="$("$cand" -c "import sys; print(f'{sys.version_info[0]}.{sys.version_info[1]}.{sys.version_info[2]}')" 2>/dev/null || printf '')"
    maj="$(printf '%s' "$ver" | cut -d. -f1)"
    min="$(printf '%s' "$ver" | cut -d. -f2)"
    if [ -n "$maj" ] && [ -n "$min" ]; then
      if [ "$maj" -gt 3 ] || { [ "$maj" -eq 3 ] && [ "$min" -ge 9 ]; }; then
        PY_OK=1
        PY_CMD="$cand"
        PY_VER="$ver"
        break
      else
        PY_VER="${ver} (exige >= 3.9)"
      fi
    fi
  fi
done

printf '\n  Kanex Snowball\n  Coragem é colocar uma ideia à prova e aprender antes que o medo decida por você.\n\n'
case "$INSTALL_ROOT" in /*) ;; *) INSTALL_ROOT="$PWD/$INSTALL_ROOT" ;; esac
case "$BIN_DIR" in /*) ;; *) BIN_DIR="$PWD/$BIN_DIR" ;; esac
check_no_symlink "$INSTALL_ROOT"
check_no_symlink "$BIN_DIR"
check_no_symlink "$BIN_DIR/snowball"

printf '  - Node.js (>= 18): %s\n' "$NODE_VER"
printf '  - Python (>= 3.9): %s\n' "$PY_VER"

OS_NAME="$(uname -s | tr '[:upper:]' '[:lower:]')"
# Android (Termux): o binário linux não acha DNS fora de /etc/resolv.conf; usa o alvo android.
if [ -n "${TERMUX_VERSION:-}" ] || case "${PREFIX:-}" in *com.termux*) true ;; *) false ;; esac; then
  OS_NAME="android"
fi
ARCH_RAW="$(uname -m)"
case "$ARCH_RAW" in
  x86_64|amd64) ARCH_NAME="amd64" ;;
  arm64|aarch64) ARCH_NAME="arm64" ;;
  *) ARCH_NAME="" ;;
esac

MODO=""
TARGET_REL=""
SHA=""
RELEASE_PKG_URL=""
RELEASE_SUMS_URL=""
RELEASE_TAG=""
RELEASE_PKG_NAME="snowball-${OS_NAME}-${ARCH_NAME}.tar.gz"

if [ "$MODO_SCRIPT" -eq 0 ] && [ -z "$REVISAO" ] && [ -n "$ARCH_NAME" ]; then
  if [ "$OS_NAME" = "linux" ] || [ "$OS_NAME" = "darwin" ] || [ "$OS_NAME" = "android" ]; then
    # 1. Página de Releases: /releases/latest redireciona para /releases/tag/<versão>.
    #    Funciona mesmo quando a API recusa por limite de consultas.
    LOC="$(curl -sS -o /dev/null -w '%{redirect_url}' -H "User-Agent: $USER_AGENT" --max-time 15 "${RELEASES_URL}/latest" 2>/dev/null || true)"
    TAG="$(printf '%s' "$LOC" | sed -n 's|^.*/releases/tag/\([^/?#]*\)$|\1|p')"
    if printf '%s' "$TAG" | grep -Eq '^v[0-9]+\.[0-9]+\.[0-9]+([.-][0-9A-Za-z.-]+)?$'; then
      SUMS="$(curl -fsSL -H "User-Agent: $USER_AGENT" --max-time 15 --max-filesize 262144 "${RELEASES_URL}/download/${TAG}/SHA256SUMS.txt" 2>/dev/null || true)"
      if printf '%s\n' "$SUMS" | grep -Eq "^[0-9a-fA-F]{64}[[:space:]]+\*?${RELEASE_PKG_NAME}[[:space:]]*\$"; then
        RELEASE_PKG_URL="${RELEASES_URL}/download/${TAG}/${RELEASE_PKG_NAME}"
        RELEASE_SUMS_URL="${RELEASES_URL}/download/${TAG}/SHA256SUMS.txt"
        RELEASE_TAG="$TAG"
      fi
    fi
    # 2. API REST, como segunda opção.
    if [ -z "$RELEASE_PKG_URL" ]; then
      REL_JSON="$(curl -fsSL -H "User-Agent: $USER_AGENT" --max-time 15 "${API_BASE}/releases/latest" 2>/dev/null || true)"
      if printf '%s' "$REL_JSON" | grep -q "$RELEASE_PKG_NAME" && printf '%s' "$REL_JSON" | grep -q "SHA256SUMS.txt"; then
        RELEASE_PKG_URL="$(printf '%s' "$REL_JSON" | grep -oE "https://[^\"]+${RELEASE_PKG_NAME}" | head -n 1 || true)"
        RELEASE_SUMS_URL="$(printf '%s' "$REL_JSON" | grep -oE 'https://[^"]+SHA256SUMS\.txt' | head -n 1 || true)"
        RELEASE_TAG="$(printf '%s' "$REL_JSON" | grep -oE '"tag_name"[[:space:]]*:[[:space:]]*"[^"]+"' | head -n 1 | sed 's/.*"\([^"]*\)"$/\1/' || true)"
      fi
    fi
  fi
fi

if [ -n "$RELEASE_PKG_URL" ] && [ -n "$RELEASE_SUMS_URL" ]; then
  MODO="native-release"
elif [ "$NODE_OK" -eq 1 ]; then
  MODO="node"
  TARGET_REL="cli/snowball.mjs"
elif [ "$PY_OK" -eq 1 ]; then
  MODO="python"
  TARGET_REL="setup/snowball.pyz"
else
  printf '\n  Nada foi instalado: não achei a Release publicada nem Node.js >= 18 / Python >= 3.9.\n'
  if [ "$OS_NAME" = "android" ]; then
    printf '  No Termux, rode "pkg install -y python" e cole o comando de novo.\n'
  fi
  printf '  Sem instalar nada: abra o Claude, ChatGPT ou Gemini e diga "ATIVAR SNOWBALL".\n'
  printf '  Guia: https://github.com/Kanexxxxx/Kanex-Snowball/blob/main/docs/comecar/comece-aqui.md\n'
  exit 1
fi

if [ "$MODO" != "native-release" ]; then
  if [ -n "$REVISAO" ]; then
    printf '%s' "$REVISAO" | grep -qE '^[0-9a-f]{40}$' || fail "--revisao inválido (esperado SHA de 40 hex)."
    SHA="$REVISAO"
  else
    SHA="$(curl -fsSL -H "User-Agent: $USER_AGENT" --max-time 25 "${API_BASE}/git/ref/heads/main" 2>/dev/null | grep -oE '[0-9a-f]{40}' | head -n 1 || true)"
    if [ -z "$SHA" ]; then
      # Anúncio de refs do Git por HTTP (o mesmo que o `git clone` lê), sem a API REST.
      SHA="$(curl -fsSL -H "User-Agent: $USER_AGENT" --max-time 25 --max-filesize 1000000 "${GIT_BASE}/info/refs?service=git-upload-pack" 2>/dev/null \
        | tr '\000' '\n' | grep -oE '[0-9a-f]{40} refs/heads/main$' | head -n 1 | cut -c1-40 || true)"
    fi
    printf '%s' "$SHA" | grep -qE '^[0-9a-f]{40}$' || fail "Não foi possível resolver a revisão oficial do GitHub."
  fi
fi

printf '\n  Modo escolhido : %s\n' "$MODO"
printf '  Destino local  : %s (sem sudo)\n' "$BIN_DIR/snowball"
if [ "$MODO" = "native-release" ]; then
  printf '  Release oficial: %s (%s + SHA256SUMS.txt)\n' "${RELEASE_TAG:-latest}" "$RELEASE_PKG_NAME"
else
  printf '  Revisão fixada : %s (%s)\n' "$SHA" "$TARGET_REL"
  printf '  Nota honesta   : Git blob SHA-1 + SHA-256 validam integridade contra o GitHub, mas não substituem assinatura PGP/SSH offline.\n'
fi

if [ "$SIMULAR" -eq 1 ]; then
  printf '  Simulação concluída: nenhum arquivo foi gravado.\n'
  exit 0
fi

STAGE_DIR="$(mktemp -d "${TMPDIR:-/tmp}/snowball-inst.XXXXXX")"
mkdir -p "$INSTALL_ROOT" "$BIN_DIR"
check_no_symlink "$INSTALL_ROOT"
check_no_symlink "$BIN_DIR"
check_no_symlink "$BIN_DIR/snowball"
RECEIPT="$BIN_DIR/.snowball.sha256"
check_no_symlink "$RECEIPT"
for target in "$BIN_DIR/snowball" "$RECEIPT"; do
  if [ -e "$target" ] && [ ! -f "$target" ]; then
    fail "Era esperado um arquivo regular: $target"
  fi
done

# O recibo cobre atualizações de binários e o comentário cobre launchers anteriores.
if [ "$FORCAR" -eq 0 ]; then
  if [ -e "$RECEIPT" ] && ! grep -Eq '^KANEX-SNOWBALL-MANAGED sha256=[0-9a-f]{64}$' "$RECEIPT"; then
    fail "O recibo de destino pertence a outro programa: $RECEIPT"
  fi
  if [ -e "$BIN_DIR/snowball" ]; then
    installed_hash="$(sha256_file "$BIN_DIR/snowball")"
    if ! grep -Fqx "KANEX-SNOWBALL-MANAGED sha256=$installed_hash" "$RECEIPT" 2>/dev/null &&
       ! grep -q '^# KANEX-SNOWBALL-MANAGED sha256=' "$BIN_DIR/snowball"; then
      fail "'$BIN_DIR/snowball' já existe e não pertence ao Kanex Snowball. Use --forcar se desejar substituir."
    fi
  fi
fi

if [ "$MODO" = "native-release" ]; then
  download_limited "$RELEASE_SUMS_URL" "$STAGE_DIR/SHA256SUMS.txt" 262144
  download_limited "$RELEASE_PKG_URL" "$STAGE_DIR/$RELEASE_PKG_NAME" "$MAX_RELEASE_BYTES"
  EXPECTED_HASH="$(grep -E "[[:space:]]\*?${RELEASE_PKG_NAME}$" "$STAGE_DIR/SHA256SUMS.txt" | awk '{print $1}' | head -n 1)"
  [ -n "$EXPECTED_HASH" ] || fail "Checksum de ${RELEASE_PKG_NAME} ausente em SHA256SUMS.txt."
  ACTUAL_HASH="$(sha256_file "$STAGE_DIR/$RELEASE_PKG_NAME")"
  [ "$ACTUAL_HASH" = "$EXPECTED_HASH" ] || fail "Falha de integridade SHA-256 (${ACTUAL_HASH} != ${EXPECTED_HASH})."
  if [ -n "$SHA256_ESPERADO" ] && [ "$ACTUAL_HASH" != "$SHA256_ESPERADO" ]; then
    fail "SHA-256 difere de --sha256 informado."
  fi
  if tar -tzf "$STAGE_DIR/$RELEASE_PKG_NAME" | grep -qE '(^/|(^|/)\.\.(/|$))'; then
    fail "Path traversal detectado no arquivo tar.gz."
  fi
  tar -xzf "$STAGE_DIR/$RELEASE_PKG_NAME" -C "$STAGE_DIR" snowball
  check_no_symlink "$STAGE_DIR/snowball"
  [ -f "$STAGE_DIR/snowball" ] || fail "O pacote não contém um binário snowball regular."
  printf 'KANEX-SNOWBALL-MANAGED sha256=%s\n' "$(sha256_file "$STAGE_DIR/snowball")" > "$STAGE_DIR/receipt"
  chmod +x "$STAGE_DIR/snowball"
  mv "$STAGE_DIR/snowball" "$BIN_DIR/snowball"
  mv "$STAGE_DIR/receipt" "$RECEIPT"
  printf '  Binário nativo verificado (SHA-256: %s) instalado em %s\n' "$ACTUAL_HASH" "$BIN_DIR/snowball"
else
  META_JSON="$(curl -fsSL -H "User-Agent: $USER_AGENT" --max-time 25 "${API_BASE}/contents/${TARGET_REL}?ref=${SHA}" 2>/dev/null || true)"
  META_SHA=""
  META_SIZE=""
  if [ -n "$META_JSON" ]; then
    META_SHA="$(printf '%s' "$META_JSON" | grep -oE '"sha"[[:space:]]*:[[:space:]]*"[0-9a-f]{40}"' | head -n 1 | grep -oE '[0-9a-f]{40}' || true)"
    META_SIZE="$(printf '%s' "$META_JSON" | grep -oE '"size"[[:space:]]*:[[:space:]]*[0-9]+' | head -n 1 | grep -oE '[0-9]+' || true)"
    if [ -z "$META_SHA" ] || [ -z "$META_SIZE" ] || [ "$META_SIZE" -le 0 ] || [ "$META_SIZE" -gt "$MAX_SCRIPT_BYTES" ]; then
      fail "Metadados inválidos ou tamanho fora do limite para ${TARGET_REL}."
    fi
    download_limited "${RAW_BASE}/${SHA}/${TARGET_REL}" "$STAGE_DIR/cli-payload" "$META_SIZE"
  else
    # A API recusou (limite por IP): baixa da revisão fixada, com o teto de tamanho.
    download_limited "${RAW_BASE}/${SHA}/${TARGET_REL}" "$STAGE_DIR/cli-payload" "$MAX_SCRIPT_BYTES"
    printf '  Aviso: a API do GitHub não respondeu, então o blob SHA-1 não foi comparado com ela.\n'
    printf '         A revisão continua fixada e o download veio por HTTPS. Para conferir o arquivo, use --sha256.\n'
  fi
  ACTUAL_SIZE="$(wc -c < "$STAGE_DIR/cli-payload" | tr -d '[:space:]')"
  ACTUAL_BLOB="$(git_blob_sha1_file "$STAGE_DIR/cli-payload")"
  ACTUAL_SHA256="$(sha256_file "$STAGE_DIR/cli-payload")"
  if [ -n "$META_SHA" ] && { [ "$ACTUAL_SIZE" -ne "$META_SIZE" ] || [ "$ACTUAL_BLOB" != "$META_SHA" ]; }; then
    fail "Falha de integridade: tamanho ou blob SHA-1 divergente (${ACTUAL_BLOB} != ${META_SHA})."
  fi
  if [ -n "$SHA256_ESPERADO" ] && [ "$ACTUAL_SHA256" != "$SHA256_ESPERADO" ]; then
    fail "SHA-256 (${ACTUAL_SHA256}) diverge de --sha256 (${SHA256_ESPERADO})."
  fi

  if [ "$MODO" = "node" ]; then
    DEST_FILE="$INSTALL_ROOT/snowball.mjs"
    EXEC_LINE="exec node $(quote_shell_path "$DEST_FILE") \"\$@\""
  else
    DEST_FILE="$INSTALL_ROOT/snowball.pyz"
    EXEC_LINE="exec \"$PY_CMD\" -I $(quote_shell_path "$DEST_FILE") \"\$@\""
  fi
  check_no_symlink "$DEST_FILE"
  if [ -e "$DEST_FILE" ] && [ ! -f "$DEST_FILE" ]; then
    fail "Era esperado um arquivo regular: $DEST_FILE"
  fi
  if [ -e "$DEST_FILE" ] && [ "$FORCAR" -eq 0 ]; then
    existing_hash="$(sha256_file "$DEST_FILE")"
    if ! grep -Fq "KANEX-SNOWBALL-MANAGED sha256=$existing_hash " "$BIN_DIR/snowball" 2>/dev/null; then
      fail "Arquivo de destino já existe e foi preservado: $DEST_FILE"
    fi
  fi
  mv "$STAGE_DIR/cli-payload" "$DEST_FILE"
  cat > "$STAGE_DIR/snowball" <<EOF
#!/bin/sh
# KANEX-SNOWBALL-MANAGED sha256=${ACTUAL_SHA256} rev=${SHA}
${EXEC_LINE}
EOF
  chmod +x "$STAGE_DIR/snowball"
  mv "$STAGE_DIR/snowball" "$BIN_DIR/snowball"
  if [ -n "$META_SHA" ]; then ROTULO_BLOB="Verificado"; else ROTULO_BLOB="Calculado "; fi
  if [ -n "$META_SHA" ] || [ -n "$SHA256_ESPERADO" ]; then ROTULO_SHA="Verificado"; else ROTULO_SHA="Calculado "; fi
  printf '  %s: Git blob SHA-1 = %s\n' "$ROTULO_BLOB" "$ACTUAL_BLOB"
  printf '  %s: SHA-256        = %s\n' "$ROTULO_SHA" "$ACTUAL_SHA256"
fi

case ":${PATH}:" in
  *":${BIN_DIR}:"*)
    printf '\n  Pronto. Experimente:\n    snowball doctor\n    snowball search "sua ideia"\n\n'
    ;;
  *)
    PATH_LINE="export PATH=$(quote_shell_path "$BIN_DIR"):\"\$PATH\""
    PERFIL=""
    if [ "$SIM" -eq 0 ]; then
      for cand in "$HOME/.bashrc" "$HOME/.zshrc" "$HOME/.profile"; do
        if [ -f "$cand" ] && [ ! -L "$cand" ]; then PERFIL="$cand"; break; fi
      done
      if [ -n "$PERFIL" ] && ! grep -Fqx "$PATH_LINE" "$PERFIL"; then
        printf '\n# Kanex Snowball\n%s\n' "$PATH_LINE" >> "$PERFIL"
      fi
    fi
    printf '\n  Pronto. Abra um terminal novo (ou rode a linha abaixo) e experimente:\n'
    printf '    %s\n    snowball doctor\n    snowball search "sua ideia"\n\n' "$PATH_LINE"
    ;;
esac
