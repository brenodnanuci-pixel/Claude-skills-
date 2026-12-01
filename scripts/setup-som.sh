#!/usr/bin/env bash
# Instala as ferramentas de som da skill som-no-video: o SFX Kit e o Earshot.
# Roda da raiz do repositório: bash scripts/setup-som.sh
# Precisa de git, Python 3.10+ e ffmpeg. O Earshot baixa ~1,1 GB de modelos de escuta no primeiro uso.
set -euo pipefail
cd "$(dirname "$0")/.."

if [ ! -d reels/sfx-kit ]; then
  git clone --depth 1 https://github.com/wyzowl/sfx-kit reels/sfx-kit
fi

EARSHOT_DIR="${EARSHOT_DIR:-tools/earshot}"
if [ ! -x "$EARSHOT_DIR/.venv/bin/python" ]; then
  [ -d "$EARSHOT_DIR" ] || git clone --depth 1 https://github.com/Leonxlnx/earshot "$EARSHOT_DIR"
  python3 -m venv "$EARSHOT_DIR/.venv"
  # PyTorch só de CPU (menor); se esse índice estiver bloqueado, usa o do PyPI.
  "$EARSHOT_DIR/.venv/bin/python" -m pip install torch --index-url https://download.pytorch.org/whl/cpu \
    || "$EARSHOT_DIR/.venv/bin/python" -m pip install torch
  # Do GitHub, nunca "pip install earshot": esse nome no PyPI é outro programa.
  "$EARSHOT_DIR/.venv/bin/python" -m pip install -e "$EARSHOT_DIR[listen,mcp]"
fi

"$EARSHOT_DIR/.venv/bin/python" -m earshot doctor
