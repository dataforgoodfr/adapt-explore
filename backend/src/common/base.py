import re
from abc import ABC, abstractmethod
from collections.abc import Iterator

import yake
import spacy
from spacy.tokens import Doc
from spacy.lang.fr.stop_words import STOP_WORDS

from keybert import KeyBERT

from lxml import html
from trafilatura import extract
from trafilatura.metadata import extract_metadata


from common.contracts import RawBatch
from common.utils import SentenceEmbeddingClassifier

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
        # self.bert_model = KeyBERT("paraphrase-multilingual-MiniLM-L12-v2") # for french (rather then using lemma use diversity=0.7)
        self.yake_model = yake.KeywordExtractor(
            lan="fr",
            n=1,              # Taille maximale des expressions (1 mot)
            top=10,
            dedupLim=0.9,
            dedupFunc="seqm",
        )
        self.classifier = SentenceEmbeddingClassifier(threshold=0.05)

    def process(self, html_content: str) -> dict:

        tree = html.fromstring(html_content)
        metadata = extract_metadata(html_content)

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

        # KeyBERT (Not in use, work in progress)
        """
        keywords_bert = self.bert_model.extract_keywords(
            text,
            keyphrase_ngram_range=(1, 1),
            top_n=10,
            stop_words=list(STOP_WORDS)
        )
        """

        # Yake
        keywords_yake = self.yake_model.extract_keywords(text)

        # Sentence Embedding Classifier (Not in use, work in progress)
        sent_emb_class = {}
        fields = [
            "type_initiative",
            "type_porteur_initiative",
            "maturite",
            "domaine",
        ]
        
        for field in fields:
            results =  self.classifier.classify(
                text=text,
                field=field,
            )
            sent_emb_class.update({field: results["label"] if results["label"] else results["candidates"]})
            
        # Cleaning (using lemma)
        #keywords_bert = self.clean_keywords(keywords_bert)
        keywords_yake = self.clean_keywords(keywords_yake)

        data.update({
            "text": text,
            "date": metadata.date,
            "description": metadata.description,
            "keywords_yake": keywords_yake, # Don't know if needed
            #"keywords_bert": keywords_bert, # Don't know if needed
            # "entities": self.extract_entities(doc), NOT NEEDED FOR THE MOMENT
            "sentence_embedding_class": sent_emb_class # Score => consine similarity
        }) # Combine sentence and regex results

        return self.normalize(data)

    def clean_keywords(self, keywords: list) -> list:
        cleaned = []
        seen_lemmas = set()
        for keyword, score in keywords:
            keyword_doc = self.nlp(keyword)

            tokens = [
                token for token in keyword_doc
                if not token.is_stop
                and not token.is_punct
                and token.lemma_.lower() != "adaptaville"
            ]

            if not tokens:
                continue

            lemma = " ".join(
                token.lemma_.lower()
                for token in tokens
            )

            if lemma in seen_lemmas:
                continue

            seen_lemmas.add(lemma)
            cleaned.append(keyword.lower())

        return cleaned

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
