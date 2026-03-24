#!/bin/bash
# Установка проекта — запускается один раз

set -e  # остановить при любой ошибке

echo "🚀 Установка my-terminal-ai..."

# проверяем python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не найден. Установи: sudo apt install python3"
    exit 1
fi

# создаём venv если нет
if [ ! -d "venv" ]; then
    echo "📦 Создаём виртуальное окружение..."
    python3 -m venv venv
fi

# активируем и устанавливаем зависимости
source venv/bin/activate
pip install --upgrade pip
pip install requests pyyaml python-dotenv

# создаём .env если нет
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "⚠️  Создан .env файл. Добавь свой GROQ_API_KEY в файл .env"
fi

# создаём команду ai в PATH
AI_SCRIPT="$HOME/.local/bin/ai"
mkdir -p "$HOME/.local/bin"

cat > "$AI_SCRIPT" << EOF
#!/bin/bash
cd $(pwd)
source venv/bin/activate
python cli/main.py "\$@"
EOF

chmod +x "$AI_SCRIPT"

# добавляем в PATH если нет
if ! echo "$PATH" | grep -q "$HOME/.local/bin"; then
    echo 'export PATH="$HOME/.local/bin:$PATH"' >> ~/.bashrc
    echo "✅ Добавлен $HOME/.local/bin в PATH"
fi

echo ""
echo "✅ Установка завершена!"
echo ""
echo "Перезапусти терминал или выполни: source ~/.bashrc"
echo "Затем используй: ai \"твой вопрос\""
