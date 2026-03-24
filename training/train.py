import yaml
import os

def train():

    from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from datasets import load_dataset
    from trl import SFTTrainer
    import torch

    with open("configs/train.yaml", "r") as f:
        config = yaml.safe_load(f)

    base_model = config["base_model"]
    output_dir = config["output_dir"]
    lora_cfg = config["lora"]
    train_cfg = config["training"]

    print(f"📦 Загружаем базовую модель: {base_model}")

    from transformers import BitsAndBytesConfig
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_quant_type="nf4",
        bnb_4bit_compute_dtype=torch.float16
    )

    model = AutoModelForCausalLM.from_pretrained(
        base_model,
        quantization_config=bnb_config,
        device_map="auto"
    )
    tokenizer = AutoTokenizer.from_pretrained(base_model)
    tokenizer.pad_token = tokenizer.eos_token

    model = prepare_model_for_kbit_training(model)

    lora_config = LoraConfig(
        r=lora_cfg["r"],
        lora_alpha=lora_cfg["alpha"],
        target_modules=lora_cfg["target_modules"],
        lora_dropout=lora_cfg["dropout"],
        bias="none",
        task_type="CAUSAL_LM"
    )
    model = get_peft_model(model, lora_config)

    print(f"📂 Загружаем датасет...")
    dataset = load_dataset("json", data_files="datasets/processed/dataset.jsonl", split="train")

    training_args = TrainingArguments(
        output_dir=output_dir,
        num_train_epochs=train_cfg["epochs"],
        per_device_train_batch_size=train_cfg["batch_size"],
        learning_rate=train_cfg["learning_rate"],
        logging_steps=10,
        save_strategy="epoch",
        fp16=True
    )

    trainer = SFTTrainer(
        model=model,
        args=training_args,
        train_dataset=dataset,
        dataset_text_field="text",
        max_seq_length=train_cfg["max_seq_length"]
    )

    print("🚀 Начинаем обучение...")
    trainer.train()

    print(f"💾 Сохраняем адаптер в {output_dir}...")
    trainer.save_model(output_dir)
    tokenizer.save_pretrained(output_dir)

    print("✅ Обучение завершено!")

if __name__ == "__main__":
    train()
