import re
import json
import unicodedata
import scrapy
import numpy as np

from pathlib import Path
from scrapy.item import Item

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

# ********************************
# SCRAPY ITEMS 
# ********************************
class InitiativeItem(scrapy.Item):

    nom = scrapy.Field()
    lat = scrapy.Field()
    lng = scrapy.Field()

    description = scrapy.Field()
    url = scrapy.Field()
    image_url = scrapy.Field()

    aleas = scrapy.Field()
    aleas_regex_matches = scrapy.Field()

    type_initiative = scrapy.Field()
    type_initiative_regex_matches = scrapy.Field()

    type_porteur_initiative = scrapy.Field()
    type_porteur_initiative_regex_matches = scrapy.Field()

    domaine = scrapy.Field()
    domaine_regex_matches = scrapy.Field()

    localisation = scrapy.Field()
    email = scrapy.Field()
    contact = scrapy.Field()
    date = scrapy.Field()
    text = scrapy.Field()

    scraping_status = scrapy.Field()
    scraping_error = scrapy.Field()

    source = scrapy.Field()


def save_processed(initiatives, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    data = [
        dict(item) if isinstance(item, Item) else item
        for item in initiatives
    ]

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)


# ********************************
# REGEX CLASSIFICATION
# ********************************
def french_norm(text) -> str:
    if text is None:
        return ""

    if isinstance(text, (list, tuple, set)):
        text = " ".join(str(x) for x in text if x)

    text = str(text)
    text = text.replace("œ", "oe").replace("æ", "ae")
    text = text.replace("’", "'")

    text = unicodedata.normalize("NFKD", text)

    return "".join(
        char for char in text
        if not unicodedata.combining(char)
    ).lower()


# --------------------------------------------------
# Initiative type
# --------------------------------------------------
TYPE_INITIATIVE_REGEX = {
    "outil ou service": [
        r"\bapplication(?: mobile)?\b",
        r"\bplateforme(?: numerique)?\b",
        r"\blogiciel\b",
        r"\boutil(?: numerique| technique)?\b",
        r"\bservice(?: en ligne| numerique)?\b",
        r"\bsysteme technique\b",
        r"\bsimulateur\b",
    ],

    "initiative de terrain": [
            r"\bsite(?:s)? pilote(?:s)?\b",
            r"\bretours? d'experience\b",
            r"\bprojet(?:s)? (?:realise|livre|mis en service)\b",
            r"\boperation de rehabilitation\b",
            r"\b(?:forage|installation|travaux) realise(?:s|e|es)?\b",
            r"\b(?:reception|livraison) du projet\b",
            r"\bchantier(?:s)? participatif(?:s)?\b",
            r"\binstallation de \d+",
            r"\bcreation d'une?\b",
    ],

    "source d'information": [
        r"\bcette fiche presente\b",
        r"\bcette fiche rassemble\b",
        r"\bdescription de la solution\b",
        r"\bprincipes de fonctionnement\b",
        r"\bcomposants et caracteristiques techniques\b",
        r"\bguide pratique\b",
        r"\bfiche pedagogique\b",
    ],

    "guide ou méthode": [
        r"\bguide(?: pratique)?\b",
        r"\breferentiel\b",
        r"\bprotocole\b",
        r"\bmethode(?:s)?\b",
        r"\brecommandations\b",
        r"\boutil d'aide a la decision\b",
        r"\bcahier technique\b",
        r"\bmanuel pratique\b",
        r"\bfiches pratiques\b",
    ],

    "entreprise": [
        r"\bstart[\s-]?up\b",
        r"\bentreprise proposant\b",
        r"\bentreprise specialisee dans\b",
        r"\bsociete proposant\b",
        r"\bsociete qui commercialise\b",
        r"\bsolution commerciale\b",
        r"\boffre commerciale\b",
    ],
}


