#!/usr/bin/env bash

# Fancy launcher for Smart PDF Assistant with color animations.
# Usage:
#   ./run_with_fx.sh "/absolute/path/to/file.pdf"
#   ./run_with_fx.sh "/path/a.pdf" "/path/b.pdf"

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

if [[ $# -lt 1 ]]; then
  printf "Usage: %s <pdf-path-1> [pdf-path-2 ...]\n" "$0"
  exit 1
fi

source "$SCRIPT_DIR/terminal_fx.sh"

print_banner
pulse_dots "Booting assistant" 14
thinking_spinner "Checking environment" 2

if [[ ! -d ".venv" ]]; then
  printf "\nCreating local .venv...\n"
  python3 -m venv .venv
fi

# shellcheck disable=SC1091
source ".venv/bin/activate"

thinking_spinner "Installing dependencies (if needed)" 1
pip install -r requirements.txt >/dev/null 2>&1 || true

typewrite "Assistant is ready. Launching interactive chat now..."
printf "${BOLD}${CYAN}Tip:${RESET} use /summary, /keywords, /save, /exit\n\n"

python app.py --pdfs "$@"
