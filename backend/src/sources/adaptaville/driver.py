import requests
import logging

from pathlib import Path

from scrapy import signals
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings

from common.base import BaseDriver
from common.contracts import RawBatch

from .extractor import AdaptavilleSpider
from .validation import validate_config


logger = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parents[2]
RAW_DATA_DIR = ROOT / "data" / "raw"
PROCESSED_DATA_DIR = ROOT / "data" / "processed"

class AdaptavilleDriver(BaseDriver):

    def validate_config(self, config: dict) -> None:
        validate_config(config)

    def fetch(self, config: dict, since: str | None = None):

        self.validate_config(config)

        # Create data directories (S3 CONNECTION NOT IMPLEMENTED YET)
        RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
        PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

        raw_records = []
        def collect_item(item, response, spider):
            raw_records.append(dict(item))

        settings = get_project_settings()
        process = CrawlerProcess(settings=settings)
        crawler = process.create_crawler(AdaptavilleSpider)
        crawler.signals.connect(collect_item, signal=signals.item_scraped)

        process.crawl(
            crawler,
            start_url=config.get(
                "start_url",
                "https://www.adaptaville.fr/carte",
            ),
        )

        process.start()

        logger.info(
            "Adaptaville: collected %d raw records",
            len(raw_records),
        )

        batch_size = config.get("batch_size", 50)

        for start in range(0, len(raw_records), batch_size):
            yield RawBatch(
                records=raw_records[start:start + batch_size],
                meta={
                    "source": "adaptaville",
                    "batch_index": start // batch_size,
                    "batch_size": batch_size,
                },
            )

    def healthcheck(self, config: dict) -> bool:
        self.validate_config(config)

        url = config.get(
            "start_url",
            "https://www.adaptaville.fr/carte",
        )

        try:
            response = requests.get(
                url,
                timeout=10,
            )
            response.raise_for_status()
            return True

        except requests.RequestException as exc:
            logger.warning(
                "Adaptaville healthcheck failed: %s",
                exc,
            )
            return False