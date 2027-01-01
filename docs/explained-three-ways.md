# 🪜 Ten ideas, explained three ways

Every idea has three steps. Stop where you know enough.

- 🧒 **For a ten-year-old:** the idea, with everyday things
- 💼 **For a recruiter:** why a company cares
- 🔧 **For an engineer:** how it works in this code, and what it costs

**Jump to:** [BM25](#1-bm25) · [Semantic ranking](#2-semantic-ranking) · [Embeddings](#3-embeddings) ·
[ESCI labels](#4-esci-labels) · [NDCG and MRR](#5-ndcg-and-mrr) ·
[Confidence intervals](#6-bootstrap-confidence-intervals) · [Splitting data](#7-splitting-the-data) ·
[Latency](#8-inference-latency) · [Hybrid ranking](#9-hybrid-ranking) ·
[Training or ready-made](#10-training-a-model-or-using-a-ready-made-one)

## 1. BM25

🧒 You look for a book about whales. At the end of a big book, there is a list: "whale, page 12 and 40". You go right to
these pages. You do not read the whole book. BM25 uses such a list, and it knows that "whale" helps you more than "the".

💼 It is cheap, fast and easy to explain. For every result, a person can see which words matched. A more expensive AI
model has to beat it first.

🔧 An inverted index maps each token to a dictionary of `{product_id: score part}`. The score of a product is the sum over
the query tokens:

```text
idf(t) * tf / (tf + k1 * (1 - b + b * length / average_length))
idf(t) = ln(1 + (N - df + 0.5) / (df + 0.5))        k1 = 1.5, b = 0.75
```

`tf` counts the token in the product, `df` counts products with the token, `N` counts all products. Everything that does
not depend on the query is computed when the index is built. Building costs O(all tokens). A query with `q` tokens and `c`
candidates costs O(q · c) dictionary lookups. The price of the simplicity: no synonyms, no spelling correction, and "shoe"
does not match "shoes". A [test](../tests/test_keyword.py) compares the scores with the library `bm25s`.

📂 [keyword.py](../src/aislerank/keyword.py)

## 2. Semantic ranking

🧒 You ask for "a thing to keep my cocoa warm". A good helper brings a thermos, although you never said "thermos". The
helper understood what you *mean*.

💼 Customers do not always know the product name. Search by meaning can still help them. The price: it needs a model, more
computing time, and its mistakes are harder to explain.

🔧 The query and all products are encoded separately by the same model (a *bi-encoder*). The ranking is a sort by cosine
similarity. Product vectors can be computed ahead of time, and only the query has to be encoded during a search. A
*cross-encoder* reads query and product together. It is often more exact, but it has to run once for every candidate.

📂 [meaning.py](../src/aislerank/meaning.py)

## 3. Embeddings

🧒 Imagine a huge map. Similar things live close together. "Sneakers" and "running shoes" are neighbours. "Banana" lives
in another town. An embedding is the address on this map.

💼 It turns language into something a computer can compare. The same idea is used for search, recommendations and finding
duplicates.

🔧 MiniLM returns one 384-dimensional vector per token. The code takes the average over real tokens only, by using the
attention mask, and divides by the length of the vector (L2 normalization). After that, the dot product equals the cosine
similarity, so all candidates are scored with one matrix-vector product: `vectors[rows] @ query`. Texts are cut after 128
tokens. Texts of similar length are encoded together, because padding costs time.

📂 `embed()` in [meaning.py](../src/aislerank/meaning.py)

## 4. ESCI labels

🧒 Mum asks you to bring the blue cup. You bring the blue cup: perfect. A green cup: okay, she can drink from it. A
spoon: it belongs to a cup, but it is no cup. A sock: what happened?

💼 A wrong product in first place is not always equally wrong. The labels separate "nearly right" from "nonsense".

🔧 People judged pairs of query and product. The gains follow Amazon's paper: E = 1, S = 0.1, C = 0.01, I = 0. So one
exact product is worth ten substitutes. In the validation set, 43% of the pairs are E, 35% S, 4% C and 18% I. That is why
even random order gets a decent score.

📂 `GAIN` in [metrics.py](../src/aislerank/metrics.py)

## 5. NDCG and MRR

🧒 You sort toys from best to worst. A good toy at the front gives many points. The same toy at the back gives few. That
is NDCG. MRR asks only one thing: how many toys do I have to look at before the first really good one?

💼 People look at the first results most. Both numbers reward a system that shows the right product early. They do not show
if somebody buys it.

🔧 NDCG@10 is DCG@10 divided by the DCG of the best possible order, with `gain / log2(place + 1)`. It is 1 for a perfect
order. MRR@10 is the average of `1 / place of the first E`, and 0 if there is none in the first ten. NDCG sees the whole
list and all four labels. MRR sees only one product.

📂 `ndcg()` and `reciprocal_rank()` in [metrics.py](../src/aislerank/metrics.py)

## 6. Bootstrap confidence intervals

🧒 You win a card game by one point. Are you better, or lucky? Write every round on a card and put the cards in a bag.
Draw cards, put each one back, and count who wins. Do this again and again. If you win nearly always, you are probably
better.

💼 It stops a company from paying for an improvement that may be an accident.

🔧 For each query, take the difference in NDCG between two methods. Draw 1,000 of these differences with replacement,
take the mean, and repeat this 5,000 times. The 2.5th and 97.5th percentiles are the 95% interval. It is *paired*, because
both methods see the same queries, and this removes the noise of easy and hard queries. The draws reuse 1,000 measured
queries. They are not 5,000 experiments with new customers, and they cannot fix a sample that is not typical.

📂 `paired_difference()` in [metrics.py](../src/aislerank/metrics.py)

## 7. Splitting the data

🧒 There is homework, a practice test and the real exam. If you see the exam before, a good grade means nothing.

💼 It protects a company from a model that looks great in a presentation and disappoints customers.

🔧 Whole queries are split, never single rows. Otherwise, the model could see half of the products of a query in training
and be tested on the other half. The locked test set comes from the part that Amazon marked as test. One weakness stays:
about a quarter of the products in the test part also appear in Amazon's training part, with other queries.

📂 [data.py](../src/aislerank/data.py)

## 8. Inference latency

🧒 A friend who always knows the best answer but needs an hour is no help when the bus is leaving.

💼 Slow search is annoying. A model has to be good *and* quick enough.

🔧 The report has the 95th percentile of the time to score and sort the candidates of one query, on one computer and with
one search at a time. For semantic search, this includes encoding the query. The product vectors are ready before the
clock starts. There is no network, no waiting line and no search through a full catalogue. So these numbers compare the
two methods, and they do not predict the speed of a real service.

📂 `rank_all()` in [evaluate.py](../src/aislerank/evaluate.py)

## 9. Hybrid ranking

🧒 Two friends help you choose a present. One listens to every word. The other one knows what you like. It is clever to ask
both.

💼 Two different methods can cover each other's weak spots. Here it is true: keyword search and the ready-made model together are
proven better than each one alone, and nothing had to be trained. With the trained model, an extra gain is not proven.

🔧 BM25 scores and cosine similarities have different scales, so adding them directly makes no sense. *Reciprocal rank
fusion* uses only the places: every list gives `1 / (60 + place)` points. A product in place 2 of both lists gets 0.0323
points. A product that is first in one list and fourth in the other gets 0.0320. So "good for both" beats "best for one".
The 60 comes from the [original paper](https://doi.org/10.1145/1571941.1572114) and was not tuned here.

📂 [fusion.py](../src/aislerank/fusion.py)

## 10. Training a model or using a ready-made one

🧒 You can buy a bicycle, or build one. Buying is quicker. But maybe the bought one does not fit your legs.

💼 A ready-made model gives a first answer in a day. Training costs time, data and computing power. It should start only
when there is a number to beat.

🔧 The project tries both. Ready-made MiniLM was trained on general text pairs and never saw ESCI labels. Its gain on BM25 is
not proven. Fine-tuning turns the similarities of one query into probabilities and moves them towards the labels (a listwise
softmax loss). After 2,000 steps, the gain on BM25 is +0.029, with an interval from +0.018 to +0.040.

📂 [training.py](../src/aislerank/training.py), [meaning.py](../src/aislerank/meaning.py)

---

[⬅️ Back to the README](../README.md) · [Glossary](glossary.md) · [Architecture](architecture.md)
