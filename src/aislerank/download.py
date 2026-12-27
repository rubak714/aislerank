"""Fetch the public files once and refuse them if a single byte is different."""

import hashlib
import shutil
import tarfile
import urllib.request
from pathlib import Path

FOLDER = Path("downloads")
ESCI = (
    "https://media.githubusercontent.com/media/amazon-science/esci-data/main/"
    "shopping_queries_dataset/shopping_queries_dataset_"
)
FILES = {
    "examples.parquet": (
        ESCI + "examples.parquet",
        "4a735b693b4a424a6fc67f5be6e4c811495c488bbf66d02a602d308b2744263a",
    ),
    "products.parquet": (
        ESCI + "products.parquet",
        "25124442d064d64b26f74082d6fa09438d679efc0c183cf28d19064a2b65a265",
    ),
    "minilm.tar.gz": (
        "https://chroma-onnx-models.s3.amazonaws.com/all-MiniLM-L6-v2/onnx.tar.gz",
        "913d7300ceae3b2dbc2c50d1de4baacab4be7b9380491c27fab7418616a16ec3",
    ),
}


def fetch(name: str) -> Path:
    path = FOLDER / name
    if path.exists():
        return path
    url, expected = FILES[name]
    FOLDER.mkdir(exist_ok=True)
    partial = path.with_suffix(".part")
    print(f"Downloading {name}")
    with urllib.request.urlopen(url) as response, partial.open("wb") as file:
        shutil.copyfileobj(response, file)
    with partial.open("rb") as file:
        found = hashlib.file_digest(file, "sha256").hexdigest()
    if found != expected:
        partial.unlink()
        raise ValueError(f"{name} is not the file this project was built with")
    partial.rename(path)
    return path


def fetch_model() -> Path:
    folder = FOLDER / "minilm"
    if not folder.exists():
        with tarfile.open(fetch("minilm.tar.gz")) as archive:
            archive.extractall(folder, filter="data")
    return folder / "onnx"
