"""Teach the ready-made language model what shoppers want (fine-tuning with PyTorch).

    pip install -e ".[train]"
    python -m aislerank.training

Problem: the ready-made model learned from many texts, but nobody told it what a good product is.
Input: 12,000 training searches with the labels of people.
Output: a small model in models/trained, and the diary of the training in reports/training.json.

Learning works like practising with a teacher:
1. The model reads a search and its products, and gives every product points.
2. The teacher shows the right answer: people already judged these products.
3. The model compares and changes itself a tiny bit, in the direction of the right answer.
4. Again, with the next searches. 2,000 times.

It never sees the validation searches here. So evaluate.py can check whether it really learned
something, or only learned its exercises by heart.

Why this way: a small model can learn on a normal computer in about an hour, without a graphics
card. The products of one search compete with each other, because only their order matters.
Related: meaning.py uses the finished model, evaluate.py measures it.
To test it: pytest tests/test_training.py
"""

import json
import shutil
import time
from pathlib import Path

import numpy as np
import onnx
import pandas as pd
import torch
from onnx import numpy_helper
from onnxruntime.quantization import quantize_dynamic
from tokenizers import Tokenizer
from torch.nn.functional import cross_entropy, normalize
from transformers import BertConfig, BertModel

from aislerank.download import fetch_model
from aislerank.metrics import GAIN

# How the lessons run. The first four numbers were tried once on fewer searches, then kept.
SETTINGS = {
    "searches_per_step": 6,
    "products_per_search": 16,
    "learning_rate": 5e-5,
    "sharpness": 20,
    "word_pieces": 48,
    "seed": 0,
}
BIG = Path("downloads/trained")
SMALL = Path("models/trained")


def ready_made() -> BertModel:
    """Copy the downloaded model into a PyTorch model, because PyTorch can teach."""
    model = BertModel(
        BertConfig(
            hidden_size=384, num_hidden_layers=6, num_attention_heads=12, intermediate_size=1536
        ),
        add_pooling_layer=False,
    )
    stored = onnx.load(fetch_model() / "model.onnx").graph.initializer
    stored = {item.name: torch.tensor(numpy_helper.to_array(item)) for item in stored}
    # Most numbers still have their names. The big tables lost them, but they kept their order.
    tables = sorted(
        (name for name in stored if name.startswith("onnx::MatMul")),
        key=lambda name: int(name.split("_")[-1]),
    )
    parts = ("attention.self.query", "attention.self.key", "attention.self.value")
    parts += ("attention.output.dense", "intermediate.dense", "output.dense")
    places = [f"encoder.layer.{layer}.{part}.weight" for layer in range(6) for part in parts]
    knowledge = {name: stored[name] for name in model.state_dict() if name in stored}
    for place, name in zip(places, tables, strict=True):
        # The file stores these tables lying on their side.
        knowledge[place] = stored[name].T.contiguous()
    # strict: stop if a single number is missing. A model with a hole would still run, only badly.
    model.load_state_dict(knowledge, strict=True)
    return model


class Reader(torch.nn.Module):
    """The model behind the same three inputs as the downloaded one, so meaning.py can use both."""

    def __init__(self, model: BertModel):
        super().__init__()
        self.model = model

    def forward(
        self, input_ids: torch.Tensor, attention_mask: torch.Tensor, token_type_ids: torch.Tensor
    ) -> torch.Tensor:
        return self.model(input_ids, attention_mask, token_type_ids).last_hidden_state


def embed(reader: Reader, tokenizer: Tokenizer, texts: list[str]) -> torch.Tensor:
    """One vector for every text. The same steps as embed() in meaning.py, but PyTorch can learn."""
    pieces = tokenizer.encode_batch(texts)
    ids = torch.tensor([item.ids for item in pieces])
    mask = torch.tensor([item.attention_mask for item in pieces])
    hidden = reader(ids, mask, torch.zeros_like(ids))
    return normalize((hidden * mask[..., None]).sum(1) / mask.sum(1, keepdim=True), dim=1)


