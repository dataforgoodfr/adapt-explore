import os
# Évite la fragmentation mémoire sur les GPU de 12 Go (doit être avant import torch)
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"

import sys
import json
import subprocess
from pathlib import Path
import argparse

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig
from rich.progress import track
from laya_questions import QUESTIONS

SRC_DIR = Path(__file__).resolve().parent
DATA_DIR = SRC_DIR / "data"

FIELDS = {
    "type_initiative": 11,
    "type_porteur_initiative": 12,
    "maturite": 13,
    "domaine": 14,
}

MODEL_ID = "Qwen/Qwen3.5-9B"
MAX_CHARS = 12000  # ~3000 tokens, évite les pics de VRAM sur textes très longs


def run_scraper(spider_name: str) -> None:
    env = os.environ.copy()

    existing_pythonpath = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = (
        str(SRC_DIR)
        + (os.pathsep + existing_pythonpath if existing_pythonpath else "")
    )

    command = [sys.executable, "-m", "scrapy", "crawl", spider_name]

    subprocess.run(
        command,
        cwd=SRC_DIR,
        env=env,
        check=True,
    )


def load_qwen_4bit():
    tokenizer = AutoTokenizer.from_pretrained(MODEL_ID)
    bnb_config = BitsAndBytesConfig(
        load_in_4bit=True,
        bnb_4bit_compute_dtype=torch.float16,
        bnb_4bit_quant_type="nf4",
    )
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_ID,
        quantization_config=bnb_config,
        device_map="auto",
    )
    model.eval()
    return tokenizer, model


def classify_question(tokenizer, model, text: str, question_cfg: dict) -> dict[str, float]:
    criteria_items = list(question_cfg["criteria"].items())
    letters = [chr(65 + i) for i in range(len(criteria_items))]

    options_str = "\n".join(
        f"{letter}: {label} — {desc}"
        for letter, (label, desc) in zip(letters, criteria_items)
    )

    prompt = (
        f"Texte :\n{text[:MAX_CHARS]}\n\n"
        f"Consigne : {question_cfg['instructions']}\n"
        f"Choix possibles :\n{options_str}\n\n"
        f"Réponds uniquement par la lettre correspondante :"
    )

    messages = [{"role": "user", "content": prompt}]
    formatted_prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True,
        enable_thinking=False,
    )

    inputs = tokenizer(formatted_prompt, return_tensors="pt").to(model.device)

    with torch.inference_mode():
        # logits_to_keep=1 empêche le calcul inutile sur tout le prompt
        outputs = model(**inputs, use_cache=False, logits_to_keep=1)
        next_token_logits = outputs.logits[0, -1, :]

    candidate_ids = [
        tokenizer.encode(letter, add_special_tokens=False)[0]
        for letter in letters
    ]
    probs = torch.softmax(next_token_logits[candidate_ids], dim=0).tolist()

    return {
        label: round(prob, 4)
        for (label, _), prob in zip(criteria_items, probs)
    }


def predict_all_questions(tokenizer, model, text: str) -> dict[str, dict[str, float]]:
    results = {
        q_name: classify_question(tokenizer, model, text, q_cfg)
        for q_name, q_cfg in QUESTIONS.items()
    }
    torch.cuda.empty_cache()
    return results


def post_process_all():
    tokenizer, model = load_qwen_4bit()

    json_files = sorted((DATA_DIR / "raw").glob("*.json"))
    output_dir = DATA_DIR / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)

    prediction_cache = {}
    question_keys = list(QUESTIONS.keys())

    for raw_path in json_files:
        with open(raw_path, encoding="utf-8") as f:
            data = json.load(f)

        items = data if isinstance(data, list) else [data]
        valid_items = []

        for item in items:
            text = (item.get("page_text") or "").strip()
            nom = (item.get("nom") or "").strip()

            if not nom or not text:
                continue

            full_text = f"{nom} {text}"
            valid_items.append((item, nom, full_text))

        file_processed_items = []
        for item, nom, full_text in track(
            valid_items,
            description=f"Traitement {raw_path.name}",
        ):
            if nom not in prediction_cache:
                prediction_cache[nom] = predict_all_questions(tokenizer, model, full_text)

            answers = prediction_cache[nom]

            # 1. Aléas (11 premières questions)
            aleas_laya = []
            aleas_probas = {}

            for label in question_keys[:11]:
                probabilities = answers.get(label, {})
                probability_yes = probabilities.get("A", 0.0)
                aleas_probas[label] = probabilities

                if probability_yes > 0.5:
                    aleas_laya.append(label)

            item["aleas_laya"] = aleas_laya or ["abstain"]
            item["aleas_proba_laya"] = aleas_probas

            # 2. Autres classifications
            for field in FIELDS:
                probabilities = answers.get(field, {})

                if not probabilities:
                    item[f"{field}_laya"] = "abstain"
                    item[f"{field}_proba_laya"] = None
                    continue

                ranking = sorted(
                    probabilities.items(),
                    key=lambda x: x[1],
                    reverse=True,
                )

                item[f"{field}_laya"] = ranking[0][0]
                item[f"{field}_proba_laya"] = dict(ranking)

            file_processed_items.append(item)

        output_path = output_dir / f"{raw_path.stem}.json"
        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(
                file_processed_items,
                f,
                ensure_ascii=False,
                indent=2,
            )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("spider")
    args = parser.parse_args()

#    run_scraper(args.spider)
    post_process_all()