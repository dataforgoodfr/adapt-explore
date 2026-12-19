import logging
import os

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine

from common.raw_store import s3_connect

from .validation import initiative_schema

logger = logging.getLogger("raw_logger")

load_dotenv()


class CSVLoader:
    """
    Récupère des fichiers CSV depuis le stockage s3, les valide puis les charges dans la base Postges
    """

    s3 = s3_connect()
    engine = create_engine(os.environ["YOYO_DB"])

    def __init__(self, bucket):
        self.bucket = bucket

    def get_csv(self, csv_file: str) -> pd.DataFrame:
        """
        Récupère le contenu du fichier CSV déposé dans le s3 et renvoie un dataframe pandas
        """
        try:
            csv_content = self.s3.get_object(Bucket=self.bucket, Key=csv_file)["Body"]
        except Exception:
            logger.exception(f"Cannot retrieve content for file {csv_file}")

        return pd.read_csv(csv_content)

    def load(self, csv_list: list | None = None):
        """
        Insère les données des fichiers CSV dans la base
        """

        # Si aucune liste n'est fourni on charge le fichier le plus récent
        if not csv_list:
            if not (
                files_list := self.s3.list_objects(Bucket=self.bucket).get("Contents")
            ):
                csv_list = []
            else:
                files_list.sort(key=lambda x: x["LastModified"])
                csv_list = [files_list[-1]["Key"]]

        for csv_file in csv_list:
            df = self.get_csv(csv_file)

            # Valide les données du fichier CSV
            initiative_schema.validate(df)

            try:
                df.to_sql("initiatives", self.engine, if_exists="append", index=False)
            except Exception:
                logger.exception("Error when inserting data:")

            logger.info(f"Loaded {df.shape[0]} in the database")

    def update(self):
        """
        TODO methode pour la mise à jour des données via CSV
        """
