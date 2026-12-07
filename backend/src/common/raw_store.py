import boto3
from common.contracts import RawBatch
from common.setting import S3_ENDPOINT_URL, S3_ACCESS_KEY, S3_SECRET_KEY, S3_BUCKET


S3_CLIENT = boto3.client(
    service_name='s3',
    endpoint_url=S3_ENDPOINT_URL,  
    aws_access_key_id=S3_ACCESS_KEY,   
    aws_secret_access_key=S3_SECRET_KEY
)

def upload_raw_batch(batch: RawBatch, source_name: str) -> None:
    """
    Ecris le contenu des RawBatch dans S3.
    """
    bucket = S3_BUCKET
    url = batch.meta.get("url")
    timestamp = batch.meta.get("timestamp")
    key = source_name + '_' + url + '_' + timestamp
    
    if not bucket:
        raise ValueError("Attention, pas de bucket.")
    

    S3_CLIENT.put_object(
        Bucket=bucket,
        Key=key,
        Body=batch.records,
        Metadata={
            "url": batch.meta.get("url"),
            "timestamp": batch.meta.get("timestamp")
        }
    )
