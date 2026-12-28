"""
Side-by-Side Comparison: Traditional AI vs GenAI for DevOps
============================================================
Run this after both detect_anomaly.py and explain_and_fix.py to see
the full contrast in a single terminal view.
"""

import os, json

ROOT = os.path.dirname(os.path.abspath(__file__))
TRAD = os.path.join(ROOT, "out/trad_ai_result.json")
YAML = os.path.join(ROOT, "out/genai_k8s_patch.yaml")

W = 55  # column width

def col(text: str, width: int = W) -> str:
    lines = []
    for line in text.splitlines():
        while len(line) > width:
            lines.append(line[:width])
            line = line[width:]
        lines.append(line.ljust(width))
    return lines

def print_row(left: list, right: list):
    for l, r in zip(left, right):
        print(f"│ {l} │ {r} │")

def section(title_l, title_r, body_l, body_r):
    print("├" + "─" * (W + 2) + "┼" + "─" * (W + 2) + "┤")
    print(f"│ {'[TRADITIONAL AI]  ' + title_l:<{W}} │ {'[GenAI]  ' + title_r:<{W}} │")
    print("├" + "─" * (W + 2) + "┼" + "─" * (W + 2) + "┤")
    left_lines  = col(body_l)
    right_lines = col(body_r)
    max_len = max(len(left_lines), len(right_lines))
    left_lines  += [" " * W] * (max_len - len(left_lines))
    right_lines += [" " * W] * (max_len - len(right_lines))
    print_row(left_lines, right_lines)

if __name__ == "__main__":
    if not os.path.exists(TRAD):
        print("❌  Run traditional_ai/detect_anomaly.py first")
        exit(1)

    with open(TRAD) as f:
        t = json.load(f)

    yaml_content = open(YAML).read() if os.path.exists(YAML) else "(run genai/explain_and_fix.py)"

    print("\n" + "╔" + "═" * (W + 2) + "╦" + "═" * (W + 2) + "╗")
    print(f"║ {'TRADITIONAL AI  vs  GenAI  —  DevOps Anomaly Demo':<{(W+2)*2+1}} ║")
    print("╠" + "═" * (W + 2) + "╬" + "═" * (W + 2) + "╣")

    section(
        "Approach", "Approach",
        "Trained ML model (Isolation Forest)\n"
        "Learns patterns from historical data.\n"
        "Deterministic, fast, no API needed.",
        "Large Language Model (GPT-4o-mini)\n"
        "Understands context & generates text.\n"
        "Conversational, creative, generative.",
    )

    section(
        "Output", "Output",
        f"Verdict : {t['verdict']}\n"
        f"Score   : {t['anomaly_score']}\n"
        f"Scale?  : {t['needs_scaling']}",
        "Plain-English explanation +\n"
        "Runbook action +\n"
        "Ready-to-apply K8s YAML",
    )

    section(
        "Strengths", "Strengths",
        "✅ Fast & cheap (no API call)\n"
        "✅ Works offline\n"
        "✅ Consistent / reproducible\n"
        "✅ Great for numeric pattern detection",
        "✅ Explains WHY (root cause)\n"
        "✅ Generates artifacts (YAML, docs)\n"
        "✅ Handles novel/unseen scenarios\n"
        "✅ Conversational follow-up",
    )

    section(
        "Limitations", "Limitations",
        "❌ Label only — no explanation\n"
        "❌ Cannot generate YAML or docs\n"
        "❌ Needs retraining for new patterns\n"
        "❌ No natural language interface",
        "❌ Needs API key / internet\n"
        "❌ Non-deterministic (may vary)\n"
        "❌ Hallucination risk — review output\n"
        "❌ Slower & costs money per call",
    )

    section(
        "Best used for", "Best used for",
        "Real-time alerting pipelines,\n"
        "CI/CD quality gates,\n"
        "High-volume metric scoring",
        "Incident explanation & runbooks,\n"
        "Config/manifest generation,\n"
        "On-call assistant chatbots",
    )

    print("╚" + "═" * (W + 2) + "╩" + "═" * (W + 2) + "╝")
    print()
    print("💡  The sweet spot: chain them together!")
    print("    Traditional AI detects → GenAI explains & fixes → Human approves\n")
