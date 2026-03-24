# my-terminal-ai

Персональный ИИ-ассистент для разработчика в терминале Ubuntu.

## Быстрый старт

### 1. Клонируй или скопируй проект
```bash
cd ~/my-terminal-ai
```

### 2. Получи бесплатный API ключ
Зарегистрируйся на https://console.groq.com → API Keys → Create API Key

### 3. Запусти установку
```bash
chmod +x scripts/install.sh
bash scripts/install.sh
```

### 4. Добавь ключ в .env
```bash
nano .env
# GROQ_API_KEY=твой_ключ_сюда
```

### 5. Перезапусти терминал и используй
```bash
  source ~/.bashrc
ai "объясни что такое Docker"
```

---

## Использование

### Одиночный запрос
```bash
ai "объясни JWT"
ai "как посмотреть запущенные процессы в Linux"
```

### Интерактивный чат (с памятью)
```bash
ai --chat
ai -c
```
Команды внутри чата:
- `clear` — очистить историю
- `history` — показать историю
- `exit` — выйти

### Режимы работы
```bash
ai --mode backend "создай CRUD на FastAPI"
ai --mode frontend "напиши React компонент формы"
ai --mode devops "напиши docker-compose для PostgreSQL и Redis"
ai --mode explainer "объясни как работает TCP/IP"
```

### Анализ файла
```bash
ai --file app.py "объясни этот код"
ai --file docker-compose.yml "что здесь происходит"
```

### Кастомная роль
```bash
ai --system "Ты — эксперт по безопасности" "проверь этот код на уязвимости"
```

---

## Структура проекта

```
my-terminal-ai/
├── cli/
│   ├── main.py          ← точка входа, обрабатывает аргументы
│   ├── chat.py          ← интерактивный режим с историей
│   └── args.py          ← описание аргументов командной строки
│
├── model_runtime/
│   └── infer.py         ← логика запросов к модели (Groq / Ollama)
│
├── training/
│   ├── train.py         ← скрипт дообучения через QLoRA
│   ├── prepare_dataset.py  ← подготовка датасета
│   └── validate_dataset.py ← валидация датасета
│
├── datasets/
│   ├── raw/             ← твои JSONL файлы с примерами
│   └── processed/       ← обработанные данные для обучения
│
├── configs/
│   ├── model.yaml       ← модель, температура, провайдер
│   ├── train.yaml       ← параметры дообучения
│   ├── roles.yaml       ← системные роли (backend/frontend/devops)
│   └── system_prompt.txt ← основной промпт ассистента
│
├── scripts/
│   ├── install.sh       ← установка проекта
│   ├── run.sh           ← запуск без команды ai
│   └── train.sh         ← запуск обучения
│
├── logs/                ← логи (создаются автоматически)
├── outputs/             ← результаты обучения (LoRA адаптер)
├── .env                 ← API ключи (не коммитить в git!)
├── .env.example         ← шаблон .env
└── requirements.txt     ← зависимости
```

---

## Смена провайдера

### Groq (облако, бесплатно)
```yaml
# configs/model.yaml
provider: groq
model: llama3-70b-8192
```

### Ollama (локально)
```bash
# сначала установи ollama и скачай модель
ollama pull phi3:mini
```
```yaml
# configs/model.yaml
provider: ollama
model: phi3:mini
```

---

## Дообучение модели

### 1. Подготовь датасет
Добавь примеры в `datasets/raw/dataset.jsonl` в формате:
```json
{"instruction": "твой вопрос", "response": "правильный ответ"}
```

### 2. Установи зависимости для обучения
```bash
source venv/bin/activate
pip install transformers peft datasets trl bitsandbytes accelerate
```

### 3. Запусти обучение
```bash
bash scripts/train.sh
```

Результат сохранится в `outputs/lora_adapter/`

---

## Добавление новой роли

Открой `configs/roles.yaml` и добавь:
```yaml
security:
  description: "Эксперт по безопасности"
  prompt: |
    Ты — эксперт по кибербезопасности.
    Анализируй код на уязвимости, предлагай исправления.
```

Использование:
```bash
ai --mode security "проверь этот код"
```
