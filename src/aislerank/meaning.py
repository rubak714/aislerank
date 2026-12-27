"""Semantic search: a small ready-made language model turns texts into comparable lists of numbers.

Problem: "sofa" and "couch" mean the same, but share almost no letters. Keyword search misses this.
Input: the text of every product. Later, a query and some product IDs.
Output: one score for each product ID. Higher means a more similar meaning.

Imagine a huge map where similar things live close together. "Sofa" and "couch" are neighbours,
"banana" lives in another town. A language model gives every text its place on this map. Such a
place is called an embedding. The map has 384 directions instead of two, so nobody can draw it, but
the idea is the same.

The model is called all-MiniLM-L6-v2. Other people trained it. The version from training.py learned
more with shopping searches, and can take its place.

Why this model: it is small enough for a laptop without a graphics card.
What it cannot do: it never learned what a good shop result is, and "with sugar" and "without
sugar" are close neighbours on its map.
Related: download.py brings the model, evaluate.py compares it with keyword.py.
To test it: python -m aislerank check, which downloads the model and repeats the whole measurement.
"""

from pathlib import Path

import numpy as np
import onnxruntime
from tokenizers import Tokenizer

from aislerank.download import fetch_model


class MeaningIndex:
    def __init__(self, products: dict[str, str], folder: Path | None = None):
        """folder: another model of the same shape. Without it, the ready-made one works."""
        folder = folder or fetch_model()
        self.tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
        # The model reads pieces of words as numbers. It gets at most 128 pieces for each text, and
        # short texts are filled up, because all texts in one batch need the same length.
        self.tokenizer.enable_truncation(128)
        self.tokenizer.enable_padding()
        self.model = onnxruntime.InferenceSession(folder / "model.onnx")
        self.row = {pid: row for row, pid in enumerate(products)}
        self.vectors = self.embed(list(products.values()))

    def embed(self, texts: list[str], batch: int = 64) -> np.ndarray:
        # Texts of similar length share a batch, so little time is lost on padding.
        order = np.argsort([len(text) for text in texts])
        vectors = np.zeros((len(texts), 384), dtype=np.float32)
        for start in range(0, len(texts), batch):
            rows = order[start : start + batch]
            encoded = self.tokenizer.encode_batch([texts[row] for row in rows])
            # ids: the pieces of words.
            # mask: 1 for a real piece, 0 for filling that must be ignored.
            ids = np.array([item.ids for item in encoded])
            mask = np.array([item.attention_mask for item in encoded])
            inputs = {
                "input_ids": ids,
                "attention_mask": mask,
                "token_type_ids": np.zeros_like(ids),
            }
            # The model answers with one place for every piece.
            # Their average is the place of the whole text.
            hidden = self.model.run(None, inputs)[0]
            mean = (hidden * mask[..., None]).sum(axis=1) / mask.sum(axis=1, keepdims=True)
            # Think of the 384 numbers as an arrow. Divide by its length, so that every arrow has
            # length 1 and only its direction counts.
            vectors[rows] = mean / np.linalg.norm(mean, axis=1, keepdims=True)
        return vectors

    def score(self, query: str, product_ids: list[str]) -> list[float]:
        rows = [self.row[pid] for pid in product_ids]
        # @ compares the arrow of the search with all product arrows in one step.
        # Same direction gives a number near 1, nothing in common gives a number near 0.
        return (self.vectors[rows] @ self.embed([query])[0]).tolist()
