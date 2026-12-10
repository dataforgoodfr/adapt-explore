import re

import logging
from adapt_spider.processors.base import BaseProcessor

logger = logging.getLogger(__name__)

class CeremaProcessor(BaseProcessor):

    def __init__(self, logger=None):
        self.logger = logger or logging.getLogger(__name__)

    def extract(self, tree):

        # Aleas/Type d'initiative/Domaine
        domaines = tree.xpath(
                ".//div[contains(@class, 'field--name-field-ref-keyword')]"
                "//div[contains(@class, 'field--item')]/a/text()"
            )
                    
        domaines = [domaine.strip() for domaine in domaines if domaine.strip()]

        # Image URL
        image_url = tree.xpath(".//img[contains(@class, 'img-responsive')]/@src")
        image_url = "https://www.cerema.fr/" + image_url[0] if image_url else None

        return {
            "type_initiative": None, # Extracted from card title 
            "description": None, # Full page
            "url": None, # Save 
            "image_url": image_url,
            "aleas": None, # in domaine
            "porteurs": None, # Not present
            "domaine": domaines, # More a list of descriptive element 
            "localisation": None, # How I extract info?
            "email": None,
            "contact": None,
            "commentaire": None
        }