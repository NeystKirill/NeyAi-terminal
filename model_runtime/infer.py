import os
import requests
import yaml
from dotenv import load_dotenv

load_dotenv()

def load_config() -> dict:
    with open("configs/model.yaml", "r") as f:
        return yaml.safe_load(f)

def load_system_prompt(role: str = None) -> str:
    if role:
        roles_path = "configs/roles.yaml"
        if os.path.exists(roles_path):
            with open(roles_path, "r", encoding="utf-8") as f:
                roles = yaml.safe_load(f)
            if role in roles:
                return roles[role]["prompt"].strip()

    prompt_path = "configs/system_prompt.txt"
    if os.path.exists(prompt_path):
        with open(prompt_path, "r", encoding="utf-8") as f:
            return f.read().strip()

    return "Ты — ИИ-ассистент для разработчика. Отвечай чётко и по делу."

def ask(prompt: str, system: str = None, role: str = None) -> str:
    config = load_config()
    provider = config.get("provider", "groq")

    if system is None:
        system = load_system_prompt(role=role)

    if provider == "groq":
        return _ask_groq(prompt, system, config)
    elif provider == "ollama":
        return _ask_ollama(prompt, system, config)
    else:
        raise ValueError(f"Неизвестный провайдер: {provider}. Доступны: groq, ollama")

def _ask_groq(prompt: str, system: str, config: dict) -> str:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY не найден. Добавь его в файл .env")

    response = requests.post(
        "https://api.groq.com/openai/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        },
        json={
            "model": config.get("model", "llama3-70b-8192"),
            "temperature": config.get("temperature", 0.7),
            "max_tokens": config.get("max_tokens", 2048),
            "messages": [
                {"role": "system", "content": system},
                {"role": "user",   "content": prompt}
            ]
        }
    )

    if response.status_code != 200:
        raise Exception(f"Ошибка Groq API [{response.status_code}]: {response.text}")

    return response.json()["choices"][0]["message"]["content"]

def _ask_ollama(prompt: str, system: str, config: dict) -> str:
    try:
        response = requests.post(
            "http://localhost:11434/api/chat",
            json={
                "model": config.get("model", "phi3:mini"),
                "stream": False,
                "messages": [
                    {"role": "system", "content": system},
                    {"role": "user",   "content": prompt}
                ]
            },
            timeout=120
        )
        return response.json()["message"]["content"]
    except requests.exceptions.ConnectionError:
        raise Exception("Ollama не запущен. Выполни: ollama serve")