def loss(search: torch.Tensor, products: torch.Tensor, labels: list[str]) -> torch.Tensor:
    """How far are the points of the model from the judgement of the people? 0 would be perfect."""
    points = SETTINGS["sharpness"] * products @ search
    # Exact products share the reward. A substitute gets a tenth of it, as in the score.
    # The tiny extra keeps a search alive in which nothing fits.
    gains = torch.tensor([GAIN[label] for label in labels]) + 1e-6
    return cross_entropy(points, gains / gains.sum())


def batches(pairs: pd.DataFrame, seed: int) -> list[list[pd.DataFrame]]:
    """Every search is one exercise, and a few exercises make one batch."""
    searches = [
        group.head(SETTINGS["products_per_search"]) for _, group in pairs.groupby("query_id")
    ]
    order = np.random.default_rng(seed).permutation(len(searches))
    size = SETTINGS["searches_per_step"]
    return [[searches[i] for i in order[at : at + size]] for at in range(0, len(order), size)]


def train(reader: Reader, plan: list[list[pd.DataFrame]], tokenizer: Tokenizer) -> list[dict]:
    optimizer = torch.optim.AdamW(reader.parameters(), lr=SETTINGS["learning_rate"])
    # Start gently, then full speed, then slower and slower, like a train between two stations.
    steps = len(plan)
    speed = torch.optim.lr_scheduler.LambdaLR(
        optimizer, lambda step: min((step + 1) / (0.1 * steps), (steps - step) / (0.9 * steps))
    )
    reader.train()
    diary, recent, start = [], [], time.time()
    for step, batch in enumerate(plan, 1):
        searches = embed(reader, tokenizer, [group["query"].iloc[0] for group in batch])
        products = embed(reader, tokenizer, [text for group in batch for text in group.text])
        parts = products.split([len(group) for group in batch])
        mistakes = torch.stack(
            [
                loss(search, part, group.label.tolist())
                for search, part, group in zip(searches, parts, batch, strict=True)
            ]
        ).mean()
        # Which numbers in the model caused the mistake? Change each of them a tiny bit.
        optimizer.zero_grad()
        mistakes.backward()
        optimizer.step()
        speed.step()
        recent.append(mistakes.item())
        if step % 100 == 0 or step == steps:
            minutes = (time.time() - start) / 60
            diary.append({"step": step, "loss": round(float(np.mean(recent)), 4)})
            print(
                f"step {step} of {steps}, loss {diary[-1]['loss']}, {minutes:.0f} min", flush=True
            )
            recent = []
    return diary


def save(reader: Reader) -> None:
    """One big file for this computer, and one small file that fits into the repository."""
    for folder in (BIG, SMALL):
        folder.mkdir(parents=True, exist_ok=True)
        shutil.copy(fetch_model() / "tokenizer.json", folder)
    reader.eval()
    example = torch.ones(2, 8, dtype=torch.int64)
    inputs = ["input_ids", "attention_mask", "token_type_ids"]
    torch.onnx.export(
        reader,
        (example, example, torch.zeros_like(example)),
        str(BIG / "model.onnx"),
        input_names=inputs,
        output_names=["hidden"],
        dynamic_axes={name: {0: "texts", 1: "pieces"} for name in [*inputs, "hidden"]},
        dynamo=False,
    )
    # Store every number with 1 byte instead of 4. Like a photo with fewer colours: much smaller,
    # and usually still good enough. Usually is not a proof, so the shift report measures it.
    quantize_dynamic(BIG / "model.onnx", SMALL / "model.onnx")


def main() -> None:
    torch.manual_seed(SETTINGS["seed"])
    pairs = pd.read_parquet("data/train.parquet")
    tokenizer = Tokenizer.from_file(str(fetch_model() / "tokenizer.json"))
    tokenizer.enable_truncation(SETTINGS["word_pieces"])
    tokenizer.enable_padding()
    reader = Reader(ready_made())
    diary = train(reader, batches(pairs, SETTINGS["seed"]), tokenizer)
    save(reader)
    report = {"searches": pairs.query_id.nunique(), "settings": SETTINGS, "lessons": diary}
    path = Path("reports/training.json")
    path.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print("Finished. Now measure it: python -m aislerank evaluate")


if __name__ == "__main__":
    main()
