import logging
from logging.handlers import RotatingFileHandler
from common import setting

# Liste centralisée des librairies tierces trop verbeuses en niveau INFO
NOISY_LOGGERS = ("httpx", "httpcore", "botocore", "urllib3")


def configure_root_logger(
    nom_fichier: str = "production.log",
    niveau: int = logging.INFO,
    activer_console: bool = True,
) -> None:
    """Configure les logs (fichier rotatif + console optionnelle) pour tout le projet."""
    setting.LOG_DIR.mkdir(parents=True, exist_ok=True)
    chemin_log = setting.LOG_DIR / nom_fichier

    formatteur = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    handlers: list[logging.Handler] = []

    # 1. Sortie fichier avec rotation (5 Mo max par fichier, 5 archives conservées)
    handler_fichier = RotatingFileHandler(
        chemin_log,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    handler_fichier.setFormatter(formatteur)
    handlers.append(handler_fichier)

    # 2. Sortie console (désactivable en production pure / tâche de fond)
    if activer_console:
        handler_console = logging.StreamHandler()
        handler_console.setFormatter(formatteur)
        handlers.append(handler_console)

    # force=True écrase tout handler parasite ajouté avant l'appel de cette fonction
    logging.basicConfig(
        level=niveau,
        handlers=handlers,
        force=True,
    )

    # Réduction du bruit des dépendances externes
    for logger_name in NOISY_LOGGERS:
        logging.getLogger(logger_name).setLevel(logging.WARNING)