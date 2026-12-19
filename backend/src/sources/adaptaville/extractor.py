
import scrapy

from collections import defaultdict

from scrapy import signals
from scrapy_playwright.page import PageMethod

from rich.progress import (
    Progress,
    SpinnerColumn,
    BarColumn,
    TextColumn,
    TaskProgressColumn,
    TimeElapsedColumn,
)

from common.setting import SPIDER_SETTINGS
class AdaptavilleSpider(scrapy.Spider):

    name = "adaptaville"
    allowed_domains = ["adaptaville.fr"]
    start_url = "https://www.adaptaville.fr/carte"

    custom_settings = SPIDER_SETTINGS

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.progress = None
        self.progress_task = None
        self.progress_started = False

    # -------------------
    # Rich progress
    # -------------------
    @classmethod
    def from_crawler(cls, crawler, *args, **kwargs):
        spider = super().from_crawler(
            crawler, *args, **kwargs
        )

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

    def start_progress(self, total):

        if self.progress is None or self.progress_started:
            return

        self.progress.start()
        self.progress_started = True

        self.progress_task = self.progress.add_task(
            "Scraping Adaptaville",
            total=total,
        )

    def advance_progress(self):
        if (
            self.progress is not None
            and self.progress_task is not None
        ):
            self.progress.advance(self.progress_task)

    # -------------------
    # Load Leaflet map
    # -------------------
    async def start(self):

        yield scrapy.Request(
            url=self.start_url,
            callback=self.parse_map,
            errback=self.handle_error,
            meta={
                "playwright": True,
                "playwright_page_methods": [
                    PageMethod(
                        "wait_for_function",
                        """() => window.map &&
                        typeof window.map.eachLayer === 'function'""",
                        timeout=50000,
                    ),
                    PageMethod(
                        "evaluate",
                        """() => {
                            const markers = [];

                            window.map.eachLayer(layer => {
                                if (!(layer instanceof L.Marker)) return;

                                const popup = layer.getPopup();
                                if (!popup) return;

                                const html = popup.getContent();

                                const doc = new DOMParser()
                                    .parseFromString(html, "text/html");

                                const titleElement = doc.querySelector("a");

                                const rawHref =
                                    titleElement?.getAttribute("href");

                                const localisation =
                                    doc.body?.innerText
                                        ?.split("\\n")
                                        .map(x => x.trim())
                                        .filter(Boolean)[1] || null;

                                markers.push({
                                    nom: titleElement?.textContent?.trim() || null,
                                    url: rawHref
                                        ? new URL(
                                            rawHref,
                                            window.location.href
                                        ).href
                                        : null,
                                    localisation: localisation,
                                    lat: layer.getLatLng().lat,
                                    lng: layer.getLatLng().lng,
                                });
                            });

                            return markers;
                        }"""
                    ),
                ],
            },
        )

    # -------------------
    # Extract Leaflet markers
    # -------------------
    def parse_map(self, response):

        page_methods = response.meta.get(
            "playwright_page_methods", []
        )

        if len(page_methods) < 2:
            raise ValueError(
                "Playwright page methods were not executed"
            )

        markers = page_methods[1].result or []
        self.logger.info(
            "Extracted %d markers from map",
            len(markers),
        )

        markers_by_url = defaultdict(list)

        for marker in markers:
            url = marker.get("url")

            if url:
                markers_by_url[url].append(marker)

        unique_urls = len(markers_by_url)

        self.logger.info(
            "Found %d unique URLs for %d markers",
            unique_urls,
            sum(len(m) for m in markers_by_url.values()),
        )

        self.start_progress(unique_urls)

        for url, associated_markers in markers_by_url.items():

            yield scrapy.Request(
                url=url,
                callback=self.parse_detail,
                errback=self.handle_error,
                cb_kwargs={
                    "markers": associated_markers
                },
                meta={
                    "playwright": True,
                },
            )
            #break # REMOVE (just for testing)

    # -------------------
    # Extract raw detail page
    # -------------------
    def parse_detail(self, response, markers):

        yield {
            "source": self.name,
            "stage": "detail",
            "url": response.url,
            "html": response.text,
            "markers": markers,
            "scraping_status": "success",
            "scraping_error": None,
        }

        self.advance_progress()

    # -------------------
    # Handle download errors
    # -------------------
    def handle_error(self, failure):

        request = failure.request

        stage = request.meta.get(
            "adaptaville_stage", "map"
        )

        markers = (
            request.cb_kwargs.get("markers", [])
            if request.cb_kwargs
            else []
        )

        self.logger.error(
            "Request failed (%s): %s",
            stage,
            request.url,
        )

        yield {
            "source": self.name,
            "stage": stage,
            "url": request.url,
            "html": None,
            "markers": markers,
            "scraping_status": "failed",
            "scraping_error": str(failure.value),
        }

        if stage == "detail":
            self.advance_progress()

    # -------------------
    # Spider closed
    # -------------------
    def spider_closed(self, spider, reason):

        if self.progress_started:
            self.progress.stop()

        self.logger.info(
            "Adaptaville spider closed: %s",
            reason,
        )
