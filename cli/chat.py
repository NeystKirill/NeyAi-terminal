import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from model_runtime.infer import ask, load_system_prompt
from cli.display import (
    console, print_response, print_error,
    print_warning, print_chat_header, print_user_prompt
)

def run_chat(role: str = None):
    system = load_system_prompt(role=role)
    history = []

    print_chat_header(role=role)

    while True:
        try:
            user_input = print_user_prompt().strip()
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Пока![/dim]")
            break

        if not user_input:
            continue

        if user_input.lower() in ("exit", "quit", "выход"):
            console.print("[dim]Пока![/dim]")
            break

        if user_input.lower() in ("clear", "очистить"):
            history = []
            console.print("[dim]История очищена.[/dim]\n")
            continue

        if user_input.lower() in ("history", "история"):
            if not history:
                console.print("[dim]История пуста.[/dim]\n")
            else:
                for i, msg in enumerate(history, 1):
                    who = "[bold green]Ты[/bold green]" if msg["role"] == "user" else "[bold cyan]ИИ[/bold cyan]"
                    console.print(f"{i}. {who}: {msg['content'][:100]}...")
                console.print()
            continue

        history.append({"role": "user", "content": user_input})

        try:
            from rich.spinner import Spinner
            from rich.live import Live
            with Live(Spinner("dots", text="[cyan]Думаю...[/cyan]"), transient=True):
                response = _ask_with_history(system, history)

            print_response(response)
            history.append({"role": "assistant", "content": response})

        except Exception as e:
            print_error(str(e))
            history.pop()

def _ask_with_history(system: str, history: list) -> str:
    import requests
    import yaml
    from dotenv import load_dotenv
    load_dotenv()

    with open("configs/model.yaml", "r") as f:
        config = yaml.safe_load(f)

    provider = config.get("provider", "groq")
    messages = [{"role": "system", "content": system}] + history

    if provider == "groq":
        api_key = os.getenv("GROQ_API_KEY")
        response = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json"
            },
            json={
                "model": config.get("model", "llama-3.3-70b-versatile"),
                "temperature": config.get("temperature", 0.7),
                "max_tokens": config.get("max_tokens", 2048),
                "messages": messages
            }
        )
        if response.status_code != 200:
            raise Exception(f"Ошибка API [{response.status_code}]: {response.text}")
        return response.json()["choices"][0]["message"]["content"]

    elif provider == "ollama":
        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": config.get("model", "phi3:mini"),
                "stream": False,
                "messages": messages
            },
            timeout=120
        )
        return response.json()["message"]["content"]
