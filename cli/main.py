import sys
import os
import subprocess

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from cli.args import parse_args
from cli.chat import run_chat
from cli.finder import find_file
from cli.editor import edit_file
from cli.display import (
    print_response, print_thinking, print_error,
    print_command, print_success, print_warning, ask_confirm, console
)
from model_runtime.infer import ask

def read_file(path: str) -> str:
    if not os.path.exists(path):
        print_error(f"Файл не найден: {path}")
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

def extract_commands(text: str) -> list:
    commands = []
    lines = text.split("\n")
    inside_block = False
    current = []

    for line in lines:
        if line.strip().startswith("```bash") or line.strip() == "```shell":
            inside_block = True
            current = []
        elif line.strip() == "```" and inside_block:
            inside_block = False
            if current:
                commands.append("\n".join(current))
        elif inside_block:
            current.append(line)

    return commands

def run_commands(commands: list):
    if not commands:
        print_warning("Команд для выполнения не найдено в ответе.")
        return

    console.print(f"\n[bold]Найдено команд: {len(commands)}[/bold]\n")

    for i, cmd in enumerate(commands, 1):
        print_command(cmd, i)

        try:
            if ask_confirm("Выполнить?"):
                console.print("\n[bold magenta]▶ Выполняю...[/bold magenta]\n")
                result = subprocess.run(cmd, shell=True, text=True)
                if result.returncode == 0:
                    print_success("Выполнено успешно\n")
                else:
                    print_warning(f"Команда завершилась с кодом {result.returncode}\n")
            else:
                console.print("[dim]⏭ Пропущено[/dim]\n")
        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Отменено.[/dim]")
            break

def main():
    args = parse_args()

    if args.chat:
        run_chat(role=args.mode)
        return

    if args.find:
        find_file(description=args.find, search_dir=args.search_dir)
        return

    if args.edit:
        if not args.prompt:
            print_error("Укажи задачу для редактирования.\nПример: ai --edit app.py 'добавь логирование'")
            sys.exit(1)
        edit_file(file_path=args.edit, task=args.prompt)
        return

    if not args.prompt:
        print_error("Укажи вопрос или используй --chat, --find, --edit.\nПомощь: ai --help")
        sys.exit(1)

    prompt = args.prompt

    if args.file:
        file_content = read_file(args.file)
        filename = os.path.basename(args.file)
        prompt = f"{prompt}\n\nСодержимое файла {filename}:\n```\n{file_content}\n```"

    if hasattr(args, 'run') and args.run:
        prompt += "\n\nДай готовые команды для Ubuntu. Оформи каждую в блок ```bash```."

    try:
        with print_thinking():
            response = ask(
                prompt=prompt,
                system=args.system,
                role=args.mode
            )

        print_response(response, role=args.mode)

        if hasattr(args, 'run') and args.run:
            commands = extract_commands(response)
            run_commands(commands)

    except Exception as e:
        print_error(str(e))
        sys.exit(1)

if __name__ == "__main__":
    main()
