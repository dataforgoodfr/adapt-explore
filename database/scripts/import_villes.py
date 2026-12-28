
import os
import requests
import psycopg2
import gzip
import json
from dotenv import load_dotenv
from psycopg2.extras import execute_values


API_URL = (
    "https://geo.api.gouv.fr/villes?"
    "fields=nom,code,codeDepartement,codesPostaux"
    "&format=geojson"
    "&geometry=centre"
)

def get_villes(code_departement):
    url = f"https://geo.api.gouv.fr/departements/{code_departement}/communes"

    response = requests.get(
        url,
        params={
            "fields": "nom,code,codeDepartement,codesPostaux",
            "format": "geojson",
            "geometry": "centre"
        },
        timeout=120
    )

    response.raise_for_status()

    return response.json()["features"]

def transform_villes(villes):
    rows = []

    for feature in villes:
        properties = feature["properties"]

        nom = properties["nom"]
        code_insee = properties["code"]
        code_departement = properties["codeDepartement"]
        code_postaux = properties["codesPostaux"]

        geometrie = feature["geometry"]
        longitude, latitude = geometrie["coordinates"]

        rows.append((
            nom,
            code_insee,
            code_postaux,
            code_departement,
            longitude,
            latitude
        ))

    return rows



def import_villes(conn):

    with conn.cursor() as cur:
        cur.execute("SELECT id, code_departement FROM departements")
        departements = cur.fetchall()

        for id_departement, code_departement in departements:

            villes = get_villes(code_departement)
            rows = transform_villes(villes)


            for nom, code_insee, codes_postaux, code_departement, longitude, latitude in rows:

                code_postal = codes_postaux[0] if codes_postaux else None
                cur.execute(
                    """
                    INSERT INTO villes (nom, code_insee, code_postal, geometrie, id_departement)
                    VALUES (%s, %s, %s, point(%s, %s), %s)
                    """,
                    (nom, code_insee, code_postal, longitude, latitude, id_departement)
                )

    print(f"{len(rows)} villes traités.")
