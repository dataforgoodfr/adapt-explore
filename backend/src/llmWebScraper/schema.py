#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Nov 20 08:37:09 2026

@author: pierre
"""

from typing import Literal
from pydantic import BaseModel, EmailStr, Field, HttpUrl, model_validator

TypeInitiative = Literal[
    "adaptation",
    "attenuation",
    "sensibilisation",
]

Alea = Literal[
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

Domaine = Literal[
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

TypePorteur = Literal[
    "Collectivité territoriale",
    "Entreprise porteuse",
    "Association/Fédération",
    "Acteur de la recherche",
    "Porteur mixte",
    "État et opérateur public",
    "Autre",
]

Maturite = Literal[
    "Déployé et évalué avec résultats",
    "Déployé",
    "Expérimentation",
    "Idée",
]


class Localisation(BaseModel):
    pays: str = Field(..., description="Nom du pays (ex : France, Belgique, Suisse)")
    code_departement: str | None = Field(
        default=None,
        pattern=r"^(2A|2B|[0-9]{2,3}) - .+$",
    )
    code_postal: str | None = Field(
        default=None,
        pattern=r"^[0-9]{5}$",
    )

    #@model_validator(mode="after")
    #def valider_france(self) -> "Localisation":
    #    if self.pays == "France":
    #        if not self.code_departement or not self.code_postal:
    #            raise ValueError(
    #                "code_departement et code_postal sont obligatoires pour la France."
    #            )
    #    return self


class FicheInitiative(BaseModel):
    titre_initiative: str = Field(..., title="Titre de l'initiative")
    description_initiative: str = Field(..., title="Description de l'initiative")
    lien_ressource: HttpUrl | None = None
    type_initiative: list[TypeInitiative] = Field(..., min_length=1)
    aleas: list[Alea] = Field(..., min_length=1)
    domaine: list[Domaine] | None = None
    type_porteur: list[TypePorteur] | None = None
    nom_porteur: str
    localisation: Localisation
    maturite: Maturite | None = None
    commentaire: str | None = None
    email_createur: EmailStr | None = None
