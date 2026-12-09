import boto3
import json

from common.settings import (
    S3_ENDPOINT_URL,
    S3_ACCESS_KEY,
    S3_SECRET_KEY,
    S3_BUCKET
)


s3_client = boto3.client(
    "s3",
    endpoint_url=S3_ENDPOINT_URL,
    aws_access_key_id=S3_ACCESS_KEY,
    aws_secret_access_key=S3_SECRET_KEY
)


def upload_to_s3(bucket, folder, filename, data, content_type):
    """
    Fonction générique pour enregistrer des données dans S3.
    Enregistrer dans des sous dossier, un fichier par url d'initiative
    """

    key = f"{folder.strip('/')}/{filename}"

    s3_client.put_object(
        Bucket=bucket,
        Key=key,
        Body=data,
        ContentType=content_type
    )
