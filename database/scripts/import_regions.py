
import os
import requests
import psycopg2
import gzip
import json
from dotenv import load_dotenv
from psycopg2.extras import execute_values



URL = "https://contours-administratifs-files.data.gouv.fr/2025/geojson/regions-100m.geojson.gz"

def get_regions():
    response = requests.get(URL, timeout=120)

    content = gzip.decompress(response.content)
    data = json.loads(content)

    return data["features"]

def transform_regions(regions):
    rows = []

    for feature in regions:
        properties = feature["properties"]

        nom = properties["nom"]
        code = properties["code"]
        geometrie = feature["geometry"]

        rows.append((
            nom,
            code,
            json.dumps(geometrie)
        ))

    return rows


def import_regions(conn):
    regions = get_regions()
    rows = transform_regions(regions)

    with conn.cursor() as cur:
        for nom, code, geometrie in rows:
            # cur.execute(
            #     """
            #     INSERT INTO regions (nom, code_region, geometrie)
            #     VALUES (%s, %s, %s::jsonb)
            #     """,
            #     (nom, code, geometrie)
            # )
            cur.execute(
                """
                INSERT INTO regions (nom, code_region, geometrie)
                VALUES (%s, %s, %s::jsonb)
                RETURNING geometrie->>'type'
                """,
                (nom, code, geometrie)
            )

            print(nom, cur.fetchone())

    print(f"{len(rows)} régions importées.")
