import json
import logging
from typing import Any

import boto3
from botocore.client import Config
from botocore.exceptions import BotoCoreError, ClientError

from common import settings

logger = logging.getLogger("adaptaville")


def createS3Client():
    """Initialise la connexion au stockage S3 (RustFS en local ou Cellar en prod)."""
    return boto3.client(
        "s3",
        endpoint_url=settings.S3_ENDPOINT_URL,
        aws_access_key_id=settings.S3_ACCESS_KEY,
        aws_secret_access_key=settings.S3_SECRET_KEY,
        config=Config(signature_version="s3v4"),
    )


def verifyBucket(client_s3, nom_bucket: str) -> bool:
    """Vérifie que le bucket existe sur le serveur S3, sinon le crée."""
    try:
        client_s3.head_bucket(Bucket=nom_bucket)
        return True
    except ClientError as erreur:
        code_erreur = erreur.response.get("Error", {}).get("Code")
        if code_erreur in ("404", "NoSuchBucket"):
            logger.info(
                f"Bucket '{nom_bucket}' introuvable. Création en cours..."
            )
            client_s3.create_bucket(Bucket=nom_bucket)
            return True
        logger.error(
            f"Erreur d'accès au bucket '{nom_bucket}' : {erreur}"
        )
        return False


def _preparer_contenu(
    donnee: str | bytes | dict | list | Any,
    content_type: str | None = None,
) -> tuple[bytes, str]:
    """Convertit n'importe quel type d'entrée en octets (bytes) et déduit son Content-Type."""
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


def enregistrer_raw_data(
    donnee: str | bytes | dict | list | Any,
    cle_objet: str,
    content_type: str | None = None,
    bucket: str | None = None,
    client_s3=None,
) -> str | None:
    """Enregistre une donnée brute de n'importe quel format dans le bucket S3.

    Args:
        donnee: La donnée à sauvegarder (str, bytes, dict, list...).
        cle_objet: Chemin cible dans le bucket (ex: 'adaptaville/fiche_288.html').
        content_type: Type MIME optionnel (ex: 'text/csv', 'application/pdf').
                      Déduit automatiquement s'il n'est pas fourni.
        bucket: Nom du bucket cible (par défaut settings.S3_BUCKET).
        client_s3: Client boto3 existant (créé automatiquement si None).

    Returns:
        L'URI S3 complète (ex: 's3://raw/adaptaville/fiche_288.html') ou None en cas d'erreur.
    """
    if donnee is None:
        logger.warning(f"Donnée vide (None) ignorée pour la clé '{cle_objet}'.")
        return None

    bucket_cible = bucket or settings.S3_BUCKET
    client = client_s3 or createS3Client()
    cle_propre = cle_objet.lstrip("/")

    try:
        corps_bytes, mime_final = _preparer_contenu(donnee, content_type)

        client.put_object(
            Bucket=bucket_cible,
            Key=cle_propre,
            Body=corps_bytes,
            ContentType=mime_final,
        )
        return f"s3://{bucket_cible}/{cle_propre}"

    except (TypeError, ValueError) as erreur_conversion:
        logger.error(
            f"Impossible de sérialiser la donnée pour '{cle_propre}' : {erreur_conversion}"
        )
    except ClientError as erreur_s3:
        code = erreur_s3.response.get("Error", {}).get("Code", "Inconnu")
        logger.error(
            f"Erreur S3 ({code}) lors de l'envoi vers '{bucket_cible}/{cle_propre}' : {erreur_s3}"
        )
    except BotoCoreError as erreur_reseau:
        logger.error(
            f"Erreur de connexion S3 pour '{bucket_cible}/{cle_propre}' : {erreur_reseau}"
        )
    except Exception as erreur_inattendue:
        logger.exception(
            f"Erreur inattendue lors de l'enregistrement de '{cle_propre}' : {erreur_inattendue}"
        )

    return None