# --------------------------------------------------
# Initiative Porteur
# --------------------------------------------------
PORTEUR_REGEX = {
    "collectivite": [
        r"\bcommune\b",
        r"\bmairie\b",
        r"\bmunicipalite\b",
        r"\bville de\b",
        r"\bintercommunalite\b",
        r"\bcommunaute de communes\b",
        r"\bcommunaute d'agglomeration\b",
        r"\bmetropole\b",
        r"\bdepartement\b",
        r"\bregion\b",
        r"\bcollectivite territoriale\b",
        r"\bepci\b",
    ],

    "entreprise": [
        r"\bsas\b",
        r"\bsarl\b",
        r"\bsasu\b",
        r"\bsociete privee\b",
        r"\bentreprise privee\b",
        r"\bbureau d'etudes\b",
        r"\bcabinet de conseil\b",
        r"\bstart[\s-]?up\b",
    ],

    "etat_et_operateur_public": [
        r"\betat\b",
        r"\bministere\b",
        r"\badministration publique\b",
        r"\betablissement public\b",
        r"\boperateur public\b",
        r"\bservice de l'etat\b",
        r"\bprefecture\b",
        r"\bademe\b",
        r"\bcerema\b",
        r"\bofb\b",
        r"\bmeteofrance\b",
    ],

    "association": [
        r"\bassociation\b",
        r"\borganisation non gouvernementale\b",
        r"\bong\b",
        r"\bfondation\b",
        r"\bassociation a but non lucratif\b",
        r"\bsociete civile\b",
    ],

    "recherche": [
        r"\buniversite\b",
        r"\blaboratoire de recherche\b",
        r"\binstitut de recherche\b",
        r"\bcentre de recherche\b",
        r"\borganisme scientifique\b",
        r"\bcnrs\b",
        r"\binrae\b",
        r"\binria\b",
        r"\bunite de recherche\b",
    ],
}


# --------------------------------------------------
# Maturité
# --------------------------------------------------
MATURITE_REGEX = {
    "idee": [
        r"\ba l'etude\b",
        r"\ben cours de reflexion\b",
        r"\bprojet envisage\b",
        r"\bprojet a l'etude\b",
        r"\bsouhaite developper\b",
        r"\bprevoit de lancer\b",
        r"\benvisage de mettre en place\b",
        r"\bprojet en cours de conception\b",
    ],

    "experimentation": [
        r"\bexperimentation en cours\b",
        r"\bphase d'experimentation\b",
        r"\bprojet pilote\b",
        r"\bphase pilote\b",
        r"\bprototype\b",
        r"\bdemonstrateur\b",
        r"\bphase de test\b",
        r"\btest en cours\b",
        r"\bteste actuellement\b",
    ],

    "deployed": [
        r"\bdeployee?\b",
        r"\bmis(?:e)? en oeuvre\b",
        r"\boperationnel(?:le)?\b",
        r"\ben fonctionnement\b",
        r"\ben service\b",
        r"\bactuellement utilise\b",
        r"\bdeja realise\b",
        r"\bamenagement realise\b",
        r"\bdispositif installe\b",
        r"\bmis a disposition\b",
        r"\bfonctionne depuis\b",
    ],

    "evaluation": [
        r"\bevalue(?:e|es)?\b",
        r"\bevaluation des resultats\b",
        r"\bbilan des resultats\b",
        r"\bresultats obtenus\b",
        r"\bretour d'experience\b",
        r"\bretours d'experience\b",
        r"\bindicateurs de resultats\b",
        r"\bmesure des effets\b",
        r"\ba fait l'objet d'une evaluation\b",
    ],
}


