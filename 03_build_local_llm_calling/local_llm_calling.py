#!/usr/bin/env python3
"""
local_llm_calling.py — Chat with a locally running LLM via Ollama
Usage: python local_llm_calling.py [--model MODEL]
"""

import argparse
import sys
import ollama
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt
from rich.markdown import Markdown
from rich import print as rprint

console = Console()

SYSTEM_PROMPT = (
    "You are a senior DevOps engineer assistant. "
    "Be concise, practical, and use examples where helpful."
)

DEMO_PROMPTS = [
    "What is Kubernetes in one paragraph?",
    "Write a Dockerfile for a Python Flask app.",
    "Explain the difference between CMD and ENTRYPOINT in Docker.",
    "What are the top 3 reasons a Kubernetes pod crashes?",
]


def check_ollama_running() -> bool:
    try:
        ollama.list()
        return True
    except Exception:
        return False


def list_local_models() -> list[str]:
    models = ollama.list().get("models", [])
    return [m["name"] for m in models]


def chat(model: str, history: list[dict], user_msg: str) -> str:
    history.append({"role": "user", "content": user_msg})
    response = ollama.chat(model=model, messages=history)
    reply = response["message"]["content"]
    history.append({"role": "assistant", "content": reply})
    return reply


def print_banner(model: str) -> None:
    console.print(Panel.fit(
        f"[bold cyan]🦙 Local LLM Demo — Ollama[/bold cyan]\n"
        f"[green]Model :[/green] {model}\n"
        f"[green]Host  :[/green] http://localhost:11434\n\n"
        f"[yellow]Type your prompt and press Enter.[/yellow]\n"
        f"[yellow]Commands: 'demo' | 'models' | 'clear' | 'exit'[/yellow]",
        title="Running 100% Locally — No Cloud, No API Key",
        border_style="cyan",
    ))


def run_demo_prompts(model: str) -> None:
    console.print("\n[bold yellow]▶ Running demo prompts...[/bold yellow]\n")
    history = [{"role": "system", "content": SYSTEM_PROMPT}]
    for prompt in DEMO_PROMPTS:
        console.print(f"[bold green]You ▶[/bold green] {prompt}")
        reply = chat(model, history, prompt)
        console.print(Panel(Markdown(reply), border_style="blue", title="LLM ▶"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Chat with a local LLM via Ollama")
    parser.add_argument("--model", default="llama3.2:1b", help="Ollama model name (default: llama3.2:1b)")
    args = parser.parse_args()

    # ── Pre-flight checks ──────────────────────────────────────────────────────
    if not check_ollama_running():
        console.print("[bold red]✗ Ollama is not running.[/bold red]")
        console.print("  Start it with: [cyan]ollama serve[/cyan]")
        sys.exit(1)

    available = list_local_models()
    if not available:
        console.print("[bold red]✗ No models found locally.[/bold red]")
        console.print(f"  Pull one with: [cyan]ollama pull {args.model}[/cyan]")
        sys.exit(1)

    if args.model not in available:
        console.print(f"[yellow]⚠ Model '{args.model}' not found locally.[/yellow]")
        console.print(f"  Available: {', '.join(available)}")
        args.model = available[0]
        console.print(f"  Using: [green]{args.model}[/green]\n")

    print_banner(args.model)

    # ── Chat loop ──────────────────────────────────────────────────────────────
    history = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
        try:
            user_input = Prompt.ask("\n[bold green]You ▶[/bold green]").strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[cyan]Goodbye![/cyan]")
            break

        if not user_input:
            continue

        match user_input.lower():
            case "exit" | "quit":
                console.print("[cyan]Goodbye![/cyan]")
                break
            case "demo":
                run_demo_prompts(args.model)
                history = [{"role": "system", "content": SYSTEM_PROMPT}]  # reset after demo
            case "models":
                console.print(f"[green]Available models:[/green] {', '.join(available)}")
            case "clear":
                history = [{"role": "system", "content": SYSTEM_PROMPT}]
                console.print("[yellow]Chat history cleared.[/yellow]")
            case _:
                with console.status("[cyan]Thinking...[/cyan]", spinner="dots"):
                    reply = chat(args.model, history, user_input)
                console.print(Panel(Markdown(reply), border_style="blue", title="LLM ▶"))


if __name__ == "__main__":
    main()

