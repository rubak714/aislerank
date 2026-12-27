"""Search by meaning: a small pretrained language model turns texts into comparable vectors."""

import numpy as np
import onnxruntime
from tokenizers import Tokenizer

from aislerank.download import fetch_model


class MeaningIndex:
    def __init__(self, products: dict[str, str]):
        folder = fetch_model()
        self.tokenizer = Tokenizer.from_file(str(folder / "tokenizer.json"))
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
            ids = np.array([item.ids for item in encoded])
            mask = np.array([item.attention_mask for item in encoded])
            inputs = {
                "input_ids": ids,
                "attention_mask": mask,
                "token_type_ids": np.zeros_like(ids),
            }
            hidden = self.model.run(None, inputs)[0]
            mean = (hidden * mask[..., None]).sum(axis=1) / mask.sum(axis=1, keepdims=True)
            vectors[rows] = mean / np.linalg.norm(mean, axis=1, keepdims=True)
        return vectors

    def score(self, query: str, product_ids: list[str]) -> list[float]:
        rows = [self.row[pid] for pid in product_ids]
        return (self.vectors[rows] @ self.embed([query])[0]).tolist()
