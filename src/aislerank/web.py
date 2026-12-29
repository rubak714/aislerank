"""The search page: type a search and compare the methods next to each other.

    pip install -e ".[web]"
    python -m aislerank.web

Then open http://localhost:8000.

Problem: a table of scores does not show what a shopper would see.
Input: the words that somebody types.
Output: three addresses. / is a page for people, /api/search gives the same results as data for
other programs, and /health tells a monitoring tool that everything is running.

Why this way: all sorting happens here on the server, so the page and the API can never disagree.
Related: keyword.py and meaning.py sort, release.py says which method is released.
To test it: pytest tests/test_web.py
"""

import hashlib
import os
import time
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Annotated

import numpy as np
import pandas as pd
import uvicorn
from fastapi import FastAPI, Query, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from aislerank.download import FOLDER
from aislerank.evaluate import TRAINED
from aislerank.keyword import KeywordIndex
from aislerank.meaning import MeaningIndex
from aislerank.release import history

PAGE = Path(__file__).parent / "page"


def load_vectors(products: dict[str, str], folder: Path | None) -> MeaningIndex:
    """Reading 19,000 products with the model takes minutes, so the vectors are saved once."""
    index = MeaningIndex({}, folder)
    model = (folder / "model.onnx").read_bytes() if folder else b"ready-made"
    # The file name depends on the model and the products. If one of them changes, the old file
    # no longer fits, and a new one is written.
    fingerprint = hashlib.sha256(model + "\n".join(products.values()).encode()).hexdigest()[:16]
    file = FOLDER / f"vectors-{fingerprint}.npy"
    if not file.exists():
        print("First start: reading all products. This takes a few minutes.", flush=True)
        FOLDER.mkdir(exist_ok=True)
        np.save(file, index.embed(list(products.values())))
    index.vectors = np.load(file)
    index.row = {pid: row for row, pid in enumerate(products)}
    return index


def load_methods(products: dict[str, str]) -> dict:
    ready = {"keyword": KeywordIndex(products)}
    trained = (TRAINED / "model.onnx").exists()
    ready["trained" if trained else "meaning"] = load_vectors(
        products, TRAINED if trained else None
    )
    return ready


@asynccontextmanager
async def load(app: FastAPI):
    pairs = pd.read_parquet("data/validation.parquet")
    app.state.products = dict(zip(pairs.product_id, pairs.text, strict=True))
    app.state.methods = load_methods(app.state.products)
    yield


app = FastAPI(title="AisleRank", lifespan=load)
app.mount("/static", StaticFiles(directory=PAGE), name="static")


@app.get("/")
def page() -> FileResponse:
    return FileResponse(PAGE / "index.html")


@app.get("/health")
def health(request: Request) -> dict:
    return {"status": "ok", "products": len(request.app.state.products), "released": history()[-1]}


@app.get("/api/search")
def search(
    request: Request,
    # An empty search or a whole novel is refused before a method has to read it.
    q: Annotated[str, Query(min_length=1, max_length=200, pattern=r"\w")],
    limit: Annotated[int, Query(ge=1, le=20)] = 6,
) -> dict:
    products = request.app.state.products
    ids, answer = list(products), []
    for name, method in request.app.state.methods.items():
        start = time.perf_counter()
        scores = np.array(method.score(q, ids))
        # Only the best few are needed, so the other 19,000 products are not sorted at all.
        few = np.argpartition(-scores, limit)[:limit]
        few = few[np.argsort(-scores[few], kind="stable")]
        # Zero points from keyword search mean: not one word is the same. Then show nothing.
        shown = [
            {"id": ids[i], "text": products[ids[i]]}
            for i in few
            if name != "keyword" or scores[i] > 0
        ]
        spent = round((time.perf_counter() - start) * 1000, 1)
        answer.append({"method": name, "ms": spent, "products": shown})
    return {"search": q, "released": history()[-1], "methods": answer}


if __name__ == "__main__":
    # Only this computer can visit. In Docker, the address is set to 0.0.0.0 from outside.
    uvicorn.run(app, host=os.environ.get("HOST", "127.0.0.1"), port=8000)
