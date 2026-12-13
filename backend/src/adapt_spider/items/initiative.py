
import scrapy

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
