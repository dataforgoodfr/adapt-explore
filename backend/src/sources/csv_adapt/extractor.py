import logging
import os

import pandas as pd
from dotenv import load_dotenv
from pandera.errors import SchemaErrors
from sqlalchemy import create_engine

from common.raw_store import S3_CLIENT

from .validation import initiative_schema

logger = logging.getLogger("main_logger")

load_dotenv()


class CSVLoader:
    """
    Récupère des fichiers CSV depuis le stockage s3, les valide puis les charges dans la base Postges
    """

    s3 = S3_CLIENT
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
            return pd.DataFrame()

        return pd.read_csv(csv_content)

    def load(self, csv_paths: list):
        """
        Insère les données des fichiers CSV dans la base
        """
        validation_errors = []

        for csv_file in csv_paths:
            if (df := self.get_csv(csv_file)).empty:
                continue

            try:
                # Valide les données du fichier CSV
                initiative_schema.validate(df, lazy=True)
            except SchemaErrors as err:
                validation_errors.append((err.message, err.failure_cases))
                continue

            try:
                df.to_sql("initiatives", self.engine, if_exists="append", index=False)
            except Exception:
                logger.exception("Error when inserting data:")

            logger.info(f"Loaded {df.shape[0]} in the database")

        return validation_errors

    def update(self):
        """
        TODO methode pour la mise à jour des données via CSV
        """
