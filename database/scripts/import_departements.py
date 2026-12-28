
import os
import requests
import psycopg2
import gzip
import json
from dotenv import load_dotenv
from psycopg2.extras import execute_values


URL = "https://contours-administratifs-files.data.gouv.fr/2025/geojson/departements-100m.geojson.gz"

def get_departements():
    response = requests.get(URL, timeout=120)

    content = gzip.decompress(response.content)
    data = json.loads(content)

    return data["features"]


def transform_departements(departements):
    rows = []

    for feature in departements:
        properties = feature["properties"]

        nom = properties["nom"]
        code = properties["code"]
        code_region = properties["region"]
        geometrie = feature["geometry"]

        rows.append((
            nom,
            code,
            code_region,
            json.dumps(geometrie)
        ))

    return rows


def import_departements(conn):
    rows = transform_departements(get_departements())

    with conn.cursor() as cur:
        cur.execute("SELECT id, code_region FROM regions")
        regions = {
            code_region: id_region
            for id_region, code_region in cur.fetchall()
        }

        for nom, code, code_region, geometrie in rows:
            id_region = regions.get(code_region)

            if id_region is None:
                print(f"Région introuvable pour {nom} ({code})")
                continue

            cur.execute(
                """
                INSERT INTO departements (nom, code_departement, id_region, geometrie)
                VALUES (%s, %s, %s, %s::jsonb)
                """,
                (nom, code, id_region, geometrie)
            )

    print(f"{len(rows)} départements traités.")
