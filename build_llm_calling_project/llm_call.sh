#!/usr/bin/env bash
# =============================================================================
# llm_call.sh — DevOps LLM CLI Tool
# Supports: OpenAI | Anthropic Claude | AWS Bedrock | Google Gemini
# Usage: ./llm_call.sh
# =============================================================================

set -euo pipefail

# ── Colors ────────────────────────────────────────────────────────────────────
RED='\033[0;31m'; GREEN='\033[0;32m'; YELLOW='\033[1;33m'
CYAN='\033[0;36m'; BOLD='\033[1m'; RESET='\033[0m'

# ── Config (override via env or .env file) ────────────────────────────────────
PROVIDER="${LLM_PROVIDER:-gemini}"           # openai | anthropic | bedrock | gemini
OPENAI_MODEL="${OPENAI_MODEL:-gpt-4o-mini}"
ANTHROPIC_MODEL="${ANTHROPIC_MODEL:-claude-3-5-haiku-20241022}"
BEDROCK_MODEL="${BEDROCK_MODEL:-anthropic.claude-3-haiku-20240307-v1:0}"
BEDROCK_REGION="${AWS_REGION:-us-east-1}"
GEMINI_MODEL="${GEMINI_MODEL:-gemini-2.0-flash}"
MAX_TOKENS="${MAX_TOKENS:-1024}"
SYSTEM_PROMPT="You are a senior DevOps engineer assistant. Be concise, practical, and use examples."

# ── Load .env if present ──────────────────────────────────────────────────────
[[ -f ".env" ]] && source .env

# ── Helpers ───────────────────────────────────────────────────────────────────
log_info()  { echo -e "${CYAN}[INFO]${RESET}  $*"; }
log_ok()    { echo -e "${GREEN}[OK]${RESET}    $*"; }
log_error() { echo -e "${RED}[ERROR]${RESET} $*" >&2; }

check_dep() { command -v "$1" &>/dev/null || { log_error "'$1' is required but not installed."; exit 1; }; }

# ── Dependency checks ─────────────────────────────────────────────────────────
check_dep curl
check_dep jq

# ── Provider functions ────────────────────────────────────────────────────────
call_openai() {
  local prompt="$1"
  [[ -z "${OPENAI_API_KEY:-}" ]] && { log_error "OPENAI_API_KEY is not set."; exit 1; }

  local payload
  payload=$(jq -n \
    --arg model   "$OPENAI_MODEL" \
    --arg system  "$SYSTEM_PROMPT" \
    --arg prompt  "$prompt" \
    --argjson max "$MAX_TOKENS" \
    '{model: $model, max_tokens: $max, messages: [
        {role: "system", content: $system},
        {role: "user",   content: $prompt}
    ]}')

  local response
  response=$(curl -sf https://api.openai.com/v1/chat/completions \
    -H "Authorization: Bearer $OPENAI_API_KEY" \
    -H "Content-Type: application/json" \
    -d "$payload")

  echo "$response" | jq -r '.choices[0].message.content'
}

call_anthropic() {
  local prompt="$1"
  [[ -z "${ANTHROPIC_API_KEY:-}" ]] && { log_error "ANTHROPIC_API_KEY is not set."; exit 1; }

  local payload
  payload=$(jq -n \
    --arg model   "$ANTHROPIC_MODEL" \
    --arg system  "$SYSTEM_PROMPT" \
    --arg prompt  "$prompt" \
    --argjson max "$MAX_TOKENS" \
    '{model: $model, max_tokens: $max, system: $system,
      messages: [{role: "user", content: $prompt}]}')

  local response
  response=$(curl -sf https://api.anthropic.com/v1/messages \
    -H "x-api-key: $ANTHROPIC_API_KEY" \
    -H "anthropic-version: 2023-06-01" \
    -H "Content-Type: application/json" \
    -d "$payload")

  echo "$response" | jq -r '.content[0].text'
}

