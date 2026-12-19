"""
STILL WORK IN PROGRESS
"""
import re
import json
import logging

from collections.abc import Iterator

from spacy.tokens import Doc

from pathlib import Path
from tqdm import tqdm

from .validation import validate_raw_record
from .driver import AdaptavilleDriver
from common.contracts import RawBatch
from common.utils import InitiativeItem
from common.base import BaseTextProcessor
from common.utils import (
    ALEAS_REGEX,
    DOMAINE_REGEX,
    PORTEUR_REGEX,
    MATURITE_REGEX,
    TYPE_INITIATIVE_REGEX,
    regex_matches,
    unique_label,
    save_processed
)

logger = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_FILE = ROOT / "data" / "raw" / "adaptaville.json"
PROCESSED_DATA_FILE = ROOT / "data" / "processed" / "adaptaville.json"
class AdaptavilleProcessor(BaseTextProcessor):

    def __init__(self, nlp=None, logger=None):
        super().__init__(nlp=nlp)
        self.logger = logger or logging.getLogger(__name__)

    def extract(self, tree, doc: Doc):

        # Type of initiative: source-specific labels
        type_initiative_raw = tree.xpath(
            "//p[contains(normalize-space(.), "
            "\"Type(s) d'action(s)\")]/following-sibling::div//a/text()"
        )
        type_initiative_raw = [
            x.strip().lower() for x in type_initiative_raw if x.strip()
        ]

        # Description
        description_elements = tree.xpath(
            '//*[@id="texte-description"]'
        )

        description = (
            " ".join(description_elements[0].text_content().split())
            if description_elements else None
        )

        # External URLs
        articles = tree.xpath(
            '//section[.//h3[contains(., "Contact(s)")]]'
            '//ul[@id="contacts"]/li/article'
        )

        urls = [
            url
            for article in articles
            for url in article.xpath(
                './/a[starts-with(@href, "https://")]/@href'
            )
        ]

        # Image
        image_urls = tree.xpath(
            "//img[contains(concat(' ', normalize-space(@class), ' '), "
            "' w100 ')]/@src"
        )
        image_url = image_urls[0] if image_urls else None

        # Type of organization
        type_porteur_raw = None

        porteur_elements = tree.xpath(
            '//*[self::b or self::strong]'
            '[contains(translate(normalize-space(.), '
            '"PORTEUR", "porteur"), "porteur")]'
        )

        if porteur_elements:
            parent = porteur_elements[0].getparent()

            type_porteur_raw = re.sub(
                r"^Porteur(?:·se)? de projet\s*:\s*",
                "",
                parent.text_content().strip(),
                flags=re.IGNORECASE,
            ).strip().lower()

        # Aleas
        aleas_raw = tree.xpath(
            "//a//div[contains(concat(' ', normalize-space(@class), ' '), "
            "' prm ')]/text()"
        )
        aleas_raw = [x.strip().lower() for x in aleas_raw if x.strip()]

        # Location
        localisation = tree.xpath("normalize-space(//*[@id='adresse'])")

        # Contact information
        contact_elements = tree.xpath('//*[@id="texte-intro-contacts"]')

        contact = None
        email = None

        if contact_elements:
            element = contact_elements[0]

            contact = [
                x.strip()
                for x in element.xpath('.//text()')
                if x.strip()
            ]

            for link in element.xpath('.//a[@href]'):
                href = link.get("href", "").strip()

                if href.lower().startswith("mailto:"):
                    email = href[7:].split("?")[0].strip()
                    break

        # Application domain
        domaine_raw = []
        if description_elements:
            domaine_raw = description_elements[0].xpath(
                './/b[preceding-sibling::text()[contains(., "Domaine")]]/text()'
            )

            domaine_raw = list(dict.fromkeys(
                x.strip().lower() for x in domaine_raw if x.strip()
            ))

        # Date
        date_elements = tree.xpath('//input[@id="date-publication"]/@value')
        date = date_elements[0] if date_elements else None

        # Sites Pilotes (Not in use)
        """
        pilot_sites = tree.xpath(
            '//h3[contains(translate(normalize-space(.), '
            '"ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz"), '
            '"site(s) pilote(s)")]/ancestor::section[1]'
            '//ul[@id="adresses"]/li[not(contains(@style, "display: none"))]'
        )

        pilot_sites = [
            site for site in pilot_sites
            if site.xpath('.//input[@id and contains(@id, "adresses-pointer-")]/@value')
            and site.xpath('.//input[@id and contains(@id, "adresses-pointer-")]/@value')[0].strip()
        ]

        if pilot_sites:
            type_initiative_raw = "initiative de terrain"
        """

        return {
            "type_initiative_raw": type_initiative_raw,
            "type_porteur_initiative_raw": type_porteur_raw,
            "domaine_raw": domaine_raw,
            "aleas_raw": aleas_raw,
            "description": description,
            "url": urls,
            "image_url": image_url,
            "localisation": localisation,
            "email": email,
            "contact": contact,
            "date": date,
            "text": tree.text_content(),
        }
    
    def normalize(self, data: dict) -> dict:

        data = super().normalize(data)

        description = data.get("description") or ""
        text = data.get("text") or ""

        # ------------------------------------------
        # Type initiative
        # ------------------------------------------
        initiative_evidence = (data.get("type_initiative_raw") or [])
        initiative_matches = regex_matches(initiative_evidence, TYPE_INITIATIVE_REGEX)

        if not initiative_matches:
            initiative_matches = regex_matches(text, TYPE_INITIATIVE_REGEX)

        data["type_initiative_candidates_regex"] = list(initiative_matches)
        data["type_initiative_regex_matches"] = initiative_matches
        data["type_initiative"] = max(
                                    initiative_matches,
                                    key=lambda k: len(initiative_matches[k]),
                                    default=None
                                )

        # ------------------------------------------
        # Type porteur initiative
        # ------------------------------------------
        porteur_evidence = (data.get("type_porteur_initiative_raw") or "")

        porteur_matches = regex_matches(porteur_evidence, PORTEUR_REGEX) 
        if not porteur_matches:
            porteur_matches = regex_matches(text, PORTEUR_REGEX)

        porteur_label = unique_label(porteur_matches)

        data["type_porteur_initiative"] = porteur_label
        data["type_porteur_initiative_candidates_regex"] = porteur_matches
        data["type_porteur_initiative_regex_matches"] = list(porteur_matches)

        # ------------------------------------------
        # Maturité
        # ------------------------------------------
        maturity_matches = regex_matches(text, MATURITE_REGEX)

        is_deployed = "deployed" in maturity_matches
        is_experimental = "experimentation" in maturity_matches
        is_evaluated = "evaluation" in maturity_matches
        is_idea = "idee" in maturity_matches

        # Prioritize the most advanced explicitly evidenced state. (correct order?)
        if is_deployed:
            maturity = "déployé"
        
        elif is_experimental:
            maturity = "experimentation"

        elif is_evaluated:
            maturity = "evaluation"

        elif is_idea:
            maturity = "idee"

        else:
            maturity = None

        data["maturite"] = maturity
        data["maturite_regex_matches"] = maturity_matches

        # ------------------------------------------
        # Domaine d'application
        # ------------------------------------------
        domain_evidence = data.get("domaine_raw") or []
        domain_matches = regex_matches(domain_evidence, DOMAINE_REGEX)

        if not domain_matches:
            domain_matches = regex_matches(description, DOMAINE_REGEX)

        data["domaine_candidates_regex"] = list(domain_matches)
        data["domaine_regex_matches"] = domain_matches
        data["domaine"] = list(data["domaine_regex_matches"])

        # ------------------------------------------
        # ALEAS
        # ------------------------------------------
        risk_evidence = data.get("aleas_raw") or []

        """ Pour autres site web
        if not risk_evidence:
            risk_evidence = description

        risk_matches = regex_matches(risk_evidence, ALEAS_REGEX)
        risk_candidates = list(risk_matches)

        if len(risk_matches) >= 3:
            risk_candidates.append("Transversal")

        data["aleas_candidates_regex"] = risk_candidates
        data["aleas_regex_matches"] = risk_matches
        data["aleas"] = risk_candidates
        """

        # Plus simple mapping selon aleas du site (https://www.adaptaville.fr/alea-climatique)
        mapping_aleas = {"canicules":"Canicule et chaleur",
                         "fortes précitipations":"Inondation pluviale",
                         "inodations":"Inondation fluviale",
                         "sécheresse":"Sécheresse"}
        
        aleas = []
        for risk in risk_evidence:
            if risk in mapping_aleas.keys():
                aleas.append(mapping_aleas.get(risk)) 

        data["aleas"] = aleas
        return data

    
