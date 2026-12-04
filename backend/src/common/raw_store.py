import boto3
from common.contracts import RawBatch
from common.setting import S3_ENDPOINT_URL, S3_ACCESS_KEY, S3_SECRET_KEY


S3_CLIENT = boto3.client(
    's3',
    endpoint_url=S3_ENDPOINT_URL,  
    aws_access_key_id=S3_ACCESS_KEY,   
    aws_secret_access_key=S3_SECRET_KEY
)

def upload_raw_batch(batch: RawBatch, source_name: str) -> None:
    """
    Uploads the bytes from a RawBatch to S3.
    
    Args:
        batch: The RawBatch containing the content and metadata.
        source_name: The name of the source (e.g., 'CSV').
    """
    bucket = batch.meta.get("bucket")
    key = batch.meta.get("key")
    
    if not bucket or not key:
        raise ValueError("Metadata must contain 'bucket' and 'key' for upload.")

    S3_CLIENT.put_object(
        Bucket=bucket,
        Key=key,
        Body=batch.records,
        Metadata={
            "source": source_name,
            "url": batch.meta.get("url"),
            "timestamp": batch.meta.get("timestamp")
        }
    )
