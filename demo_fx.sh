#!/usr/bin/env bash

# Demo script for terminal animations only.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "$SCRIPT_DIR/terminal_fx.sh"

print_banner
pulse_dots "Loading semantic engine" 16
thinking_spinner "Reading document pages" 2
thinking_spinner "Building embeddings index" 3
typewrite "Bot: I analyzed your PDF and found the key points."
typewrite "Bot: Page 2, words 134-201 mention your main objective."
printf "\n${GREEN}${BOLD}FX demo complete.${RESET}\n"
