import json
import os

TEMPLATE =

def prepare(input_path: str, output_path: str):
    if not os.path.exists(input_path):
        print(f"❌ Файл не найден: {input_path}")
        return

    examples = []
    errors = 0

    with open(input_path, "r", encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            line = line.strip()
            if not line:
                continue
            try:
                item = json.loads(line)
                if "instruction" not in item or "response" not in item:
                    print(f"⚠️  Строка {i}: нет поля instruction или response — пропускаем")
                    errors += 1
                    continue
                examples.append({
                    "text": TEMPLATE.format(
                        instruction=item["instruction"],
                        response=item["response"]
                    )
                })
            except json.JSONDecodeError:
                print(f"⚠️  Строка {i}: невалидный JSON — пропускаем")
                errors += 1

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        for example in examples:
            f.write(json.dumps(example, ensure_ascii=False) + "\n")

    print(f"✅ Готово: {len(examples)} примеров сохранено в {output_path}")
    if errors:
        print(f"⚠️  Пропущено из-за ошибок: {errors}")

if __name__ == "__main__":
    prepare(
        input_path="datasets/raw/dataset.jsonl",
        output_path="datasets/processed/dataset.jsonl"
    )