# --------------------------------------------------
# Domaine d'application
# --------------------------------------------------
DOMAINE_REGEX = {
    "bâtiment": [
        r"\bbatiment(?:s)?\b",
        r"\bbati immobilier\b",
        r"\bbatiment residentiel\b",
        r"\bbatiment tertiaire\b",
        r"\brenovation energetique\b",
        r"\bisolation des batiments\b",
        r"\bconfort thermique des batiments\b",
    ],

    "espace public et urbanisme": [
        r"\bespace(?:s)? public(?:s)?\b",
        r"\burbanisme\b",
        r"\bamenagement urbain\b",
        r"\bplanification territoriale\b",
        r"\bvegetalisation urbaine\b",
        r"\bilot(?:s)? de chaleur urbain(?:s)?\b",
        r"\bdesimpermeabilisation des sols\b",
    ],

    "eau": [
        r"\bgestion de l'eau\b",
        r"\bressource en eau\b",
        r"\beaux pluviales\b",
        r"\bassainissement\b",
        r"\bhydrologie\b",
        r"\bcours d'eau\b",
        r"\bgestion des inondations\b",
        r"\breseau d'eau\b",
        r"\bgestion des eaux\b",
    ],

    "agriculture et alimentation": [
        r"\bagriculture\b",
        r"\bagricole\b",
        r"\belevage\b",
        r"\birrigation\b",
        r"\bsysteme alimentaire\b",
        r"\bsecurite alimentaire\b",
        r"\bpratiques agricoles\b",
        r"\bcultures agricoles\b",
    ],

    "forêt et biodiversité": [
        r"\bforet\b",
        r"\bforestier(?:e|s)?\b",
        r"\bbiodiversite\b",
        r"\becosysteme(?:s)?\b",
        r"\brestauration ecologique\b",
        r"\bmilieux naturels\b",
        r"\bgestion forestiere\b",
    ],

    "santé et social": [
        r"\bsante publique\b",
        r"\brisque sanitaire\b",
        r"\bvulnerabilite des populations\b",
        r"\bprotection des populations\b",
        r"\bpersonnes vulnerables\b",
        r"\bprotection sociale\b",
        r"\bprevention sanitaire\b",
    ],

    "mobilité et infrastructures": [
        r"\bmobilite\b",
        r"\btransport\b",
        r"\binfrastructure(?:s)?\b",
        r"\breseau routier\b",
        r"\bvoie ferree\b",
        r"\breseau electrique\b",
        r"\breseau de communication\b",
    ],

    "économie et emploi": [
        r"\bdeveloppement economique\b",
        r"\bactivite economique\b",
        r"\bemploi\b",
        r"\btourisme\b",
        r"\bentreprises\b",
        r"\bassurance\b",
        r"\bresilience economique\b",
    ],

    "culture et patrimoine": [
        r"\bpatrimoine culturel\b",
        r"\bmonument(?:s)? historique(?:s)?\b",
        r"\bsite historique\b",
        r"\bequipement culturel\b",
        r"\bpreservation du patrimoine\b",
    ],

    "gouvernance et organisation": [
        r"\bgouvernance\b",
        r"\bpolitique publique\b",
        r"\bgestion des risques\b",
        r"\bcoordination des acteurs\b",
        r"\bplanification\b",
        r"\bsensibilisation\b",
        r"\bformation\b",
        r"\borganisation institutionnelle\b",
    ],
}


# --------------------------------------------------
# ALEAS
# --------------------------------------------------
ALEAS_REGEX = {
    "Canicule et chaleur": [
        r"\bcanicule(?:s)?\b", # Adaptaville (adapt for exact match)
        """
        r"\bvagues? de chaleur\b",
        r"\bilots? de chaleur urbains?\b",
        r"\bsurchauffe des batiments\b",
        r"\bstress thermique\b",
        """
    ],

    "Sécheresse": [
        r"\bsecheresse(?:s)?\b",
        r"\bstress hydrique\b",
        r"\bpenurie d'eau\b",
        r"\btension sur la ressource hydrique\b",
        r"\bmanque d'eau\b",
    ],

    "Inondation pluviale": [
        r"\bfortes precipitations",
        r"\binondation(?:s)? pluviale(?:s)?\b",
        r"\bruissellement urbain\b",
        r"\bruissellement des eaux pluviales\b",
        r"\bdebordement des reseaux d'assainissement\b",
        r"\bgestion des eaux pluviales\b",
    ],

    "Inondation fluviale": [
        r"\binondations",
        r"\bcrues? des (?:fleuves?|rivieres?|cours d'eau)\b",
        r"\bdebordement des cours d'eau\b",
        r"\binondation fluviale\b",
        r"\bcrues? fluviales?\b",
        r"\bdebordement des rivieres\b",
    ],

    "Submersion marine et érosion côtière": [
        r"\bsubmersion marine\b",
        r"\bsubmersions marines\b",
        r"\berosion cotiere\b",
        r"\berosion littorale\b",
        r"\brecul du trait de cote\b",
        r"\bmontee du niveau de la mer\b",
    ],

    "Retrait-gonflement des argiles": [
        r"\bretrait[- ]gonflement des argiles\b",
        r"\bgonflement des argiles\b",
        r"\bsols argileux\b",
        r"\bsecheresse des sols argileux\b",
    ],

    "Incendie et dépérissement forestier": [
        r"\bfeux? de foret\b",
        r"\bincendies? de vegetation\b",
        r"\bincendies? forestiers?\b",
        r"\bdeperissement forestier\b",
        r"\bmortalite des arbres\b",
    ],

    "Tempête et vent violent": [
        r"\btempetes?\b",
        r"\bvents? violents?\b",
        r"\brafales? de vent\b",
        r"\bphenomenes venteux\b",
    ],

    "Mouvement de terrain": [
        r"\bglissements? de terrain\b",
        r"\beboulements?\b",
        r"\bchutes? de blocs\b",
        r"\bcoulees? de boue\b",
        r"\beffondrements? de terrain\b",
    ],

    "Grêle": [
        r"\bgrele\b",
        r"\borages? de grele\b",
        r"\bchutes? de grelons\b",
    ],
}

