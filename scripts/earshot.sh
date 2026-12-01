#!/usr/bin/env bash
# Roda o Earshot instalado por scripts/setup-som.sh: bash scripts/earshot.sh <comando> [...]
# "mcp" como comando inicia o servidor MCP (é o que o .mcp.json usa).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
for dir in "${EARSHOT_DIR:-}" "$ROOT/tools/earshot" "$HOME/tools/earshot"; do
  if [ -n "$dir" ] && [ -x "$dir/.venv/bin/python" ]; then
    export EARSHOT_THREADS="${EARSHOT_THREADS:-3}"
    exec "$dir/.venv/bin/python" -m earshot "$@"
  fi
done
echo "earshot não está instalado: rode 'bash scripts/setup-som.sh' na raiz do repositório." >&2
exit 1
