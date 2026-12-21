
import subprocess

def run(command: list[str]) -> None:
    print(f"\n>>> {' '.join(command)}")
    subprocess.run(command, check=True)


def main():
    # Install Playwright Chromium
    run(["uv", "run", "playwright", "install", "chromium"])

    # Download French spaCy model
    run([
        "uv", "run", "python",
        "-m", "spacy", "download",
        "fr_core_news_sm",
    ])

if __name__ == "__main__":
    main()
