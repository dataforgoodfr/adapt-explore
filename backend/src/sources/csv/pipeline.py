
from common.setting import S3_BUCKET

from .extractor import CSVLoader


def run():
    """
    Lance l'import de fichier CSV
    Par défaut tente d'insérer le fichier le plus récent dans la base
    """
    CSVLoader(S3_BUCKET).load()


if __name__ == "__main__":
    run()
