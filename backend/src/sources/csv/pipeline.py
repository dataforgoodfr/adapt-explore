import uuid
from datetime import UTC, datetime

from common.raw_store import upload_manifest, upload_raw_batch

from .driver import CsvDriver


def run(url: str):
    config = {"url": url, "source": "CSV"}

    # Instanciation du Driver CSV de /csv/driver.py
    driver = CsvDriver()

    # Avertissement seulement : un HEAD refusé ne doit pas bloquer l'import
    if not driver.healthcheck(config):
        print("Attention : la source ne répond pas au healthcheck")

    # Vérification de la présence de l'URL
    driver.validate_config(config)

    # Création des variables nécessaires à la future clé du versement dans S3
    run_id = str(uuid.uuid4()) # ex: f47ac10b-58cc-4372-a567-01dcbd305780
    started_at = datetime.now(UTC).strftime("%Y-%m-%dT%H%M%SZ")

    # Pour le manifeste
    uploaded_keys = []

    # Versement des batch (lot) (CSV dans notre cas, pouvant être divisé en plusieurs partie/lot)
    for batch in driver.fetch(config):
        key = upload_raw_batch(batch, run_id, started_at)
        # Pour le manifeste
        uploaded_keys.append(key)

    # Création du manifeste qui sert à manifester la réussite du versement
    upload_manifest(config["source"], started_at, run_id, uploaded_keys, url)
    
    print("Fait ! Les données sont dans le S3.")
