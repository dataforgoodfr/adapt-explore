
import scrapy

from scrapy import signals

from rich.progress import (
    Progress,
    SpinnerColumn,
    BarColumn,
    TextColumn,
    TaskProgressColumn,
    TimeElapsedColumn,
)

from adapt_spider.items.initiative import InitiativeItem
from adapt_spider.processors.cerema import CeremaProcessor

class CeremaSpider(scrapy.Spider):
    name = "cerema"
    allowed_domains = ["cerema.fr"]
    start_url = "https://www.cerema.fr/fr/mots-cles/adaptation-au-changement-climatique"

    def __init__(self, *args, **kwargs):

        # Initialise Driver
        super().__init__(*args, **kwargs)

        self.processor = CeremaProcessor(logger=self.logger)
        self.progress = None
        self.progress_task = None

    # =============================
    # Rich Progress
    # =============================
    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        spider = super().from_crawler(crawler, *args, **kwargs)

        spider.progress = Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TaskProgressColumn(),
            TimeElapsedColumn(),
        )

        crawler.signals.connect(
            spider.spider_closed,
            signal=signals.spider_closed,
        )

        return spider

    # =============================
    # Load first page [0]
    # =============================
    async def start(self):
        yield scrapy.Request(
            url=f"{self.start_url}?page=0",
            callback=self.parse_list,
            errback=self.handle_error,
            cb_kwargs={"page": 0},
            meta={"playwright": True},
        )

    # =============================
    # Extract initiaive card info
    # =============================
    def parse_list(self, response, page):
        self.logger.info(f"Scraping listing page {page}: {response.url}")

        # Find number of card on website
        cards = response.css("main a.card-article")
        self.logger.info(f"Found {len(cards)} cards on page {page}")

        if not cards:
            self.logger.info("No more results. Pagination finished.")
            return

        if self.progress_task is None:
            self.progress.start()
            self.progress_task = self.progress.add_task(
                "Scraping Cerema",
                total=None,
            )

        # Elements per card
        for card in cards:
            name = card.css(".title span::text").get()
            initiative_type = card.css(".news-type::text").get()
            aleas = card.css(".news-expertise::text").get()
            date = card.css(".createdtime::text").get()
            href =  card.css("::attr(href)").get()

            if not href:
                continue

            url = response.urljoin(href)

            yield scrapy.Request(
                url=url,
                callback=self.parse_detail,
                errback=self.handle_error,
                cb_kwargs={
                    "cards": [{
                        "url": url,
                        "nom": name.strip() if name else None,
                        "type_initiative": initiative_type.strip() if initiative_type else None,
                        "aleas": aleas.strip() if aleas else None,
                        "date": date,
                        "lat": None,
                        "lng": None,
                    }]
                },
                meta={"playwright": True},
            )

        # Move to the next page
        next_page = page + 1
        next_url = f"{self.start_url}?page={next_page}"

        self.logger.info(f"Moving to listing page {next_page}")

        yield scrapy.Request(
            url=next_url,
            callback=self.parse_list,
            errback=self.handle_error,
            cb_kwargs={"page": next_page},
            meta={"playwright": True},
        )


    # =============================
    # Extract information from each page 
    # using `processor`
    # =============================
    def parse_detail(self, response, cards):
        try:
            extracted_data = self.processor.process(response.text)

            for card in cards:
                item = InitiativeItem()

                item["nom"] = card.get("nom")
                item["lat"] = card.get("lat")
                item["lng"] = card.get("lng")

                item["type_initiative"] = extracted_data.get("type_initiative") or card.get("type_initiative")
                item["description"] = extracted_data.get("description")
                item["url"] = extracted_data.get("url") or card.get("url")
                item["image_url"] = extracted_data.get("image_url")
                item["aleas"] = extracted_data.get("aleas")
                item["type_porteur_initiative"] = extracted_data.get("type_porteur_initiative")
                item["domaine"] = extracted_data.get("domaine")

                item["localisation"] = (
                    card.get("localisation")
                    or extracted_data.get("localisation")
                )

                item["email"] = extracted_data.get("email")
                item["contact"] = extracted_data.get("contact")
                item["date"] = card.get("date")
                item["page_text"] = extracted_data.get("page_text")

                item["source"] = self.name
                
                item["scraping_status"] = "success"
                item["scraping_error"] = None

                yield item

        except Exception as exc:
            self.logger.exception(
                f"Error processing detail page: {response.url}"
            )

            for card in cards:
                yield self.build_failed_item(
                    response.url,
                    card,
                    str(exc),
                )

        finally:
            self.advance_progress()

    def handle_error(self, failure):
        request = failure.request

        self.logger.error(
            f"Request failed: {request.url} - {failure.value}"
        )

        markers = request.cb_kwargs.get("markers")

        if markers:
            for marker in markers:
                yield self.build_failed_item(
                    request.url,
                    marker,
                    str(failure.value),
                )

            self.advance_progress()

    def build_failed_item(self, url, card, error):
        item = InitiativeItem()

        item["nom"] = card.get("nom")
        item["url"] = url
        item["lat"] = card.get("lat")
        item["lng"] = card.get("lng")

        item["scraping_status"] = "failed"
        item["scraping_error"] = error

        return item

    def advance_progress(self):
        if self.progress_task is not None:
            self.progress.advance(self.progress_task)

    def spider_closed(self, spider, reason):
        if self.progress is not None:
            self.progress.stop()