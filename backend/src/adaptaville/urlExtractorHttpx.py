import re
from urllib.parse import urljoin
import httpx

def urlExtractorHttpx(url: str, motif_regex: str) -> list[str]:
    """Télécharge le HTML d'une page et extrait les URLs absolues correspondant au motif regex."""
    headers = {"User-Agent": USER_AGENT}
    
    # follow_redirects=True gère automatiquement d'éventuelles redirections HTTP (301/302)
    reponse = httpx.get(url, headers=headers, follow_redirects=True, timeout=15.0)
    reponse.raise_for_status()  # Lève une exception si le code HTTP est une erreur (404, 500...)

    liens_bruts = re.findall(motif_regex, reponse.text, re.IGNORECASE)
    urls_propres = sorted({urljoin(url, lien) for lien in liens_bruts})
    
    print(f"{len(urls_propres)} URLs trouvées sur {url}.")
    return urls_propres