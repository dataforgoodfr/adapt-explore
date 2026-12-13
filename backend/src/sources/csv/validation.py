"""
Schéma pandera et fonctions de validation des initiatives importées depuis un CSV.
"""

import pandera.pandas as pa

MULTI_VALUE_SEP = ";"

TYPE_INITIATIVE = [
    "adaptation",
    "attenuation",
    "sensibilisation",
]

# TODO à remplacer par une requête une fois les aléas disponibles dans la base
ALEAS = [
    "Canicule et chaleur",
    "Sécheresse",
    "Inondation pluviale",
    "Inondation fluviale",
    "Submersion marine et érosion côtière",
    "Retrait-gonflement des argiles",
    "Incendie et dépérissement forestier",
    "Tempête et vent violent",
    "Mouvement de terrain",
    "Grêle",
    "Transverse",
    "Autre",
]

DOMAINE = [
    "Bâtiment",
    "Espace public et urbanisme",
    "Eau",
    "Agriculture et alimentation",
    "Forêt et biodiversité",
    "Santé et social",
    "Mobilité et infrastructures",
    "Économie et emploi",
    "Culture et patrimoine",
    "Gouvernance et organisation",
    "Transverse",
    "Autre",
]

TYPE_PORTEUR = [
    "Collectivité territoriale",
    "Entreprise porteuse",
    "Association/Fédération",
    "Acteur de la recherche",
    "Porteur mixte",
    "État et opérateur public",
    "Autre",
]

MATURITE = [
    "Déployé et évalué avec résultats",
    "Déployé",
    "Expérimentation",
    "Idée",
]

URI_PATTERN = r"^https?://\S+$"
EMAIL_PATTERN = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"
CODE_DEPARTEMENT_PATTERN = r"^(2A|2B|[0-9]{2,3})$"
CODE_POSTAL_PATTERN = r"^[0-9]{5}$"


def split_multi_str(value: str) -> list[str]:
    return [v.strip() for v in value.split(MULTI_VALUE_SEP)]


def multi_enum(allowed: list[str]) -> pa.Check:
    """Vérifie que chaque valeur d'un champ multiple appartient à la liste donnée."""
    allowed_set = set(allowed)
    return pa.Check(
        lambda value: set(split_multi_str(value)) <= allowed_set,
        element_wise=True,
        error=f"valeurs autorisées (séparées par '{MULTI_VALUE_SEP}') : {allowed}",
    )


initiative_schema = pa.DataFrameSchema(
    {
        "titre": pa.Column(str, nullable=False, required=True),
        "description": pa.Column(str, nullable=False, required=True),
        "liens": pa.Column(
            str,
            checks=pa.Check.str_matches(URI_PATTERN),
            nullable=True,
            required=False,
        ),
        "type_initiative": pa.Column(
            str,
            checks=multi_enum(TYPE_INITIATIVE),
            nullable=False,
            required=True,
        ),
        "aleas": pa.Column(
            str,
            checks=multi_enum(ALEAS),
            nullable=False,
            required=True,
        ),
        "domaine": pa.Column(
            str,
            checks=multi_enum(DOMAINE),
            nullable=True,
            required=False,
        ),
        "type_porteur_initiative": pa.Column(
            str,
            checks=multi_enum(TYPE_PORTEUR),
            nullable=True,
            required=False,
        ),
        "nom_porteur": pa.Column(str, nullable=False, required=True),
        "localisation": pa.Column(str, nullable=False, required=True),
        "maturite": pa.Column(
            str,
            checks=pa.Check.isin(MATURITE),
            nullable=True,
            required=False,
        ),
        "commentaire": pa.Column(str, nullable=True, required=False),
        "email_createur": pa.Column(
            str,
            checks=pa.Check.str_matches(EMAIL_PATTERN),
            nullable=False,
            required=True,
        ),
    },
    strict=True,
    coerce=True,
    name="initiative",
)
