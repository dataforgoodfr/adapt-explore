import json

from common.raw_store import upload_to_s3
from common.settings import S3_BUCKET

data = {
    "initiative_id": "test_123",
    "name": "Test upload S3",
    "status": "success"
}

key = upload_to_s3(
    bucket=S3_BUCKET,
    folder="test",
    filename="test.json",
    data=json.dumps(data),
    content_type="application/json"
)

print(f"Fichier envoyé dans S3 : {key}")