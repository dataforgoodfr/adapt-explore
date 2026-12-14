import scrapy
from typing import Literal, Optional, Union
from pydantic import BaseModel, Field

class InitiativeItem(scrapy.Item):

    nom = scrapy.Field()
    lat = scrapy.Field()
    lng = scrapy.Field()

    type_initiative = scrapy.Field()
    description = scrapy.Field()
    url_externe = scrapy.Field()
    lien_ressource = scrapy.Field()
    image_url = scrapy.Field()
    aleas = scrapy.Field()
    type_porteur_initiative = scrapy.Field()

    domaine = scrapy.Field()
    localisation = scrapy.Field()
    email = scrapy.Field()
    contact = scrapy.Field()
    date = scrapy.Field()
    page_text = scrapy.Field()

    scraping_status = scrapy.Field()
    scraping_error = scrapy.Field()

    source = scrapy.Field()


class LocalisationGenerale(BaseModel):
    categorie: Literal["generale"] = "generale"
    niveau: Literal["etranger", "pays", "region", "departement", "epci", "zone_geographique"]
    libelle: str  # ex: "Île-de-France", "Bassin de la Seine", "France"
    code_officiel: Optional[str] = None  # ex: "11" (INSEE région), "75 - Paris"

class LocalisationPrecise(BaseModel):
    categorie: Literal["precise"] = "precise"
    libelle: Optional[str] = None  # ex: "École maternelle Emeriau", "Grenoble"
    commune: Optional[str] = None
    code_postal: Optional[str] = None
    code_departement: Optional[str] = None
    coords: Optional[tuple[float, float]] = Field(
        default=None, description="[lat, lng]"
    )

# Union discriminée : Python/Pydantic sait automatiquement quel type instancier
LocalisationItem = Union[LocalisationGenerale, LocalisationPrecise]