call_gemini() {
  local prompt="$1"
  [[ -z "${GEMINI_API_KEY:-}" ]] && { log_error "GEMINI_API_KEY is not set."; exit 1; }

  local payload
  payload=$(jq -n \
    --arg system "$SYSTEM_PROMPT" \
    --arg prompt "$prompt" \
    --argjson max "$MAX_TOKENS" \
    '{system_instruction: {parts: [{text: $system}]},
      contents: [{role: "user", parts: [{text: $prompt}]}],
      generationConfig: {maxOutputTokens: $max}}')

  local response
  response=$(curl -s \
    "https://generativelanguage.googleapis.com/v1beta/models/${GEMINI_MODEL}:generateContent?key=${GEMINI_API_KEY}" \
    -H "Content-Type: application/json" \
    -d "$payload") || { log_error "curl request failed."; return 1; }

  # surface API errors instead of silently returning blank
  if echo "$response" | jq -e '.error' &>/dev/null; then
    log_error "Gemini API error: $(echo "$response" | jq -r '.error.message')"
    return 1
  fi

  local text
  text=$(echo "$response" | jq -r '.candidates[0].content.parts[0].text // empty')

  if [[ -z "$text" ]]; then
    log_error "Empty response from Gemini. Full response:"
    echo "$response" | jq '.' >&2
    return 1
  fi

  echo "$text"
}

call_bedrock() {
  local prompt="$1"
  check_dep aws

  local payload
  payload=$(jq -n \
    --arg system  "$SYSTEM_PROMPT" \
    --arg prompt  "$prompt" \
    --argjson max "$MAX_TOKENS" \
    '{anthropic_version: "bedrock-2023-05-31", max_tokens: $max,
      system: $system,
      messages: [{role: "user", content: $prompt}]}')

  local response
  response=$(aws bedrock-runtime invoke-model \
    --region "$BEDROCK_REGION" \
    --model-id "$BEDROCK_MODEL" \
    --body "$(echo "$payload" | base64)" \
    --cli-binary-format raw-in-base64-out \
    /dev/stdout 2>/dev/null)

  echo "$response" | jq -r '.content[0].text'
}

# ── Banner ────────────────────────────────────────────────────────────────────
print_banner() {
  echo -e "${BOLD}${CYAN}"
  echo "╔══════════════════════════════════════════╗"
  echo "║       DevOps LLM CLI — Remote API        ║"
  echo "╚══════════════════════════════════════════╝"
  echo -e "${RESET}"
  echo -e "  Provider  : ${GREEN}${PROVIDER}${RESET}"
  case "$PROVIDER" in
    openai)    echo -e "  Model     : ${GREEN}${OPENAI_MODEL}${RESET}" ;;
    anthropic) echo -e "  Model     : ${GREEN}${ANTHROPIC_MODEL}${RESET}" ;;
    bedrock)   echo -e "  Model     : ${GREEN}${BEDROCK_MODEL}${RESET}" ;;
    gemini)    echo -e "  Model     : ${GREEN}${GEMINI_MODEL}${RESET}" ;;
  esac
  echo -e "  Max Tokens: ${GREEN}${MAX_TOKENS}${RESET}"
  echo ""
  echo -e "  ${YELLOW}Type your prompt and press Enter. Type 'exit' to quit.${RESET}"
  echo ""
}

# ── Main loop ─────────────────────────────────────────────────────────────────
main() {
  print_banner

  while true; do
    echo -ne "${BOLD}${GREEN}You ▶ ${RESET}"
    read -r user_prompt

    [[ -z "$user_prompt" ]] && continue
    [[ "$user_prompt" == "exit" || "$user_prompt" == "quit" ]] && {
      log_ok "Goodbye!"; exit 0
    }

    echo -e "\n${CYAN}LLM ▶${RESET}"
    echo -e "${YELLOW}────────────────────────────────────────────${RESET}"

    local answer
    case "$PROVIDER" in
      openai)    answer=$(call_openai    "$user_prompt") || continue ;;
      anthropic) answer=$(call_anthropic "$user_prompt") || continue ;;
      bedrock)   answer=$(call_bedrock   "$user_prompt") || continue ;;
      gemini)    answer=$(call_gemini    "$user_prompt") || continue ;;
      *)
        log_error "Unknown provider '$PROVIDER'. Use: openai | anthropic | bedrock | gemini"
        exit 1
        ;;
    esac

    echo -e "$answer"
    echo -e "${YELLOW}────────────────────────────────────────────${RESET}\n"
  done
}

main
