"""
Don't know if really needed
"""
from urllib.parse import urlparse

DEFAULT_START_URL = "https://www.adaptaville.fr/carte"

def validate_config(config: dict) -> None:

    if not isinstance(config, dict):
        raise TypeError("Configuration must be a dictionary.")

    url = config.get("start_url", DEFAULT_START_URL)
    parsed = urlparse(url)

    if parsed.scheme not in {"http", "https"}:
        raise ValueError(f"Invalid URL scheme: {url}")

    hostname = parsed.hostname or ""
    if not (hostname == "adaptaville.fr" or hostname.endswith(".adaptaville.fr")):
        raise ValueError(f"URL is not an Adaptaville domain: {url}")

    batch_size = config.get("batch_size", 50)

    if (not isinstance(batch_size, int) or isinstance(batch_size, bool) or batch_size <= 0):
        raise ValueError("batch_size must be a positive integer.")


def validate_raw_record(record: dict) -> None:

    required_fields = {
        "source",
        "url",
        "scraping_status",
        "scraping_error",
        "markers",
    }

    missing = required_fields - record.keys()
    if missing:
        raise ValueError(f"Missing fields in raw record: {missing}")

    if record["scraping_status"] not in {"success", "failed"}:
        raise ValueError("Invalid scraping_status.")