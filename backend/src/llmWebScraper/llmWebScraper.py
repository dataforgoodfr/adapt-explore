#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Nov 20 08:40:49 2026

@author: pierre
"""

import argparse
import asyncio
import json
import os
import random
from urllib.parse import urlparse

from crawl4ai import (
    AsyncWebCrawler,
    BrowserConfig,
    CacheMode,
    CrawlerRunConfig,
    LLMConfig,
)
from crawl4ai.content_filter_strategy import PruningContentFilterLXML
from crawl4ai.extraction_strategy import LLMExtractionStrategy
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator
from pydantic import ValidationError
from schema import FicheInitiative


def load_urls(file_path: str) -> list[str]:
    """Lit les URLs depuis un fichier texte en ignorant les lignes vides et commentaires."""
    with open(file_path, "r", encoding="utf-8") as f:
        return [
            line.strip()
            for line in f
            if line.strip() and not line.startswith("#")
        ]


def load_prompt(file_path: str) -> str:
    """Lit le prompt d'extraction depuis un fichier texte."""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Le fichier de prompt est introuvable : {file_path}")
    with open(file_path, "r", encoding="utf-8") as f:
        content = f.read().strip()
    if not content:
        raise ValueError(f"Le fichier de prompt est vide : {file_path}")
    return content


def url_to_filename(url: str) -> str:
    """Transforme l'URL scrappée en nom de fichier JSON valide."""
    parsed = urlparse(url)
    clean_name = f"{parsed.netloc}{parsed.path}".replace("/", "_").strip("_")
    return f"{clean_name[:100]}.json"


async def process_urls(
    urls: list[str],
    model_name: str,
    prompt_text: str,
    output_dir: str,
) -> None:
    """Scrape séquentiellement les URLs et génère les fiches JSON validées."""
    os.makedirs(output_dir, exist_ok=True)

    # 1. Configuration du LLM local via Ollama (ex: qwen3:8b)
    llm_config = LLMConfig(
        provider=f"ollama/{model_name}",
        base_url="http://localhost:11434",
        api_token="no-token",
    )

    # 2. Stratégie d'extraction utilisant le schéma Pydantic de schema.py
    extraction_strategy = LLMExtractionStrategy(
        llm_config=llm_config,
        schema=FicheInitiative.model_json_schema(),
        extraction_type="schema",
        instruction=prompt_text,
        apply_chunking=False,
        input_format="markdown",
        extra_args={
            "temperature": 0.1,
            "num_ctx": 16384,
            "think": False,
        },
    )

    # 3. Configuration du filtre de contenu (nettoyage des menus/footers)
    md_generator = DefaultMarkdownGenerator(
        content_filter=PruningContentFilterLXML(
            threshold=0.45,
            threshold_type="dynamic",
        )
    )

    # 4. Configuration du navigateur et des règles de crawl
    browser_config = BrowserConfig(
        browser_type="chromium",
        headless=True,
        headers={
            "Accept-Language": "fr-FR,fr;q=0.9,en-US;q=0.8,en;q=0.7",
        },
        verbose=False,
    )

    run_config = CrawlerRunConfig(
        extraction_strategy=extraction_strategy,
        cache_mode=CacheMode.BYPASS,
        word_count_threshold=50,
        check_robots_txt=True,
        delay_before_return_html=2.0,
    )

    # 5. Exécution du crawl et sauvegarde des fiches
    async with AsyncWebCrawler(config=browser_config) as crawler:
        for i, url in enumerate(urls):
            filepath = os.path.join(output_dir, url_to_filename(url))

            # Vérification d'existence : ignore si la fiche a déjà été générée
            if os.path.exists(filepath) and os.path.getsize(filepath) > 0:
                print(f"[IGNORÉ] Fiche déjà existante : {filepath}")
                continue

            # Pause anti-blocage aléatoire entre deux requêtes
            #if i > 0:
            #    pause = random.uniform(3.0, 7.0)
            #    print(f"Pause anti-blocage de {pause:.1f}s...")
            #    await asyncio.sleep(pause)

            print(f"Analyse en cours : {url} ...")
            result = await crawler.arun(url=url, config=run_config)

            if not (result.success and result.extracted_content):
                print(f"[ÉCHEC] {result.url} -> {result.error_message}")
                continue

            try:
                data = json.loads(result.extracted_content)

                if isinstance(data, list) and len(data) > 0:
                    data = data[0]

                if not isinstance(data, dict):
                    print(f"[ERREUR FORMAT] Structure inattendue pour {result.url} : {type(data)}")
                    continue

                data.pop("error", None)
                data["lien_ressource"] = result.url

                fiche_validee = FicheInitiative.model_validate(data)

                if fiche_validee.email_createur is None:
                    print(f"[ALERTE] Aucun email contact trouvé pour : {result.url}")

                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(fiche_validee.model_dump_json(indent=2))

                print(f"[OK] Fiche générée : {filepath}")

            except json.JSONDecodeError:
                print(f"[ERREUR JSON] JSON invalide renvoyé pour {result.url}")
            except ValidationError as e:
                print(f"[ERREUR PYDANTIC] Validation échouée pour {result.url} :\n{e}")
            except Exception as e:
                print(f"[ERREUR INATTENDUE] {result.url} -> {e}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Générateur de fiches JSON via Crawl4AI et Ollama"
    )
    parser.add_argument(
        "--urls",
        required=True,
        help="Chemin vers le fichier contenant les URLs",
    )
    parser.add_argument(
        "--model",
        default="qwen3:8b",
        help="Nom du modèle Ollama (défaut : qwen3:8b)",
    )
    parser.add_argument(
        "--prompt",
        default="prompt.txt",
        help="Chemin vers le fichier texte du prompt",
    )
    parser.add_argument(
        "--output",
        default="output",
        help="Dossier de sortie des fichiers JSON",
    )

    args = parser.parse_args()

    url_list = load_urls(args.urls)
    prompt_instruction = load_prompt(args.prompt)

    print(
        f"Traitement de {len(url_list)} URLs | "
        f"Modèle : '{args.model}' | Prompt : '{args.prompt}'"
    )
    asyncio.run(
        process_urls(
            urls=url_list,
            model_name=args.model,
            prompt_text=prompt_instruction,
            output_dir=args.output,
        )
    )