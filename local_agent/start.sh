#!/usr/bin/env bash
# macOS / Linux: set up everything and open the clinic agent chat. Run: ./start.sh
set -euo pipefail
cd "$(dirname "$0")"

if ! command -v uv >/dev/null 2>&1; then
  export PATH="$HOME/.local/bin:$PATH"
fi
if ! command -v uv >/dev/null 2>&1; then
  echo "uv is not installed (it installs Python and packages; made by Astral: https://docs.astral.sh/uv/)."
  read -r -p "Install uv with the official command 'curl -LsSf https://astral.sh/uv/install.sh | sh'? [Y/n] " ans
  case "${ans:-y}" in
    [Yy]*) curl -LsSf https://astral.sh/uv/install.sh | sh ;;
    *) echo "uv is needed to run. Exiting."; exit 1 ;;
  esac
fi

exec uv run --no-project --python 3.12 run.py "$@"
