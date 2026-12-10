import os
import sys
import json
import subprocess
from pathlib import Path
import argparse

import laya
from laya_questions import QUESTIONS
from rich.progress import track

SRC_DIR = Path(__file__).resolve().parent
DATA_DIR = SRC_DIR / "data"

FIELDS = {
    "type_initiative": 11,
    "type_porteur_initiative": 12,
    "maturite": 13,
    "domaine": 14,
}

BATCH_SIZE = 2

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


def post_process_all():

    agent = laya.Agent("convaiinnovations/laya-multilingual")  

    json_files = sorted((DATA_DIR / "raw").glob("*.json"))
    output_dir = DATA_DIR / "processed"
    output_dir.mkdir(parents=True, exist_ok=True)

    # Shared cache
    prediction_cache = {}
    for raw_path in json_files:
        with open(raw_path, encoding="utf-8") as f:
            data = json.load(f)

        items = data if isinstance(data, list) else [data]

        # Collect unique initiatives requiring inference
        valid_items = []
        new_items = {}

        for item in items:
            text = (item.get("page_text")).strip()
            nom = (item.get("nom")).strip()

            text = nom + " " + text
            if not nom or not text:
                continue

            valid_items.append((item, nom))

            # One prediction per unique nom across all files
            if nom not in prediction_cache and nom not in new_items:
                new_items[nom] = text


        # Batch inference
        if new_items:
            new_noms = list(new_items.keys())

            states = [
                {"body": new_items[nom]}
                for nom in new_noms
            ][:2] # Remove this

            batch_results = agent.predict_batch(
                states,
                QUESTIONS,
                batch_size=BATCH_SIZE,
            )

            prediction_cache.update(zip(new_noms, batch_results))

        # Post process 
        file_processed_items = []
        for item, nom in valid_items[:2]:
            result = prediction_cache[nom]
            answers = result["answers"]
            answer_items = list(answers.items())
    
            aleas_laya = []
            proba = []

            # Aleas classification
            for label, answer in answer_items[:11]:
                probabilities = answer.get("probabilities", {})

                # A = YES, B = NO
                probability_yes = probabilities.get("A", 0.0)

                if probability_yes > 0.5: # Ensure this > 70%
                    aleas_laya.append(label)
                    proba.append(probability_yes)

            item["aleas_laya"] = aleas_laya or ["abstain"]
            item["aleas_proba_laya"] = proba or [None]

            # Autre classification
            for field, index in FIELDS.items():
                                
                answer = answer_items[index][1]
                probabilities = answer.get("probabilities", {})

                if not probabilities:
                    item[f"{field}_laya"] = "abstain"
                    item[f"{field}_proba_laya"] = None
                    continue

                # Rank results
                ranking = sorted(
                    probabilities.items(),
                    key=lambda x: x[1],
                    reverse=True,
                )

                predicted_label, confidence = ranking[0]

                item[f"{field}_laya"] = predicted_label
                item[f"{field}_proba_laya"] = confidence

            file_processed_items.append(item)

        # Save processed file
        output_path = output_dir / f"{raw_path.stem}.json"

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(
                file_processed_items,
                f,
                ensure_ascii=False,
                indent=2
            )

if __name__ == "__main__":
    
    parser = argparse.ArgumentParser()
    parser.add_argument("spider")
    args = parser.parse_args()

    run_scraper(args.spider)
    #processed_items = post_process_all()