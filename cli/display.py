from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.spinner import Spinner
from rich.live import Live
from rich.rule import Rule
from rich.theme import Theme
import time

theme = Theme({
    "ai.label":    "bold cyan",
    "ai.prompt":   "bold white",
    "ai.error":    "bold red",
    "ai.success":  "bold green",
    "ai.warning":  "bold yellow",
    "ai.muted":    "dim white",
    "ai.cmd":      "bold magenta",
})

console = Console(theme=theme)

def print_response(text: str, role: str = None):
    label = f"ИИ [{role}]" if role else "ИИ"

    console.print()
    console.print(Panel(
        Markdown(text),
        title=f"[ai.label]{label}[/ai.label]",
        border_style="cyan",
        padding=(1, 2)
    ))
    console.print()

def print_thinking():
    return Live(
        Spinner("dots", text="[ai.muted] Думаю...[/ai.muted]"),
        console=console,
        transient=True
    )

def print_error(message: str):
    console.print(f"\n[ai.error]❌ Ошибка:[/ai.error] {message}\n")

def print_command(cmd: str):
    console.print(Panel(
        f"[ai.cmd]{cmd}[/ai.cmd]",
        title="[ai.warning]Команда[/ai.warning]",
        border_style="yellow",
        padding=(0, 2)
    ))

def print_success(message: str):
    console.print(f"\n[ai.success]✅ {message}[/ai.success]\n")

def print_warning(message: str):
    console.print(f"\n[ai.warning]⚠️  {message}[/ai.warning]\n")

def ask_confirm(question: str) -> bool:
    console.print(f"\n[ai.warning]{question}[/ai.warning] [ai.muted][да/нет][/ai.muted]: ", end="")
    answer = input().strip().lower()
    return answer in ("да", "д", "y", "yes")

def print_divider(title: str = ""):
    console.print(Rule(title, style="dim cyan"))

def print_chat_header(role: str = None):
    role_label = f" · режим [bold]{role}[/bold]" if role else ""
    console.print(Panel(
        f"[ai.label]ИИ-ассистент{role_label}[/ai.label]\n"
        f"[ai.muted]exit — выйти  ·  clear — очистить историю  ·  history — история[/ai.muted]",
        border_style="cyan",
        padding=(0, 2)
    ))
    console.print()

def print_user_prompt(text: str):
    console.print(f"[ai.prompt]Ты:[/ai.prompt] {text}")
