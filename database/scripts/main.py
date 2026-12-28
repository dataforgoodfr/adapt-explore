from import_regions import import_regions
from import_departements import import_departements
from import_villes import import_villes

import os
import psycopg

def get_connection():
    return psycopg.connect(os.getenv("YOYO_DB"))

def main():
    conn = get_connection()

    try:
        import_regions(conn)
        import_departements(conn)
        import_villes(conn)
        conn.commit()

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    main()

