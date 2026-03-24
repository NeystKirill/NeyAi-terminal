import os
import subprocess
from cli.display import console, print_error, print_warning, ask_confirm
from model_runtime.infer import ask

FIND_SYSTEM_PROMPT =

def find_file(description: str, search_dir: str = "~") -> None:
    search_dir = os.path.expanduser(search_dir)

    console.print(f"\n[bold cyan]🔍 Ищу:[/bold cyan] {description}")
    console.print(f"[dim]Директория поиска: {search_dir}[/dim]\n")

    prompt = (
        f"Найди файл: «{description}»\n"
        f"Директория поиска: {search_dir}\n"
        f"Дай ТОЛЬКО команду find, без лишнего текста."
    )

    try:
        find_cmd = ask(prompt=prompt, system=FIND_SYSTEM_PROMPT).strip()
    except Exception as e:
        print_error(f"Ошибка ИИ: {e}")
        return

    find_cmd = find_cmd.replace("```bash", "").replace("```", "").strip()

    console.print(f"[bold]Команда:[/bold] [yellow]{find_cmd}[/yellow]\n")

    try:
        result = subprocess.run(
            find_cmd,
            shell=True,
            text=True,
            capture_output=True,
            timeout=15
        )
        lines = [l for l in result.stdout.strip().split("\n") if l]

        if not lines:
            print_warning("Ничего не найдено. Попробуй уточнить описание или сменить директорию (--search-dir).")
            return

        console.print(f"[bold green]✅ Найдено файлов: {len(lines)}[/bold green]\n")
        for i, path in enumerate(lines, 1):
            console.print(f"  [cyan]{i}.[/cyan] {path}")
        console.print()

    except subprocess.TimeoutExpired:
        print_error("Поиск занял слишком много времени. Укажи более конкретную директорию через --search-dir.")
    except Exception as e:
        print_error(f"Ошибка выполнения поиска: {e}")
