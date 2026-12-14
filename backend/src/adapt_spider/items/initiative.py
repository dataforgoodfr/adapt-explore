import scrapy
from typing import Annotated, Literal, Optional, Union
from pydantic import BaseModel, Field


class LocalisationGenerale(BaseModel):
    categorie: Literal["generale"] = "generale"
    niveau: Literal["etranger", "pays", "region", "departement", "epci", "zone_geographique"]
    libelle: str
    code_officiel: Optional[str] = None


class LocalisationPrecise(BaseModel):
    categorie: Literal["precise"] = "precise"
    libelle: Optional[str] = None
    commune: Optional[str] = None
    code_postal: Optional[str] = None
    code_departement: Optional[str] = None
    coords: Optional[tuple[float, float]] = Field(
        default=None, description="[lat, lng]"
    )


LocalisationItem = Annotated[
    Union[LocalisationGenerale, LocalisationPrecise],
    Field(discriminator="categorie")
]


class InitiativeItem(scrapy.Item):
    nom = scrapy.Field()
    type_initiative = scrapy.Field()
    description = scrapy.Field()
    url_externe = scrapy.Field()
    lien_ressource = scrapy.Field()
    image_url = scrapy.Field()
    aleas = scrapy.Field()
    type_porteur_initiative = scrapy.Field()
    domaine = scrapy.Field()

    # Remplace lat, lng et localisation
    localisations = scrapy.Field()

    email = scrapy.Field()
    contact = scrapy.Field()
    date = scrapy.Field()
    page_text = scrapy.Field()

    scraping_status = scrapy.Field()
    scraping_error = scrapy.Field()
    source = scrapy.Field()