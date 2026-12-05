import logging
from logging.handlers import RotatingFileHandler
from common import settings


def configureRootLogger(nom_fichier: str = "production.log"):
    """Configure les logs (fichier + console) pour tout le projet."""
    settings.LOG_DIR.mkdir(parents=True, exist_ok=True)
    chemin_log = settings.LOG_DIR / nom_fichier

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    if root_logger.hasHandlers():
        return

    formatteur = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    handler_fichier = RotatingFileHandler(
        chemin_log, maxBytes=5 * 1024 * 1024, backupCount=5, encoding="utf-8"
    )
    handler_fichier.setFormatter(formatteur)

    handler_console = logging.StreamHandler()
    handler_console.setFormatter(formatteur)

    root_logger.addHandler(handler_fichier)
    root_logger.addHandler(handler_console)

    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)
    logging.getLogger("botocore").setLevel(logging.WARNING)