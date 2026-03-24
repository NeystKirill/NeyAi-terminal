#!/bin/bash
cd "$(dirname "$0")/.."
source venv/bin/activate

echo "📊 Валидируем датасет..."
python training/validate_dataset.py

echo "🔄 Подготавливаем данные..."
python training/prepare_dataset.py

echo "🚀 Запускаем обучение..."
python training/train.py
