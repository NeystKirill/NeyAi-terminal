import argparse

def parse_args():
    parser = argparse.ArgumentParser(
        prog="ai",
        description="Локальный ИИ-ассистент для разработчика",
        formatter_class=argparse.RawTextHelpFormatter,
        epilog=
    )

    parser.add_argument("prompt", nargs="?", help="Вопрос или задача")
    parser.add_argument("--chat", "-c", action="store_true", help="Интерактивный режим чата")
    parser.add_argument("--mode", "-m", choices=["backend", "frontend", "devops", "explainer"], help="Режим работы")
    parser.add_argument("--file", "-f", help="Путь к файлу — добавит содержимое к запросу")
    parser.add_argument("--system", "-s", help="Кастомный системный промпт")
    parser.add_argument("--run", "-r", action="store_true", help="Выполнить команды из ответа (с подтверждением)")

    parser.add_argument(
        "--find", "-F",
        metavar="ОПИСАНИЕ",
        help="Найти файл по описанию. Пример: ai --find 'конфиг nginx'"
    )
    parser.add_argument(
        "--search-dir", "-d",
        metavar="ДИРЕКТОРИЯ",
        default="~",
        help="Папка для поиска (по умолчанию: ~). Используется с --find"
    )
    parser.add_argument(
        "--edit", "-e",
        metavar="ПУТЬ",
        help="Редактировать файл. Обязательно с prompt. Правки — ТОЛЬКО с твоим OK."
    )

    return parser.parse_args()
