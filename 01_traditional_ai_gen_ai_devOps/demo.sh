#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
# demo.sh  —  15-minute Traditional AI vs GenAI DevOps Demo
# ─────────────────────────────────────────────────────────────────────────────
# Usage:
#   ./demo.sh                          # full demo (no API key = simulated GenAI)
#   OPENAI_API_KEY=sk-... ./demo.sh    # full demo with real OpenAI call
# ─────────────────────────────────────────────────────────────────────────────
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
VENV="$ROOT/.venv"

# ── Setup ────────────────────────────────────────────────────────────────────
echo ""
echo "╔══════════════════════════════════════════════════════════╗"
echo "║   Traditional AI  vs  GenAI  —  DevOps Demo (15 min)    ║"
echo "╚══════════════════════════════════════════════════════════╝"
echo ""

if [ ! -d "$VENV" ]; then
  echo "📦  Creating virtual environment …"
  python3 -m venv "$VENV"
  "$VENV/bin/pip" install -q -r "$ROOT/requirements.txt"
  echo "✅  Dependencies installed"
fi

PY="$VENV/bin/python"

# ── Step 1: Start the app in background ──────────────────────────────────────
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  STEP 1 — Start the shared Flask app (the 'pod' we monitor)"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
APP_PID=""
"$PY" "$ROOT/app/app.py" &
APP_PID=$!
sleep 1
echo "✅  App running on http://localhost:8080  (PID $APP_PID)"
echo "    Sample metrics:"
curl -s http://localhost:8080/metrics | python3 -m json.tool || true
echo ""

# ── Step 2: Traditional AI ────────────────────────────────────────────────────
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  STEP 2 — Traditional AI: Anomaly Detection"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
APP_URL=http://localhost:8080/metrics "$PY" "$ROOT/traditional_ai/detect_anomaly.py"
echo ""
read -rp "  ⏸  Press ENTER to continue to GenAI step …"

# ── Step 3: GenAI ─────────────────────────────────────────────────────────────
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  STEP 3 — GenAI: Explain + Generate Kubernetes Fix"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
"$PY" "$ROOT/genai/explain_and_fix.py"
echo ""
read -rp "  ⏸  Press ENTER to see the side-by-side comparison …"

# ── Step 4: Compare ───────────────────────────────────────────────────────────
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  STEP 4 — Side-by-Side Comparison"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
"$PY" "$ROOT/compare.py"

# ── Step 5: Apply the generated patch ────────────────────────────────────────
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  STEP 5 — (Optional) Apply GenAI-generated K8s HPA patch"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "  Generated YAML is at: out/genai_k8s_patch.yaml"
echo "  To apply (requires a running cluster):"
echo "    kubectl apply -f out/genai_k8s_patch.yaml"
echo "    kubectl get hpa demo-app-hpa"
echo ""

# ── Cleanup ───────────────────────────────────────────────────────────────────
if [ -n "$APP_PID" ]; then
  kill "$APP_PID" 2>/dev/null || true
  echo "🛑  App stopped (PID $APP_PID)"
fi
echo ""
echo "✅  Demo complete!"
