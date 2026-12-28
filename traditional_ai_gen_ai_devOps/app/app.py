"""
Shared Flask app — exposes /metrics endpoint.
Both Traditional AI and GenAI demos consume this same app.
"""
import random, time
from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def home():
    return "DevOps AI Demo — visit /metrics"

@app.route("/metrics")
def metrics():
    # Simulate normal metrics; occasionally inject a spike to trigger anomaly
    cpu = round(random.uniform(10, 85), 2)
    mem = round(random.uniform(200, 900), 2)
    latency = round(random.uniform(50, 300), 2)
    error_rate = round(random.uniform(0, 5), 2)

    # 20% chance of anomaly spike
    if random.random() < 0.20:
        cpu = round(random.uniform(90, 99), 2)
        mem = round(random.uniform(950, 1024), 2)
        latency = round(random.uniform(800, 2000), 2)
        error_rate = round(random.uniform(10, 30), 2)

    return jsonify({
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "cpu_percent": cpu,
        "mem_mb": mem,
        "latency_ms": latency,
        "error_rate_percent": error_rate,
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
