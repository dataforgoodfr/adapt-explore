import re
from abc import ABC, abstractmethod
from collections.abc import Iterator

import spacy
from spacy.tokens import Doc
from spacy.lang.fr.stop_words import STOP_WORDS

from lxml import html
from trafilatura import extract

from sklearn.feature_extraction.text import TfidfVectorizer

from common.contracts import RawBatch

class BaseDriver(ABC):
    @abstractmethod
    def validate_config(self, config: dict) -> None:
        """erreur si la config de la source est incomplète."""

    @abstractmethod
    def fetch(self, config: dict, since: str | None = None) -> Iterator[RawBatch]:
        """Renvoie le brut par lots, sans le transformer."""

    @abstractmethod
    def healthcheck(self, config: dict) -> bool:
        """La source est joignable ? """


class BaseTextProcessor(ABC):

    def __init__(
        self,
        nlp=None,
        model_name: str = "fr_core_news_sm",
    ):
        self.nlp = nlp if nlp is not None else spacy.load(model_name)

    def process(self, html_content: str) -> dict:

        tree = html.fromstring(html_content)

        text = extract(
            html_content,
            include_comments=False,
            include_tables=True,
            include_links=False,
            favor_recall=True,
        ) or ""

        text = self.clean_text(text)
        doc = self.nlp(text)

        # Source-specific extraction
        data = self.extract(tree, doc)

        # Common linguistic metadata
        vectorizer = TfidfVectorizer(
                    lowercase=True,
                    strip_accents="unicode",
                    stop_words= list(STOP_WORDS),
                    ngram_range=(1, 2),
                    max_features=100
                )# TF-IDF (https://www.datarockstars.ai/tout-savoir-sur-tf-idf/)

        data.update({
            "text": text,
            # "entities": self.extract_entities(doc), NOT NEEDED FOR THE MOMENT
            # "tf-idf": vectorizer.fit_transform(text) # import pdb; pdb.set_trace()
 
        })

        return self.normalize(data)

    @staticmethod
    def clean_text(text: str) -> str:
        return re.sub(r"\s+", " ", text).strip()

    @staticmethod
    def extract_entities(doc: Doc) -> list[dict]:
        return [
            {
                "text": ent.text,
                "label": ent.label_,
                "context": ent.sent.text,
            }
            for ent in doc.ents
        ]

    @abstractmethod
    def extract(self, tree, doc: Doc) -> dict:
        pass

    def normalize(self, data: dict) -> dict:
        return data
