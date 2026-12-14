import html
import re
import logging

from adapt_spider.processors.base import BaseProcessor
from adapt_spider.items.initiative import (
    LocalisationGenerale,
    LocalisationPrecise,
)

logger = logging.getLogger(__name__)

REGIONS_FR = {
    "auvergne-rhône-alpes", "bourgogne-franche-comté", "bretagne",
    "centre-val de loire", "corse", "grand est", "hauts-de-france",
    "île-de-france", "normandie", "nouvelle-aquitaine", "occitanie",
    "pays de la loire", "provence-alpes-cote d'azur",
    "provence-alpes-côte d'azur", "guadeloupe", "martinique",
    "guyane", "la réunion", "mayotte",
}

EPCI_KEYWORDS = (
    "plaine commune", "grand paris", "métropole", "communauté de communes",
    "communauté d'agglomération", "communauté urbaine", "eptb",
)

ZONE_KEYWORDS = ("bassin ", "parc naturel", "massif ", "vallée ")


class AdaptavilleProcessor(BaseProcessor):

    def __init__(self, logger=None):
        self.logger = logger or logging.getLogger(__name__)

    def extract(self, tree):
        
        # Type de projet (mapping translation)
        type_initiative =  tree.xpath("//p[contains(normalize-space(.), \"Type(s) d'action(s)\")]/following-sibling::div//a/text()")
        type_initiative = [initiative.strip() for initiative in type_initiative if initiative.strip()]

        # Description (Traitement de text)
        description_elements = tree.xpath('//*[@id="texte-description"]')
        description =  (
                    " ".join(description_elements[0].text_content().split())
                    if description_elements
                    else None
                    )

        # URL (en dehors de site vitrine)
        articles = tree.xpath('//section[.//h3[contains(., "Contact(s)")]]//ul[@id="contacts"]/li/article')
        urls = [
            url
            for article in articles
            for url in article.xpath('.//a[starts-with(@href, "https://")]/@href')
        ]

        # Image URL
        image_url = tree.xpath("//img[contains(@class, 'w100')]/@src")
        image_url = image_url[0] if image_url else None

        # Porteurs (JEV)
        porteur_elements = tree.xpath(
            '//*[contains(translate(normalize-space(.), '
            '"PORTEUR", "porteur"), "porteur")]'
        )

        type_porteur_initiative = None

        for element in porteur_elements:
            if element.tag in ("b", "strong"):
                type_porteur_initiative = element.getparent().text_content().strip()
                type_porteur_initiative = re.sub(
                        r"^Porteur(?:·se)? de projet\s*:\s*",
                        "",
                        type_porteur_initiative,
                        flags=re.IGNORECASE
                    ).strip()
                break

        # Aleas
        aleas = tree.xpath("//a//div[contains(@class, 'prm')]/text()")
        aleas = [alea.strip() for alea in aleas if alea.strip()]

        # Organisation

        # Localisation
        localisation = tree.xpath("normalize-space(//*[@id='adresse'])")

        # Maturite (JEV)


        # Commentaire 

        # Email (Accessible dans pdf) & Contact
        contact_element = tree.xpath('//*[@id="texte-intro-contacts"]')

        contact_data = {
            "contact": None,
            "email": None,
        }

        if contact_element:
            element = contact_element[0]

            contact_data["contact"] = [
                text.strip()
                for text in element.xpath('.//text()')
                if text.strip()
            ]

            for link in element.xpath('.//a[@href]'):
                href = link.get("href", "").strip()

                if href.lower().startswith("mailto:"):
                    contact_data["email"] = href[7:].split("?")[0].strip()

        # Domaine d'application
        element = tree.xpath('//*[@id="texte-description"]')[0]
        domaine = element.xpath(
            './/b[preceding-sibling::text()[contains(., "Domaine")]]/text()'
        )

        domaine = list(dict.fromkeys(
            value.strip()
            for value in domaine
            if value.strip()
        ))

        return {
            "type_initiative": type_initiative,
            "description": description,
            "url": urls,
            "image_url": image_url,
            "aleas": aleas,
            "type_porteur_initiative": type_porteur_initiative,
            "domaine":domaine,
            "localisation": localisation,
            "email": contact_data["email"],
            "contact": contact_data["contact"]
        }
    
    def build_localisations(
        self, markers: list[dict], fallback_localisation: Optional[str] = None
    ) -> list[dict]:
        """Transforme et déduplique les marqueurs d'une même fiche en objets LocalisationItem."""
        seen = set()
        results = []

        # Si aucun marqueur GPS n'est associé mais qu'une adresse existe sur la page
        raw_entries = markers or [
            {"localisation": fallback_localisation, "lat": None, "lng": None}
        ]

        for m in raw_entries:
            raw_label = m.get("localisation") or fallback_localisation or ""
            label = " ".join(html.unescape(raw_label).split()).strip()
            lat, lng = m.get("lat"), m.get("lng")

            loc_obj = self._classify_single_location(label, lat, lng)
            if loc_obj is None:
                continue

            # Clé de déduplication (évite 2 marqueurs identiques sur la même fiche)
            dedup_key = (
                loc_obj.categorie,
                loc_obj.libelle,
                getattr(loc_obj, "coords", None),
            )
            if dedup_key not in seen:
                seen.add(dedup_key)
                # model_dump() garantit la sérialisation JSON native par Scrapy
                results.append(loc_obj.model_dump())

        return results

    def _classify_single_location(
        self, label: str, lat: Optional[float], lng: Optional[float]
    ) -> Optional[Union[LocalisationGenerale, LocalisationPrecise]]:
        low = label.lower()

        if not label and (lat is None or lng is None):
            return None

        if low in ("france", "france métropolitaine", "national"):
            return LocalisationGenerale(niveau="pays", libelle=label)

        if low in ("étranger", "international"):
            return LocalisationGenerale(niveau="etranger", libelle=label)

        if low in REGIONS_FR:
            return LocalisationGenerale(niveau="region", libelle=label)

        if any(k in low for k in EPCI_KEYWORDS):
            return LocalisationGenerale(niveau="epci", libelle=label)

        if any(low.startswith(k) for k in ZONE_KEYWORDS):
            return LocalisationGenerale(niveau="zone_geographique", libelle=label)

        # Sinon : localisation précise (commune, établissement ou point GPS)
        coords = (float(lat), float(lng)) if (lat is not None and lng is not None) else None
        return LocalisationPrecise(
            libelle=label or None,
            coords=coords,
        )