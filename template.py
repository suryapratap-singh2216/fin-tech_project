
from pathlib import Path

root = Path(__file__).resolve().parent

list_of_files = [
    "data/.gitkeep",
    "notebooks/01_eda.ipynb",
    "notebooks/02_model_training.ipynb",
    "notebooks/03_transformer.ipynb",
    "src/__init__.py",
    "src/preprocessing.py",
    "src/sentiment.py",
    "src/risk.py",
    "app/__init__.py",
    "app/main.py",
    "app/schemas.py",
    "frontend/dashboard.py",
    "models/.gitkeep",
    "requirements.txt",
    "README.md",
    ".gitignore"
]

for file in list_of_files:
    filepath = root / file

    filepath.parent.mkdir(parents=True, exist_ok=True)

    if not filepath.exists():
        if filepath.suffix == ".ipynb":
            filepath.write_text(
                '{"cells":[],"metadata":{},'
                '"nbformat":4,"nbformat_minor":5}',
                encoding="utf-8"
            )
        else:
            filepath.touch()

        print(f"Created: {file}")
    else:
        print(f"Already exists: {file}")
