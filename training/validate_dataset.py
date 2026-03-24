import json
import os

def validate(path: str):
    if not os.path.exists(path):
        print(f"❌ Файл не найден: {path}")
        return False

    total = 0
    errors = []
    short_responses = 0

    with open(path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            total += 1
            try:
                item = json.loads(line)
                if "instruction" not in item:
                    errors.append(f"Строка {i}: нет поля 'instruction'")
                if "response" not in item:
                    errors.append(f"Строка {i}: нет поля 'response'")
                elif len(item["response"]) < 20:
                    short_responses += 1
            except json.JSONDecodeError:
                errors.append(f"Строка {i}: невалидный JSON")

    print(f"📊 Всего примеров: {total}")

    if errors:
        print(f"❌ Найдено ошибок: {len(errors)}")
        for e in errors[:10]:
            print(f"   {e}")
    else:
        print("✅ Ошибок не найдено")

    if short_responses:
        print(f"⚠️  Коротких ответов (< 20 символов): {short_responses}")

    return len(errors) == 0

if __name__ == "__main__":
    validate("datasets/raw/dataset.jsonl")
