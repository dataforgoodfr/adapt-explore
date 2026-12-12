
import os
import requests
import psycopg2

from dotenv import load_dotenv
from psycopg2.extras import execute_values


load_dotenv()


API_URL = (
    "https://geo.api.gouv.fr/communes?"
    "fields=nom,code,codeDepartement,codeRegion,codesPostaux"
    "&format=geojson"
    "&geometry=contour"
)


def get_communes():
    """Récupère les données de l'API Géo."""

    response = requests.get(
        API_URL,
        params=params,
        timeout=120
    )
    response.raise_for_status()

    return response.json()["features"]


def transform_communes(communes):
    """Transforme les communes au format de la table PostgreSQL."""

    rows = []

    for feature in communes:
        properties = feature["properties"]

        # Identifiants et noms
        code_insee = properties["code"]
        ville = properties["nom"]

        codes_postaux = properties.get("codesPostaux") or [None]

        code_departement = properties.get("codeDepartement")
        code_region = properties.get("codeRegion")

        departement_data = properties.get("departement") or {}
        nom_departement = departement_data.get("nom")
        departement = (
            f"{code_departement} - {nom_departement}"
            if code_departement and nom_departement
            else None
        )

        region_data = properties.get("region") or {}
        region = region_data.get("nom")
        region = (
            f"{code_region} - {nom_region}"
            if code_region and nom_region
            else None
        )


        geometry = feature["geometry"]
        geo_point = geometry["coordinates"]

        for code_postal in codes_postaux:
            rows.append((
                geo_point,
                ville,
                code_postal,
                str(region) + region,
                str(code_departement)+ departement,
                "France"
            ))

    return rows


def insert_localisations(rows):
    """Insère ou actualise les localisations dans PostgreSQL."""

    conn = psycopg2.connect(
        database=os.getenv("POSTGRES_DB"),
        user=os.getenv("POSTGRES_USER"),
        password=os.getenv("POSTGRES_PASSWORD")
    )

    query = """
        INSERT INTO localisations (
            geo_point,
            ville,
            code_postal,
            region,
            departement,
            pays
        )
        VALUES %s

        DO UPDATE SET
            geo_point = EXCLUDED.geo_point,
            ville = EXCLUDED.ville,
            region = EXCLUDED.region,
            departement = EXCLUDED.departement,
            code_departement = EXCLUDED.code_departement,
            code_region = EXCLUDED.code_region,
            pays = EXCLUDED.pays
    """

    template = """
        (
            %s::point,
            %s, %s, %s, %s, %s, %s
        )
    """

    try:
        with conn:
            with conn.cursor() as cursor:
                execute_values(
                    cursor,
                    query,
                    rows,
                    template=template,
                    page_size=1000
                )
    finally:
        conn.close()


def main():
    communes = get_communes()

    rows = transform_communes(communes)

    insert_localisations(rows)

if __name__ == "__main__":
    main()
