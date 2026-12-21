import logging
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[3]
load_dotenv(ROOT / ".env")

# --- Stockage du brut (S3 : RustFS en local, Cellar en production) ---
S3_ENDPOINT_URL = os.getenv("S3_ENDPOINT_URL")
S3_ACCESS_KEY = os.getenv("S3_ACCESS_KEY")
S3_SECRET_KEY = os.getenv("S3_SECRET_KEY")
S3_BUCKET = os.getenv("S3_BUCKET", "raw")

# Variables obligatoires
configs = {
    "S3_ENDPOINT_URL": S3_ENDPOINT_URL,
    "S3_ACCESS_KEY": S3_ACCESS_KEY,
    "S3_SECRET_KEY": S3_SECRET_KEY,
}

logger = logging.getLogger("main_logger")
logger.setLevel(logging.INFO)
console_handler = logging.StreamHandler()

logger.addHandler(console_handler)

formatter = logging.Formatter(
    "{asctime} - {levelname} - {message}",
    style="{",
    datefmt="%Y-%m-%d %H:%M",
)
console_handler.setFormatter(formatter)

for name, value in configs.items():
    if not value:
        raise ValueError(f"Il manque une variable d'environnement: {name}")
