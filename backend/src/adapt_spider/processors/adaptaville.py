import re
import logging

from adapt_spider.processors.base import BaseProcessor

logger = logging.getLogger(__name__)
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
       