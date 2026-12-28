# Traditional AI vs GenAI — DevOps Demo (15 min)

## The Story

One shared app. One anomaly. Two AI approaches. One clear boundary.

```
┌─────────────────────────────────────────────────────────────────┐
│                    Shared Flask App (/metrics)                   │
│          cpu | memory | latency | error_rate  (live data)        │
└──────────────────────┬──────────────────────────────────────────┘
                       │
          ┌────────────┴────────────┐
          ▼                         ▼
┌─────────────────────┐   ┌──────────────────────────┐
│   TRADITIONAL AI    │   │         GenAI             │
│  Isolation Forest   │   │   LLM (GPT-4o-mini)       │
│  (scikit-learn)     │   │                           │
│                     │   │                           │
│  Output:            │   │  Output:                  │
│  ✅ "ANOMALY"       │   │  ✅ Root-cause explanation │
│  ✅ Score: -0.12    │   │  ✅ Runbook action         │
│  ✅ Scale: True     │   │  ✅ K8s HPA YAML patch     │
│                     │   │                           │
│  ❌ No explanation  │   │  ❌ Needs API / internet   │
│  ❌ No YAML gen     │   │  ❌ Non-deterministic      │
└─────────────────────┘   └──────────────────────────┘
          │                         │
          └────────────┬────────────┘
                       ▼
            Human reviews & applies
            kubectl apply -f out/genai_k8s_patch.yaml
```

## Project Structure

```
01_Tradition-AI_Gen-AI_DevOps_updated/
├── app/
│   ├── app.py              # Shared Flask app — /metrics endpoint
│   └── Dockerfile
├── traditional_ai/
│   └── detect_anomaly.py   # Isolation Forest anomaly detector
├── genai/
│   └── explain_and_fix.py  # LLM: explain + generate K8s YAML
├── demo_data/
│   └── metrics_history.csv # Historical metrics to train the model
├── k8s/
│   └── deployment.yaml     # K8s Deployment + Service for the app
├── out/                    # Generated outputs (git-ignored)
│   ├── trad_ai_result.json # Traditional AI verdict
│   └── genai_k8s_patch.yaml# GenAI-generated HPA YAML
├── compare.py              # Side-by-side terminal comparison
├── demo.sh                 # One-shot 15-min demo runner
└── requirements.txt
```

## 15-Minute Demo Script

| Time  | Step | What you show |
|-------|------|---------------|
| 0:00  | Intro | Explain the goal: same app, same anomaly, two AI approaches |
| 1:00  | `./demo.sh` | Start the app, show live `/metrics` output |
| 3:00  | Step 2 | Traditional AI trains on history, scores live metrics → label + score only |
| 6:00  | **Pause** | "Traditional AI stops here — it can detect but not explain or fix" |
| 7:00  | Step 3 | GenAI reads the same result → explains root cause + generates HPA YAML |
| 10:00 | Step 4 | Side-by-side comparison table in terminal |
| 12:00 | Step 5 | Show generated YAML, optionally `kubectl apply` it |
| 14:00 | Wrap-up | "Chain them: Traditional AI detects → GenAI explains → Human approves" |

## Quick Start

```bash
# No API key needed — GenAI step uses a simulated response for demo
./demo.sh

# With real OpenAI (optional)
OPENAI_API_KEY=sk-... ./demo.sh
```

## The Key Boundary

| Capability | Traditional AI | GenAI |
|---|---|---|
| Detect anomaly | ✅ | ✅ |
| Numeric score | ✅ | ✅ |
| Works offline | ✅ | ❌ |
| Explain root cause | ❌ | ✅ |
| Suggest runbook | ❌ | ✅ |
| Generate K8s YAML | ❌ | ✅ |
| Conversational Q&A | ❌ | ✅ |
| Consistent output | ✅ | ❌ (probabilistic) |

> **Sweet spot:** Use Traditional AI for fast, cheap, high-volume detection.
> Use GenAI for explanation, artifact generation, and on-call assistance.
> Never auto-apply GenAI-generated manifests — always require human review.
