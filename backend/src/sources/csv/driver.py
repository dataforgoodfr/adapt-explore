import requests
from datetime import datetime
from typing import Iterator
from common.base import BaseDriver
from common.contracts import RawBatch

class CsvDriver(BaseDriver):
    """Driver pour extraire des données du CSV depuis un URL."""

    def validate_config(self, config: dict) -> None:
        """Vérifie que la configuration contient les champs nécessaires."""
        required_keys = ["url"]
        for key in required_keys:
            if key not in config:
                raise ValueError(f"Il manque la clé: {key}")

    def fetch(self, config: dict, since: str | None = None) -> Iterator[RawBatch]:
        """Récupère le contenu brut du fichier CSV via une requête HTTP."""
        url = config["url"]
        
        # Utilisation d'un timeout pour éviter de rester bloqué sur un serveur lent
        resp = requests.get(url, timeout=30, stream=True)
        
        # Bloque si la réponse est une erreur (4xx ou 5xx)
        resp.raise_for_status()
        
        # On renvoie le contenu brut (bytes) tel quel dans le RawBatch
        yield RawBatch(
            records=resp.raw,
            meta={
                "url": url,
                "source": "CSV",
                "timestamp": datetime.now().isoformat()
            }
        )

    def healthcheck(self, config: dict) -> bool:
        """Vérifie si la source est joignable via une requête HEAD."""
        url = config.get("url")
        if not url:
            return False
            
        try:
            resp = requests.head(url, timeout=10)
            return resp.status_code == 200
        except requests.RequestException:
            return False
