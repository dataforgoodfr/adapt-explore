import uuid
from datetime import datetime, timezone
from .driver import CsvDriver
from common.raw_store import upload_raw_batch, upload_manifest

def run(url: str):
    config = {"url": url, "source": "CSV"}
    
    driver = CsvDriver()
    driver.validate_config(config)
    
    run_id = str(uuid.uuid4()) # ex: f47ac10b-58cc-4372-a567-01dcbd305780
    started_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H%M%SZ")    
    uploaded_keys = []
    for batch in driver.fetch(config):
        key = upload_raw_batch(batch, run_id, started_at)
        uploaded_keys.append(key)
    
    upload_manifest(config["source"], started_at, run_id, uploaded_keys)
    
    print(f"Done! Manifest uploaded to S3.")