TEL_REGEX = re.compile(
    r"(?<!\d)(?:\+33|0033|0)[\s.\-]?[1-9]"
    r"(?:[\s.\-]?\d{2}){4}(?!\d)"
)
MAIL_REGEX = re.compile(
    r"[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}",
    re.IGNORECASE
)

# Find Match
def regex_matches(text, rules):
    text = french_norm(text)
    results = {}

    for label, patterns in rules.items():

        matches = []
        for pattern in patterns:
            found = re.findall(pattern, text, flags=re.IGNORECASE)

            if found:
                matches.extend(
                    x if isinstance(x, str) else "".join(x)
                    for x in found
                )

        if matches:
            results[label] = list(dict.fromkeys(matches))
    return results


def unique_label(matches):
    return next(iter(matches)) if len(matches) == 1 else None


# ********************************
# JEV LIKE CLASSIFICATION (Working progress)
# ********************************
RISK_DEFINITIONS = {
    "Transversal": (
        "Au moins deux risques naturels distincts sont traités dans "
        "une approche intégrée de prévention ou de résilience."
    ),
    "Canicule et chaleur": (
        "Canicules, vagues de chaleur, îlots de chaleur urbains "
        "ou surchauffe des bâtiments."
    ),
    "Sécheresse": (
        "Sécheresse météorologique, agricole ou hydrologique, "
        "pénurie d'eau ou tensions sur la ressource hydrique."
    ),
    "Inondation pluviale": (
        "Inondations dues aux pluies intenses, au ruissellement "
        "ou au débordement des réseaux d'assainissement. "
        "Exclure les crues de cours d'eau."
    ),
    "Inondation fluviale": (
        "Crues et débordements de fleuves, rivières et autres "
        "cours d'eau."
    ),
    "Submersion marine et érosion côtière": (
        "Submersions marines, érosion du littoral ou recul du trait de côte."
    ),
    "Retrait-gonflement des argiles": (
        "Variations d'humidité des sols argileux provoquant "
        "des mouvements de terrain ou des dommages aux bâtiments."
    ),
    "Incendie et dépérissement forestier": (
        "Feux de forêt, incendies de végétation ou dépérissement "
        "des arbres et écosystèmes forestiers."
    ),
    "Tempête et vent violent": (
        "Tempêtes, vents violents et rafales extrêmes."
    ),
    "Mouvement de terrain": (
        "Glissements de terrain, éboulements, chutes de blocs, "
        "effondrements ou coulées de boue. Exclure le retrait-gonflement "
        "des argiles."
    ),
    "Grêle": (
        "Épisodes de grêle et réduction des dommages causés "
        "aux personnes, cultures, bâtiments et infrastructures."
    )
}


