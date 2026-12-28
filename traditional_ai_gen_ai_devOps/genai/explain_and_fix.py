"""
GenAI — Explain Anomaly + Generate Kubernetes Fix
==================================================
Reads the Traditional AI result (out/trad_ai_result.json) and asks an LLM to:
  1. Explain the anomaly in plain English (root-cause hypothesis)
  2. Suggest a runbook action
  3. Generate a Kubernetes HPA / resource-patch YAML

What GenAI ADDS over Traditional AI:
  ✅ Natural-language explanation of the anomaly
  ✅ Root-cause hypothesis
  ✅ Actionable runbook suggestion
  ✅ Generates a ready-to-apply Kubernetes YAML patch
  ✅ Can answer follow-up questions (conversational)

Requires: OPENAI_API_KEY env var  (or set LLM_ENDPOINT for a local model)
"""

import os, json, sys, textwrap
import requests

TRAD_AI_RESULT = os.path.join(os.path.dirname(__file__), "../out/trad_ai_result.json")
OUT_YAML       = os.path.join(os.path.dirname(__file__), "../out/genai_k8s_patch.yaml")

# ── Build prompt ─────────────────────────────────────────────────────────────
def build_prompt(result: dict) -> str:
    m = result["metrics"]
    return textwrap.dedent(f"""
        You are a senior DevOps engineer. A Traditional AI anomaly detector flagged
        the following pod metrics as an anomaly:

          cpu_percent       : {m['cpu_percent']}%
          mem_mb            : {m['mem_mb']} MB
          latency_ms        : {m['latency_ms']} ms
          error_rate_percent: {m['error_rate_percent']}%
          anomaly_score     : {result['anomaly_score']}  (Isolation Forest; lower = worse)
          needs_scaling     : {result['needs_scaling']}

        The Traditional AI only gave a label ("ANOMALY") and a score.
        Your job is to go further:

        1. EXPLAIN: In 2-3 sentences, what is the likely root cause of this anomaly?
        2. RUNBOOK: What is the immediate action a DevOps engineer should take?
        3. K8S_PATCH: Generate a valid Kubernetes YAML that adds a HorizontalPodAutoscaler
           targeting a Deployment named "demo-app" in namespace "default",
           with minReplicas=2, maxReplicas=6, and CPU targetAverageUtilization=70.
           Output ONLY the YAML block for K8S_PATCH, no extra text inside it.

        Format your response EXACTLY as:
        EXPLAIN: <your explanation>
        RUNBOOK: <your runbook action>
        K8S_PATCH:
        ```yaml
        <kubernetes yaml here>
        ```
    """).strip()

# ── Call LLM ─────────────────────────────────────────────────────────────────
def call_llm(prompt: str) -> str:
    api_key = os.environ.get("OPENAI_API_KEY", "")
    llm_endpoint = os.environ.get("LLM_ENDPOINT", "")

    if api_key:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
            json={"model": "gpt-4o-mini", "messages": [{"role": "user", "content": prompt}], "temperature": 0.3},
            timeout=30,
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]

    elif llm_endpoint:
        resp = requests.post(llm_endpoint, json={"prompt": prompt}, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        return data.get("text") or data.get("output") or data.get("generated") or data.get("result", "")

    else:
        # ── DEMO FALLBACK: simulated GenAI response (no API key needed for demo) ──
        return textwrap.dedent("""
            EXPLAIN: The pod is experiencing a CPU spike (96.5%) combined with high memory
            usage (1010 MB) and elevated latency (1850 ms), which strongly suggests a
            traffic surge or a memory leak causing GC pressure and thread starvation.
            The 27% error rate confirms the service is degraded and likely dropping requests.

            RUNBOOK: Immediately scale the deployment horizontally (kubectl scale deploy/demo-app
            --replicas=4), check application logs for OOM or timeout errors
            (kubectl logs -l app=demo-app --tail=50), and verify downstream dependencies
            (DB, cache) are healthy. If the issue persists, trigger a rolling restart.

            K8S_PATCH:
            ```yaml
            apiVersion: autoscaling/v2
            kind: HorizontalPodAutoscaler
            metadata:
              name: demo-app-hpa
              namespace: default
            spec:
              scaleTargetRef:
                apiVersion: apps/v1
                kind: Deployment
                name: demo-app
              minReplicas: 2
              maxReplicas: 6
              metrics:
              - type: Resource
                resource:
                  name: cpu
                  target:
                    type: Utilization
                    averageUtilization: 70
            ```
        """).strip()

# ── Parse and display ─────────────────────────────────────────────────────────
def parse_and_display(raw: str):
    print("\n" + "═" * 60)
    print("  🤖  GenAI Response")
    print("═" * 60)

    explain, runbook, k8s_patch = "", "", ""
    lines = raw.splitlines()
    section = None
    yaml_lines = []
    in_yaml = False

    for line in lines:
        if line.startswith("EXPLAIN:"):
            section = "explain"
            explain = line[len("EXPLAIN:"):].strip()
        elif line.startswith("RUNBOOK:"):
            section = "runbook"
            runbook = line[len("RUNBOOK:"):].strip()
        elif line.startswith("K8S_PATCH:"):
            section = "k8s"
        elif section == "explain" and line.strip():
            explain += " " + line.strip()
        elif section == "runbook" and line.strip():
            runbook += " " + line.strip()
        elif section == "k8s":
            if line.strip() == "```yaml":
                in_yaml = True
            elif line.strip() == "```":
                in_yaml = False
            elif in_yaml:
                yaml_lines.append(line)

    k8s_patch = "\n".join(yaml_lines)

    print(f"\n📖  EXPLAIN (root-cause hypothesis):\n  {explain}\n")
    print(f"📋  RUNBOOK (immediate action):\n  {runbook}\n")
    print(f"⚙️   K8S PATCH (generated YAML):\n")
    print(k8s_patch)

    # Save YAML
    os.makedirs(os.path.dirname(OUT_YAML), exist_ok=True)
    with open(OUT_YAML, "w") as f:
        f.write(k8s_patch)
    print(f"\n📁 YAML saved → {OUT_YAML}")
    print(f"   Apply with: kubectl apply -f {OUT_YAML}\n")

    return k8s_patch

# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    if not os.path.exists(TRAD_AI_RESULT):
        print(f"❌  Run traditional_ai/detect_anomaly.py first (expected: {TRAD_AI_RESULT})")
        sys.exit(1)

    with open(TRAD_AI_RESULT) as f:
        result = json.load(f)

    print("📥  Loaded Traditional AI result:")
    print(f"    Verdict: {result['verdict']}  |  Score: {result['anomaly_score']}")
    print(f"    Metrics: cpu={result['metrics']['cpu_percent']}%  "
          f"mem={result['metrics']['mem_mb']}MB  "
          f"latency={result['metrics']['latency_ms']}ms  "
          f"errors={result['metrics']['error_rate_percent']}%")

    print("\n🔄  Sending to GenAI for explanation + fix generation …")
    prompt = build_prompt(result)
    raw_response = call_llm(prompt)
    parse_and_display(raw_response)
