import logging
from logging.handlers import RotatingFileHandler
import os
import re
import time
from urllib.parse import urljoin, urlparse
import httpx

# =====================================================================
# CONFIGURATION
# =====================================================================
URL_CARTE = "https://www.adaptaville.fr/carte"
USER_AGENT = "robotPierre"
REGEX = r'marker\.bindPopup\(\s*["\']<a[^>]+href=\\?["\']([^"\'\\]+)'
DOSSIER_SORTIE = "outputS3"
DOSSIER_LOGS = "logs"
FICHIER_LOG = "adaptaville_scraper.log"
DELAI_ENTRE_REQUETES = 0.5  # Pause en secondes pour ménager le serveur cible


# =====================================================================
# CONFIGURATION DES LOGS SERVEUR
# =====================================================================
def initialiser_logger() -> logging.Logger:
    """Configure un logger écrivant dans la console et dans un fichier rotatif."""
    os.makedirs(DOSSIER_LOGS, exist_ok=True)
    chemin_log = os.path.join(DOSSIER_LOGS, FICHIER_LOG)

    logger = logging.getLogger("adaptaville")
    logger.setLevel(logging.INFO)

    if logger.hasHandlers():
        return logger

    formatteur = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(funcName)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Fichier rotatif : 5 Mo max par fichier, conserve les 5 derniers
    handler_fichier = RotatingFileHandler(
        chemin_log,
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    handler_fichier.setFormatter(formatteur)
    handler_fichier.setLevel(logging.INFO)

    # Sortie standard (console / journald / cron)
    handler_console = logging.StreamHandler()
    handler_console.setFormatter(formatteur)
    handler_console.setLevel(logging.INFO)

    logger.addHandler(handler_fichier)
    logger.addHandler(handler_console)

    # Masque le bruit des requêtes internes de httpx
    logging.getLogger("httpx").setLevel(logging.WARNING)
    logging.getLogger("httpcore").setLevel(logging.WARNING)

    return logger


logger = initialiser_logger()


# =====================================================================
# Extraire toutes les URLS avec la variable REGEX de config depuis la carte
# =====================================================================
def urlExtractorHttpx(
    client: httpx.Client, url: str, motif_regex: str
) -> list[str]:
    """Télécharge le HTML de la carte et extrait les URLs absolues des fiches."""
    try:
        reponse = client.get(url)
        reponse.raise_for_status()
    except httpx.HTTPStatusError as e:
        logger.error(
            f"Erreur HTTP {e.response.status_code} lors de l'accès à la carte {url}"
        )
        return []
    except httpx.RequestError as e:
        logger.error(
            f"Erreur réseau lors de l'accès à la carte {url} : {e}"
        )
        return []

    liens_bruts = re.findall(motif_regex, reponse.text, re.IGNORECASE)
    urls_propres = sorted({urljoin(url, lien) for lien in liens_bruts})

    logger.info(f"{len(urls_propres)} URLs trouvées sur {url}.")
    return urls_propres


# =====================================================================
# Nettoyer le nom de l'url pour la transformer en nom de fichier
# =====================================================================
def cleanName(url: str) -> str:
    """Transforme une URL en un nom de fichier .html valide sans 'www.' ni points intermédiaires."""
    parsed = urlparse(url)
    domaine = re.sub(r"^www\.", "", parsed.netloc, flags=re.IGNORECASE)

    nom_brut = f"{domaine}{parsed.path}".strip("/")
    nom_propre = re.sub(r'[\\/*?:"<>|/.]', "_", nom_brut)

    return f"{nom_propre}.html"


# =====================================================================
# Charger une url et retourne le contenu html si la requete réussit
# =====================================================================
def loadHtml(client: httpx.Client, url: str) -> str | None:
    """Télécharge et retourne le code HTML brut complet d'une page via le client httpx."""
    try:
        reponse = client.get(url)
        reponse.raise_for_status()
        return reponse.text
    except httpx.HTTPStatusError as e:
        logger.error(f"Erreur HTTP {e.response.status_code} sur {url}")
    except httpx.RequestError as e:
        logger.error(f"Erreur réseau sur {url} : {e}")
    return None


# =====================================================================
# Sauvegarder la page html (nom nettoyé) dans un dossier
# =====================================================================
def saveHtml(html_brut: str, url: str, dossier_sortie: str) -> str | None:
    """Enregistre la page HTML complète sur disque."""
    try:
        os.makedirs(dossier_sortie, exist_ok=True)
        chemin_complet = os.path.join(dossier_sortie, cleanName(url))

        with open(chemin_complet, "w", encoding="utf-8") as fichier:
            fichier.write(html_brut)

        return chemin_complet
    except OSError as e:
        logger.critical(
            f"Impossible d'écrire le fichier pour {url} dans {dossier_sortie} : {e}"
        )
        return None


# =====================================================================
# Sauvegarder une liste d'urls dans un dossier
# =====================================================================
def archiverListeUrls(
    client: httpx.Client,
    urls: list[str],
    dossier_sortie: str,
    delai_secondes: float = 1.5,
):
    """Télécharge et archive une liste complète de pages HTML."""
    total = len(urls)
    succes = 0
    echecs = 0

    logger.info(
        f"Démarrage de l'archivage de {total} pages vers '{dossier_sortie}'."
    )

    for index, url in enumerate(urls, start=1):
        html = loadHtml(client, url)

        if html:
            chemin = saveHtml(html, url, dossier_sortie)
            if chemin:
                succes += 1
                logger.info(f"[{index}/{total}] OK -> {chemin}")
            else:
                echecs += 1
        else:
            echecs += 1
            logger.warning(f"[{index}/{total}] Échec -> {url}")

        if index < total:
            time.sleep(delai_secondes)

    logger.info(
        f"Fin de l'archivage : {succes} succès, {echecs} échecs sur {total} URLs."
    )


# =====================================================================
# EXÉCUTION PRINCIPALE
# =====================================================================
if __name__ == "__main__":
    headers = {"User-Agent": USER_AGENT}

    try:
        with httpx.Client(
            headers=headers, timeout=15.0, follow_redirects=True
        ) as client:
            listeUrls = urlExtractorHttpx(
                client=client, url=URL_CARTE, motif_regex=REGEX
            )

            if listeUrls:
                archiverListeUrls(
                    client=client,
                    urls=listeUrls,
                    dossier_sortie=DOSSIER_SORTIE,
                    delai_secondes=DELAI_ENTRE_REQUETES,
                )
            else:
                logger.warning(
                    "Aucune URL extraite de la carte. Fin du script."
                )

    except Exception:
        logger.exception("Arrêt critique inattendu du script.")