class AdaptavillePipeline:

    def __init__(self):
        self.seen_urls = set()
        self.processor = AdaptavilleProcessor()

    def process_batch(self, batch) -> Iterator[InitiativeItem]:
        for raw_record in tqdm(batch.records,  desc="Processing records"):
            validate_raw_record(raw_record)
            if raw_record["scraping_status"] != "success":
                continue

            # Duplicate URL/Initiatives
            url = raw_record["url"]
            if url in self.seen_urls:
                continue

            self.seen_urls.add(url)
            extracted = self.processor.process(raw_record["html"])
            for marker in raw_record.get("markers", []):

                item = InitiativeItem()

                item["nom"] = marker.get("nom")
                item["url"] = url

                item["lat"] = marker.get("lat")
                item["lng"] = marker.get("lng")

                item["description"] = extracted.get("description")
                item["image_url"] = extracted.get("image_url")

                item["aleas"] = extracted.get("aleas")
                item["aleas_regex_matches"] = extracted.get("aleas_regex_matches")

                item["type_initiative"] = extracted.get("type_initiative")
                item["type_initiative_regex_matches"] = extracted.get("type_initiative_regex_matches")

                item["type_porteur_initiative"] = extracted.get("type_porteur_initiative")
                item["type_porteur_initiative_regex_matches"] = extracted.get("type_porteur_initiative_regex_matches")

                item["domaine"] = extracted.get("domaine")
                item["domaine_regex_matches"] = extracted.get("domaine_regex_matches")

                item["localisation"] = (
                    marker.get("localisation")
                    or extracted.get("localisation")
                )

                item["email"] = extracted.get("email")
                item["contact"] = extracted.get("contact")
                item["date"] = extracted.get("date")
                item["text"] = "" # extracted.get("text") FOR the moment

                item["source"] = raw_record["source"]
                item["scraping_status"] = "success"
                item["scraping_error"] = None


                # ++++++++++++++++++++++++++++++++++++++++++
                # LAYA JEV (LLM) -> Work in progress (to complete)
                # ++++++++++++++++++++++++++++++++++++++++++

                yield item


def run():

    pipeline = AdaptavillePipeline()

    initiatives = []
    if RAW_DATA_FILE.exists():
        print(f"Using existing raw data: {RAW_DATA_FILE}")

        with RAW_DATA_FILE.open("r", encoding="utf-8") as f:
            raw_data = json.load(f) 

        raw_batch = RawBatch(
            records=raw_data,
            meta={
                "source": "adaptaville",
                "batch_index": 0,
                "batch_size": len(raw_data),
            },
        )

        initiatives.extend(pipeline.process_batch(raw_batch))

    else:
        print("Raw data not found. Starting collection...")

        driver = AdaptavilleDriver()

        config = {
            "start_url": "https://www.adaptaville.fr/carte",
            "batch_size": 50,
        }

        driver.validate_config(config)

        if not driver.healthcheck(config):
            raise RuntimeError("Adaptaville driver healthcheck failed")

        for raw_batch in driver.fetch(config):
            initiatives.extend(pipeline.process_batch(raw_batch))

    # Save processed data
    save_processed(initiatives, PROCESSED_DATA_FILE)
    print(f"Saved {len(initiatives)} initiatives to {PROCESSED_DATA_FILE}")


if __name__ == "__main__":
    run()