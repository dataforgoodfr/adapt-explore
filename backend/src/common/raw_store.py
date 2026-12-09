import boto3
import json
from common.contracts import RawBatch
from common.setting import S3_ENDPOINT_URL, S3_ACCESS_KEY, S3_SECRET_KEY, S3_BUCKET

S3_CLIENT = boto3.client(
    service_name='s3',
    endpoint_url=S3_ENDPOINT_URL,  
    aws_access_key_id=S3_ACCESS_KEY,   
    aws_secret_access_key=S3_SECRET_KEY
)

def upload_raw_batch(batch: RawBatch, run_id: str, started_at: str) -> str:
    """
    Ecris le contenu des RawBatch dans S3.
    """
    url = batch.meta["url"]
    source_name = batch.meta["source"]
    filename = url.split("/")[-1]
    key = f"raw/{source_name}/{started_at}/{run_id}/{filename}"        

    S3_CLIENT.put_object(
        Bucket=S3_BUCKET,
        Key=key,
        Body=batch.records,
        Metadata=batch.meta
    )
    return key

def upload_manifest(source_name: str, started_at: str, run_id: str, uploaded_keys: list[str]) -> None:
    """
    Ecris le manifest dans S3.
    """
    if not uploaded_keys:
        print("No keys were uploaded, skipping manifest generation.")
        return
    key = f"raw/{source_name}/{started_at}/{run_id}/_manifest.json"
    manifest_data = json.dumps({"uploaded_keys": uploaded_keys}, indent=2)
    S3_CLIENT.put_object(
        Bucket=S3_BUCKET,
        Key=key,
        Body=manifest_data
    )
