"""
Traditional AI — Anomaly Detection for DevOps
==============================================
Uses scikit-learn Isolation Forest (unsupervised ML) trained on historical
pod metrics to flag anomalies in real-time.

What Traditional AI CAN do here:
  ✅ Detect anomalies (is this metric reading unusual?)
  ✅ Predict if scaling is needed (threshold-based classifier)
  ✅ Give a numeric anomaly score

What Traditional AI CANNOT do here:
  ❌ Explain WHY it is an anomaly in plain English
  ❌ Suggest a specific runbook fix
  ❌ Generate a Kubernetes patch YAML
  ❌ Answer follow-up questions
"""

import sys, json, csv, io
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

FEATURES = ["cpu_percent", "mem_mb", "latency_ms", "error_rate_percent"]

# ── 1. Load historical data ──────────────────────────────────────────────────
def load_history(csv_path: str) -> np.ndarray:
    rows = []
    with open(csv_path) as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            parts = line.split(",")
            if parts[0] == "cpu_percent":   # header
                continue
            rows.append([float(p) for p in parts])
    return np.array(rows)

# ── 2. Train model ───────────────────────────────────────────────────────────
def train(X: np.ndarray):
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    model = IsolationForest(n_estimators=100, contamination=0.15, random_state=42)
    model.fit(X_scaled)
    return model, scaler

# ── 3. Predict ───────────────────────────────────────────────────────────────
def predict(model, scaler, sample: dict) -> dict:
    x = np.array([[sample[f] for f in FEATURES]])
    x_scaled = scaler.transform(x)
    label = model.predict(x_scaled)[0]          # 1 = normal, -1 = anomaly
    score = model.decision_function(x_scaled)[0] # lower = more anomalous

    is_anomaly = label == -1
    needs_scale = sample["cpu_percent"] > 80 or sample["mem_mb"] > 900

    return {
        "is_anomaly": bool(is_anomaly),
        "anomaly_score": round(float(score), 4),
        "needs_scaling": bool(needs_scale),
        "verdict": "🚨 ANOMALY" if is_anomaly else "✅ NORMAL",
        # ── Traditional AI STOPS HERE ──────────────────────────────────────
        # It can tell you WHAT happened (anomaly) but NOT WHY or HOW to fix it
        "traditional_ai_limit": (
            "Traditional AI gives a label & score only. "
            "It cannot explain the root cause or generate a fix."
        ),
    }

# ── 4. Main ──────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import os, requests

    csv_path = os.path.join(os.path.dirname(__file__), "../demo_data/metrics_history.csv")
    X = load_history(csv_path)
    model, scaler = train(X)
    print("✅ Isolation Forest trained on", len(X), "historical samples\n")

    # Fetch live metrics from the running app (or use a hardcoded anomaly sample)
    app_url = os.environ.get("APP_URL", "http://localhost:8080/metrics")
    try:
        resp = requests.get(app_url, timeout=3)
        sample = resp.json()
        print(f"📊 Live metrics from {app_url}:")
    except Exception:
        # Fallback: inject a known anomaly for demo purposes
        sample = {
            "cpu_percent": 96.5,
            "mem_mb": 1010.0,
            "latency_ms": 1850.0,
            "error_rate_percent": 27.0,
        }
        print("⚠️  App not reachable — using injected anomaly sample:")

    print(json.dumps({k: sample[k] for k in FEATURES}, indent=2))
    print()

    result = predict(model, scaler, sample)
    print("─" * 55)
    print(f"  Verdict        : {result['verdict']}")
    print(f"  Anomaly Score  : {result['anomaly_score']}  (lower = more anomalous)")
    print(f"  Needs Scaling  : {result['needs_scaling']}")
    print("─" * 55)
    print(f"\n⛔  Traditional AI Limit:\n  {result['traditional_ai_limit']}")
    print("\n👉  Next step → run genai/explain_and_fix.py to see what GenAI adds\n")

    # Write result for the GenAI step to consume
    out_path = os.path.join(os.path.dirname(__file__), "../out/trad_ai_result.json")
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    with open(out_path, "w") as f:
        json.dump({"metrics": {k: sample[k] for k in FEATURES}, **result}, f, indent=2)
    print(f"📁 Result saved → {out_path}")
