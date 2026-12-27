"""Search by meaning: a small pretrained language model turns texts into comparable vectors.

Imagine a huge map where similar things live close together. "Sofa" and "couch" are neighbours,
although they share almost no letters. "Banana" lives in another town.

A language model gives every text its place on this map. For a search, I look which products live
nearby. The map has 384 directions instead of two, so nobody can draw it, but the idea is the same.

The model is called all-MiniLM-L6-v2. Other people trained it. It is used here as it is.
"""

import numpy as np
import onnxruntime
from tokenizers import Tokenizer

from aislerank.download import fetch_model


class MeaningIndex:
    def __init__(self, products: dict[str, str]):
        folder = fetch_model()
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
            # Give every arrow the same length, so only its direction counts.
            vectors[rows] = mean / np.linalg.norm(mean, axis=1, keepdims=True)
        return vectors

    def score(self, query: str, product_ids: list[str]) -> list[float]:
        rows = [self.row[pid] for pid in product_ids]
        # Same direction gives a number near 1, nothing in common gives a number near 0.
        return (self.vectors[rows] @ self.embed([query])[0]).tolist()
