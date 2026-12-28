# 🦙 Local LLM Demo — Ollama + Python

Run a large language model **100% locally** — no API key, no cloud, no cost.

---

## Prerequisites

| Tool   | Install |
|--------|---------|
| Ollama | https://ollama.com/download |
| Python | >= 3.10 |

---

## Setup Ollama

```bash
# Install Ollama
curl -fsSL https://ollama.com/install.sh | sh

#Dependencies 
sudo apt-get install zstd

#run ollama
ollama

#verify it is working - 
curl http://localhost:11434

# Pull a model (one-time download)
ollama pull llama3.2:1b            #lightweight, great for demos

# list models
ollama list
```

## Two major ways to access the local model

### 1. Direct LLM running
```bash 
ollama run llama3.2:1b # Run some sample prompts and verify how it works
```

### 2. API Invoke through Python script
```bash
# Install Python dependencies
pip install -r requirements.txt

# Run the demo
python local_llm_calling.py # uses llama3.3:1b by default
python local_llm_calling.py --model llama3.2:1b  # use a different model
```

---

## Commands inside the chat

| Command  | Action |
|----------|--------|
| `demo`   | Auto-runs 5 DevOps-themed prompts |
| `models` | Lists all locally available models |
| `clear`  | Resets the conversation history |
| `exit`   | Quit |

---

## Try these prompts

```
What is Kubernetes in one paragraph?
Write a Dockerfile for a Python Flask app.
Explain the difference between CMD and ENTRYPOINT in Docker.
What are the top 3 reasons a Kubernetes pod crashes?
```

---

## How it works

```
Your Prompt
    │
    ▼
local_llm_calling.py
    │  (HTTP POST to localhost:11434)
    ▼
Ollama Server  ──►  LLM Model (llama3 / mistral / phi3)
    │
    ▼
Response printed in terminal
```

No data ever leaves your machine. ✅
