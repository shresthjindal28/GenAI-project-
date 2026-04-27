#!/usr/bin/env bash

# Reusable terminal effects for Smart PDF Assistant.

set -euo pipefail

RESET="\033[0m"
BOLD="\033[1m"
DIM="\033[2m"
CYAN="\033[36m"
MAGENTA="\033[35m"
GREEN="\033[32m"
YELLOW="\033[33m"
BLUE="\033[34m"

print_banner() {
  printf "${BOLD}${MAGENTA}\n"
  printf "==============================================\n"
  printf "        SMART PDF ASSISTANT TERMINAL FX       \n"
  printf "==============================================\n"
  printf "${RESET}\n"
}

thinking_spinner() {
  local message="${1:-Thinking}"
  local duration="${2:-2}"
  local spin='-\|/'
  local end_time=$((SECONDS + duration))
  local i=0
  while (( SECONDS < end_time )); do
    local c="${spin:i++%${#spin}:1}"
    printf "\r${CYAN}${BOLD}%s${RESET} ${YELLOW}%s${RESET}" "$c" "$message"
    sleep 0.08
  done
  printf "\r${GREEN}${BOLD}OK${RESET} ${GREEN}%s done.${RESET}\n" "$message"
}

typewrite() {
  local text="${1:-Response ready.}"
  local delay="${2:-0.012}"
  local i
  for ((i = 0; i < ${#text}; i++)); do
    printf "${BLUE}%s${RESET}" "${text:$i:1}"
    sleep "$delay"
  done
  printf "\n"
}

pulse_dots() {
  local label="${1:-Loading}"
  local loops="${2:-16}"
  local i dots
  for ((i = 1; i <= loops; i++)); do
    dots=$(printf "%*s" $(( (i % 4) )) "" | tr " " ".")
    printf "\r${DIM}${label}${dots}   ${RESET}"
    sleep 0.12
  done
  printf "\r${GREEN}${label} complete.${RESET}\n"
}
