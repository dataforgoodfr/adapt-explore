

REGEX = r'marker\.bindPopup\(\s*["\']<a[^>]+href=\\?["\']([^"\'\\]+)'
FICHIER_SORTIE = "adaptaville_raw.json"


# Défintion des balises permettant la sélection des champs d'intéret à enregistrer
balisesAdaptaville = {
    "resume": {
        "css": "#court-descriptif",
        "mode": "bloc_texte",       
    },
    "titre": {
        "css": "#title",
        "mode": "texte",
    },
    "typeAleas": {
        "css": "div.prm.pbt",
        "mode": "liste",
    },
    "typeAction": {
        "css": "#action-ecologique a",
        "mode": "liste",
    },
    "adresse": {
        "css": "#adresse a",
        "mode": "texte",
    },
    "enjeuxAdaptation": {
        "css": "#texte-enjeux",
        "mode": "bloc_texte",
    },
    "pointsForts": {
        "css": "#texte-points-forts",
        "mode": "bloc_texte",
    },
    "texteDescription": {
        "css": "#texte-description",
        "mode": "bloc-texte",
    },
}

# =====================================================================
# DRIVER DE PARSING (BEAUTIFULSOUP) pour une url selon les balises
# =====================================================================
def parser(html: str, url: str, config_selecteurs: dict = balisesAdaptaville) -> dict:
    """Parcourt automatiquement la configuration des balises de sélection et extrait les données."""
    soup = BeautifulSoup(html, "html.parser")

    resultat = {
        "source_url": url,
        "scraped_at": datetime.now(timezone.utc).isoformat(),
    }

    for nom_champ, regle in config_selecteurs.items():
        selecteur = regle["css"]
        mode = regle.get("mode", "texte")

        if mode == "liste":
            elements = soup.select(selecteur)
            resultat[nom_champ] = [el.get_text(strip=True) for el in elements if el.get_text(strip=True)]

        else:
            element = soup.select_one(selecteur)
            if not element:
                resultat[nom_champ] = None
            elif mode == "texte":
                resultat[nom_champ] = element.get_text(strip=True)
            elif mode == "bloc_texte":
                resultat[nom_champ] = element.get_text(separator="\n", strip=True)
            elif mode == "lien":
                resultat[nom_champ] = element.get("href")

    return resultat

def urlToJson(client: httpx.Client, url_cible: str) -> dict:
    """Télécharge une page initiative et applique le driver."""
    reponse = client.get(url_cible)
    reponse.raise_for_status()
    return parser(html=reponse.text, url=url_cible)


# =====================================================================
# EXÉCUTION GLOBALE sur toutes les Urls ET EXPORT du fichier JSON
# =====================================================================
def main():
    headers = {"User-Agent": USER_AGENT}
    resultats = []
    erreurs = []

    # Réutiliser un seul client HTTP accélère fortement les requêtes (Keep-Alive)
    with httpx.Client(headers=headers, follow_redirects=True, timeout=15.0) as client:
        urls_liste = urlExtractorHttpx(client, URL_CARTE, REGEX)
        total = len(urls_liste)

        for index, url in enumerate(urls_liste, start=1):
            print(f"[{index}/{total}] Traitement : {url}")
            try:
                donnees = urlToJson(client, url)
                resultats.append(donnees)
            except httpx.HTTPError as e:
                print(f"   ⚠️ Erreur HTTP sur {url} : {e}")
                erreurs.append({"url": url, "erreur": str(e)})
            except Exception as e:
                print(f"   ⚠️ Erreur inattendue sur {url} : {e}")
                erreurs.append({"url": url, "erreur": str(e)})

            time.sleep(DELAI_ENTRE_REQUETES)

    # Structure finale enveloppée avec des métadonnées utiles pour le pipeline S3
    payload_s3 = {
        "source": "adaptaville.fr",
        "extracted_at": datetime.now(timezone.utc).isoformat(),
        "total_extracted": len(resultats),
        "total_errors": len(erreurs),
        "items": resultats,
        "errors": erreurs,
    }

    # Écriture du JSON (ensure_ascii=False conserve les accents français lisibles)
    with open(FICHIER_SORTIE, "w", encoding="utf-8") as f:
        json.dump(payload_s3, f, ensure_ascii=False, indent=2)

    print(f"\n✅ Terminé : {len(resultats)} fiches enregistrées dans '{FICHIER_SORTIE}'.")
    if erreurs:
        print(f"⚠️ {len(erreurs)} URL(s) en erreur (listées dans la clé 'errors' du JSON).")