def make_risk_question(label, definition):
    return {
        "type": "choice",
        "instructions": (
            f"Déterminez si l'initiative traite directement le risque : "
            f"{label}. {definition} "
            "Répondez A (OUI) uniquement si le risque constitue un "
            "objectif explicite et que des actions concrètes de prévention, "
            "d'adaptation, de protection, de surveillance ou de gestion "
            "sont décrites. "
            "Répondez B (NON) si le risque est seulement mentionné, "
            "si les actions ne lui sont pas directement liées "
            "ou si les informations sont insuffisantes. "
            "Ne faites aucune déduction à partir du seul contexte climatique."
        ),
        "criteria": {
            "A": "Le risque est directement traité par des actions concrètes.",
            "B": "Le risque n'est pas directement traité ou les preuves sont insuffisantes."
        }
    }

ALEAS_QUESTIONS = {
    label: make_risk_question(label, definition)
    for label, definition in RISK_DEFINITIONS.items()
}


OTHER_QUESTIONS = {
        "type_initiative": {
            "type": "choice",
            "instructions": (
                "Quelle est la nature principale de l'initiative décrite dans le texte ? "
                "Identifiez ce qui est concrètement proposé, développé ou mis en œuvre. "
                "Choisissez une seule catégorie. Ne confondez pas la nature de "
                "l'initiative avec le type d'organisation qui la porte."
            ),
            "criteria": {
                "outil ou service": (
                    "Outil numérique ou physique, application, plateforme, logiciel, "
                    "système technique ou service proposé aux utilisateurs."
                ),
                "initiative de terrain": (
                    "Action concrète mise en œuvre sur le terrain : projet local, "
                    "aménagement, intervention, expérimentation territoriale, "
                    "chantier ou opération concrète."
                ),
                "source d'information": (
                    "Dispositif dont la fonction principale est de fournir, centraliser "
                    "ou diffuser des informations, des données ou des indicateurs : "
                    "observatoire, portail, base de données ou cartographie."
                ),
                "guide ou méthode": (
                    "Document ou démarche méthodologique visant à accompagner les "
                    "acteurs : guide pratique, référentiel, protocole, méthode, "
                    "recommandations ou outil d'aide à la décision."
                ),
                "entreprise": (
                    "Entreprise ou structure commerciale dont l'activité, le produit "
                    "ou la solution constitue directement l'initiative présentée."
                )
            }
        },

        "type_porteur_initiative": {
            "type": "choice",
            "instructions": (
                "Quel type d'organisation est principalement responsable du "
                "développement, du financement ou de la mise en œuvre de l'initiative ? "
                "Identifiez le porteur principal et non les simples partenaires. "
                "Choisissez une seule catégorie."
            ),
        "criteria": {
            "collectivite": (
                "Collectivité territoriale ou administration locale : commune, "
                "ville, intercommunalité, département, région ou établissement "
                "public de coopération intercommunale."
            ),
            "entreprise": (
                "Entreprise privée, société commerciale, bureau d'études "
                "ou acteur économique privé."
            ),
            "etat_et_operateur_public": (
                "État, ministère, administration nationale, établissement public "
                "ou opérateur public national."
            ),
            "association": (
                "Association à but non lucratif, ONG, fondation ou organisation "
                "de la société civile."
            ),
            "recherche": (
                "Université, laboratoire, institut de recherche ou organisme "
                "scientifique."
            ),
            "mixte": (
                "Initiative portée conjointement par plusieurs organisations "
                "de catégories différentes, sans porteur principal clairement "
                "identifiable."
            )
        }
    },

    "maturite": {
        "type": "choice",
        "instructions": (
            "Quel est le niveau de maturité de l'initiative au moment décrit "
            "dans le texte ? Évaluez son état réel d'avancement, et non son "
            "niveau d'ambition ou ses objectifs futurs. Choisissez une seule "
            "catégorie."
        ),
        "criteria": {
            "idee": (
                "Concept, proposition ou projet envisagé, sans expérimentation "
                "ni mise en œuvre concrète documentée."
            ),
            "experimentation": (
                "Initiative en phase de test, de pilote, de démonstration ou "
                "d'expérimentation, généralement à une échelle limitée."
            ),
            "déployé": (
                "Initiative effectivement mise en œuvre ou opérationnelle, "
                "mais sans évaluation formalisée de ses résultats clairement "
                "documentée."
            ),
            "déployé et évalué avec résultats": (
                "Initiative mise en œuvre et ayant fait l'objet d'une évaluation "
                "documentée, avec des résultats, indicateurs ou retours "
                "d'expérience disponibles."
            )
        }
    },

    "domaine": {
        "type": "choice",
        "instructions": (
            "Quel est le principal domaine d'application de l'initiative ? "
            "Identifiez le secteur ou la politique publique principalement "
            "concerné par les actions décrites. Ne choisissez pas un domaine "
            "simplement parce qu'il est mentionné de manière secondaire. "
            "Choisissez une seule catégorie."
        ),
        "criteria": {
            "bâtiment": (
                "Bâtiments résidentiels, tertiaires ou publics, construction, "
                "rénovation, performance et adaptation du bâti."
            ),
            "espace public et urbanisme": (
                "Aménagement urbain, planification territoriale, espaces publics, "
                "végétalisation, sols urbains et aménagement du territoire."
            ),
            "eau": (
                "Gestion de la ressource en eau, assainissement, réseaux, "
                "hydrologie, cours d'eau, eaux pluviales et gestion des inondations."
            ),
            "agriculture et alimentation": (
                "Agriculture, élevage, systèmes alimentaires, irrigation, "
                "adaptation des pratiques agricoles et sécurité alimentaire."
            ),
            "forêt et biodiversité": (
                "Gestion forestière, espaces naturels, biodiversité, écosystèmes, "
                "restauration écologique et protection des milieux naturels."
            ),
            "santé et social": (
                "Santé publique, prévention sanitaire, vulnérabilité des "
                "populations, protection sociale et accompagnement des personnes."
            ),
            "mobilité et infrastructures": (
                "Transport, mobilité, routes, voies ferrées, réseaux techniques "
                "et infrastructures de communication ou d'énergie."
            ),
            "économie et emploi": (
                "Activités économiques, entreprises, développement économique, "
                "emploi, tourisme, assurance et résilience économique."
            ),
            "culture et patrimoine": (
                "Patrimoine culturel, monuments, sites historiques, équipements "
                "culturels et préservation du patrimoine."
            ),
            "gouvernance et organisation": (
                "Politiques publiques, planification, gestion des risques, "
                "coordination des acteurs, gouvernance, sensibilisation, "
                "formation et organisation institutionnelle."
            )
        }
    }
}

