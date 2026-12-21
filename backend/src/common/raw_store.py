import json
from typing import Any
from urllib.parse import urlparse

import boto3

from common.contracts import RawBatch
from common.setting import S3_ACCESS_KEY, S3_BUCKET, S3_ENDPOINT_URL, S3_SECRET_KEY

S3_CLIENT = boto3.client(
    service_name='s3',
    endpoint_url=S3_ENDPOINT_URL,
    aws_access_key_id=S3_ACCESS_KEY,
    aws_secret_access_key=S3_SECRET_KEY
)

def build_provenance(url: str, source_name: str, started_at: str) -> dict:
    """
    Déduit la provenance à partir de la seule URL.
    """
    parsed = urlparse(url)
    return {
        "source": source_name, # ex: CSV
        "site": parsed.hostname, # ex: data.ademe.fr
        "api_url": f"{parsed.scheme}://{parsed.netloc}{parsed.path}", # URL sans paramètres
        "fetched_at": started_at,
    }

def convert_raw_data(donnee: str | bytes | dict | list | Any, content_type: str | None = None) -> tuple[bytes, str]:
    """
    Convertit n'importe quel type d'entrée en octets (bytes) et déduit son Content-Type.
    (Fonction reprise de la PR #62 : les objets Python ne sont pas acceptés tels quels par S3.)
    """
    # Cas 1 : Données déjà en binaire (ex: PDF, image, parquet)
    if isinstance(donnee, bytes):
        return donnee, content_type or "application/octet-stream"

    # Cas 2 : Dictionnaire ou liste Python -> conversion automatique en JSON
    if isinstance(donnee, (dict, list)):
        corps_json = json.dumps(donnee, ensure_ascii=False, indent=2).encode("utf-8")
        return corps_json, content_type or "application/json; charset=utf-8"

    # Cas 3 : Chaîne de caractères (ex: HTML, XML, CSV, texte brut)
    if isinstance(donnee, str):
        type_deduit = content_type
        if not type_deduit:
            extrait = donnee.lstrip()[:20].lower()
            type_deduit = (
                "text/html; charset=utf-8"
                if extrait.startswith(("<!doctype", "<html"))
                else "text/plain; charset=utf-8"
            )
        return donnee.encode("utf-8"), type_deduit

    # Cas 4 : Autre type sérialisable (ex: int, float, objet avec __str__)
    return str(donnee).encode("utf-8"), content_type or "text/plain; charset=utf-8"

def upload_raw_batch(batch: RawBatch, run_id: str, started_at: str) -> str:
    """
    Ecris le contenu des RawBatch dans S3.
    """
    url = batch.meta["url"]
    source_name = batch.meta["source"]
    filename = url.split("/")[-1]
    key = f"{source_name}/{started_at}/{run_id}/{filename}"

    # Les objets Python (dict, list...) ne passent pas tels quels dans S3 : on les convertit en bytes
    corps, content_type = convert_raw_data(batch.records)

    # boto3 exige des métadonnées uniquement en strings
    meta_str = {cle: str(valeur) for cle, valeur in batch.meta.items()}

    S3_CLIENT.put_object(
        Bucket=S3_BUCKET,
        Key=key,
        Body=corps,
        ContentType=content_type,
        Metadata=meta_str
    )
    return key

def upload_manifest(source_name: str, started_at: str, run_id: str, uploaded_keys: list[str], url: str) -> None:
    """
    Ecris le manifest dans S3.
    """
    if not uploaded_keys:
        raise ValueError("Aucun fichier envoyé : le manifest n'est pas écrit")
    
    key = f"{source_name}/{started_at}/{run_id}/_manifest.json"
    manifest = {
            "uploaded_keys": uploaded_keys,
            "provenance": build_provenance(url, source_name, started_at),
        }   
    S3_CLIENT.put_object(
        Bucket=S3_BUCKET,
        Key=key,
        Body=json.dumps(manifest, indent=2, ensure_ascii=False),
        ContentType="application/json; charset=utf-8",
    )
>>>>>>> main
