import argparse

from common.setting import S3_BUCKET

from .extractor import CSVLoader


def run(csv_paths: list):
    """
    Fonction principale du pipeline CSV Adapt
    """

    validation_errors = CSVLoader(S3_BUCKET).load(csv_paths)

    return validation_errors


def main():
    """
    Fonction pour l'exécution du pipeline en ligne de commande
    """
    parser = argparse.ArgumentParser()
    parser.add_argument("csv_paths", nargs="+", help="path to the file in s3")
    args = parser.parse_args()
    validation_errors = run(args.csv_paths)
    print(validation_errors)


if __name__ == "__main__":
    main()