QUESTIONS =  {
    **ALEAS_QUESTIONS,
    **OTHER_QUESTIONS,
}

# ********************************
# SENTENCE EMBEDDING Classifier
# ********************************

class SentenceEmbeddingClassifier:

    def __init__(
        self,
        model_name="paraphrase-multilingual-MiniLM-L12-v2",
        threshold=0.05,
    ):
        self.model = SentenceTransformer(model_name)
        self.threshold = threshold

        # Precompute category embeddings
        self.category_embeddings = {}

        for field, question in OTHER_QUESTIONS.items(): # LAYA QUESTIONS (maybe change in the future)
            criteria = question["criteria"]
            labels = list(criteria.keys()) # ex. type_initiative
            descriptions = list(criteria.values())

            embeddings = self.model.encode(
                descriptions,
                normalize_embeddings=True
            )

            self.category_embeddings[field] = {
                "labels": labels,
                "embeddings": embeddings,
            }

    def classify(self, text: str, field: str) -> dict:

        if field not in self.category_embeddings: # Embedding associated to class
            raise ValueError(f"Unknown classification field: {field}")

        text_embedding = self.model.encode(
            text,
            normalize_embeddings=True
        )

        categories = self.category_embeddings[field]

        similarities = np.dot(
            categories["embeddings"],
            text_embedding
        )

        candidates = sorted(
            [
                {
                    "label": label,
                    "score": float(score), # cosine similarity
                }
                for label, score in zip(
                    categories["labels"],
                    similarities
                )
            ],
            key=lambda x: x["score"],
            reverse=True,
        )


        # Checking if discrepancy between two category is greater than threshold
        best = candidates[0]
        second_best = candidates[1]
        discrepancy = best["score"] - second_best["score"]
        if discrepancy >= self.threshold:
            return {
                "label": best["label"],
                "score": best["score"],
                "discrepancy": float(discrepancy),
            }

        # Return None as result
        return { 
            "label": None,
            "score": None,
            "discrepancy": float(discrepancy),
            "candidates": candidates,
        }