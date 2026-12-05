import logging
import re
import time
from urllib.parse import urljoin, urlparse
import httpx

from common.logger import configure_root_logger
from common.raw_store import create_s3_client, save_raw_data

# =====================================================================
# CONFIGURATION
# =====================================================================
URL_CARTE = "https://www.adaptaville.fr/carte"
USER_AGENT = "robotD4G"
REGEX = r'marker\.bindPopup\(\s*["\']<a[^>]+href=\\?["\']([^"\'\\]+)'
PREFIXE_S3 = "adaptaville"  # Sous-dossier virtuel dans le bucket S3 'raw'
DELAI_ENTRE_REQUETES = 0.5  # Pause en secondes pour ménager le serveur cible

logger = logging.getLogger(__name__)


# =====================================================================
# Extraire toutes les URLS avec la variable REGEX de config depuis la carte
# =====================================================================
def urls_extracteur(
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
def clean_name(url: str) -> str:
    """Transforme une URL en un nom de fichier .html valide sans 'www.' ni points intermédiaires."""
    parsed = urlparse(url)
    domaine = re.sub(r"^www\.", "", parsed.netloc, flags=re.IGNORECASE)

    nom_brut = f"{domaine}{parsed.path}".strip("/")
    nom_propre = re.sub(r'[\\/*?:"<>|/.]', "_", nom_brut)

    return f"{nom_propre}.html"


# =====================================================================
# Charger une url et retourne le contenu html si la requete réussit
# =====================================================================
def load_html(client: httpx.Client, url: str) -> str | None:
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
# Sauvegarder une liste d'urls dans S3
# =====================================================================
def archiver_liste_urls(
    client_http: httpx.Client,
    client_s3,
    urls: list[str],
    prefixe_s3: str,
    delai_secondes: float = 0.5,
):
    """Télécharge et archive une liste complète de pages HTML dans S3."""
    total = len(urls)
    succes = 0
    echecs = 0

    logger.info(
        f"Démarrage de l'archivage S3 de {total} pages vers le préfixe '{prefixe_s3}'."
    )

    for index, url in enumerate(urls, start=1):
        html = load_html(client_http, url)

        if html:
            cle_objet = f"{prefixe_s3.strip('/')}/{clean_name(url)}"
            uri_s3 = save_raw_data(
                donnee=html,
                cle_objet=cle_objet,
                client_s3=client_s3,
            )

            if uri_s3:
                succes += 1
                logger.info(f"[{index}/{total}] OK -> {uri_s3}")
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
# EXÉCUTION PRINCIPALE, extraction et sauvegarde de toutes les initiatives répertoriées sur adaptaville.fr
# =====================================================================
if __name__ == "__main__":
    configure_root_logger()
    headers = {"User-Agent": USER_AGENT}

    try:
        client_s3 = create_s3_client()

        with httpx.Client(
            headers=headers, timeout=15.0, follow_redirects=True
        ) as client_http:
            listeUrls = urls_extracteur(
                client=client_http, url=URL_CARTE, motif_regex=REGEX
            )

            if listeUrls:
                archiver_liste_urls(
                    client_http=client_http,
                    client_s3=client_s3,
                    urls=listeUrls,
                    prefixe_s3=PREFIXE_S3,
                    delai_secondes=DELAI_ENTRE_REQUETES,
                )
            else:
                logger.warning(
                    "Aucune URL extraite de la carte. Fin du script."
                )

    except Exception:
        logger.exception("Arrêt critique inattendu du script.")