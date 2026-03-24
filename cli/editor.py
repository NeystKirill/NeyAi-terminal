import os
import shutil
import difflib
from cli.display import console, print_error, print_warning, print_success, ask_confirm
from model_runtime.infer import ask

EDIT_SYSTEM_PROMPT =

def edit_file(file_path: str, task: str) -> None:
    file_path = os.path.expanduser(file_path)

    if not os.path.exists(file_path):
        print_error(f"Файл не найден: {file_path}")
        return

    if not os.path.isfile(file_path):
        print_error(f"Это не файл: {file_path}")
        return

    try:
        with open(file_path, "r", encoding="utf-8") as f:
            original_content = f.read()
    except Exception as e:
        print_error(f"Не удалось прочитать файл: {e}")
        return

    filename = os.path.basename(file_path)
    console.print(f"\n[bold cyan]✏️  Редактирую:[/bold cyan] {file_path}")
    console.print(f"[bold]Задача:[/bold] {task}\n")

    prompt = (
        f"Файл: {filename}\n"
        f"Задача: {task}\n\n"
        f"Содержимое файла:\n{original_content}"
    )

    try:
        new_content = ask(prompt=prompt, system=EDIT_SYSTEM_PROMPT).strip()
    except Exception as e:
        print_error(f"Ошибка ИИ: {e}")
        return

    if new_content.startswith("```"):
        lines = new_content.split("\n")
        new_content = "\n".join(lines[1:-1]) if lines[-1].strip() == "```" else "\n".join(lines[1:])

    if new_content == original_content:
        console.print("[dim]ИИ не внёс изменений (файл уже соответствует задаче).[/dim]\n")
        return

    console.print("[bold yellow]📋 Предлагаемые изменения (diff):[/bold yellow]\n")
    diff = list(difflib.unified_diff(
        original_content.splitlines(keepends=True),
        new_content.splitlines(keepends=True),
        fromfile=f"a/{filename}",
        tofile=f"b/{filename}",
        lineterm=""
    ))

    for line in diff:
        if line.startswith("+") and not line.startswith("+++"):
            console.print(f"[green]{line}[/green]", highlight=False)
        elif line.startswith("-") and not line.startswith("---"):
            console.print(f"[red]{line}[/red]", highlight=False)
        elif line.startswith("@@"):
            console.print(f"[cyan]{line}[/cyan]", highlight=False)
        else:
            console.print(line, highlight=False)

    console.print()

    if not ask_confirm("💾 Применить эти изменения?"):
        console.print("[dim]Изменения отменены. Файл не тронут.[/dim]\n")
        return

    backup_path = file_path + ".bak"
    shutil.copy2(file_path, backup_path)
    console.print(f"[dim]Бэкап сохранён: {backup_path}[/dim]")

    try:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(new_content)
        print_success(f"✅ Файл обновлён: {file_path}")
        console.print(f"[dim]Для отката: cp {backup_path} {file_path}[/dim]\n")
    except Exception as e:
        print_error(f"Не удалось записать файл: {e}")

        shutil.copy2(backup_path, file_path)
        print_warning("Файл восстановлен из бэкапа.")
