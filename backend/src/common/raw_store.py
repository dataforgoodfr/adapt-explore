import logging

import boto3
from botocore.exceptions import ClientError
from dotenv import load_dotenv

from common.setting import S3_ACCESS_KEY, S3_ENDPOINT_URL, S3_SECRET_KEY

logger = logging.getLogger("raw_logger")
logger.setLevel(logging.INFO)
console_handler = logging.StreamHandler()

logger.addHandler(console_handler)

formatter = logging.Formatter(
    "{asctime} - {levelname} - {message}",
    style="{",
    datefmt="%Y-%m-%d %H:%M",
)
console_handler.setFormatter(formatter)


def s3_connect():
    """
    Renvoie la connection au s3 pour la récupération ou le stockage des fichiers
    """
    load_dotenv()
    try:
        s3 = boto3.client(
            "s3",
            endpoint_url=S3_ENDPOINT_URL,
            aws_access_key_id=S3_ACCESS_KEY,
            aws_secret_access_key=S3_SECRET_KEY,
        )
        # Vérifie la connexion en récupérant la liste des buckets
        s3.list_buckets()
    except ClientError:
        logger.exception("Cannot connect to s3")
        return None
    logger.info("s3 connected")
    return s3
