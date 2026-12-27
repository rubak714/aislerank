<div align="center">

<img src="docs/assets/label.svg" alt="AisleRank as a shipping label: from Rubaiya, sortation associate, to whoever typed the search" width="820">

**A shopper types "sunglasses without nose pads". Which pair goes to the front of the shelf?**
AisleRank sorts products for real searches, and checks whether a smarter machine really sorts better.

[![CI](https://github.com/rubak714/aislerank/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/aislerank/actions/workflows/ci.yml)
![Python 3.12 or newer](docs/assets/badges/python.svg)
![ONNX Runtime](docs/assets/badges/onnx.svg)
![Data: Amazon ESCI](docs/assets/badges/data.svg)
![Milestone 1 of 4](docs/assets/badges/milestone.svg)
[![License: MIT](docs/assets/badges/license.svg)](LICENSE)

[The idea](#-from-parcels-to-products) ·
[Two shelves](#-two-searches-two-winners) ·
[The sorting hall](#-the-sorting-hall) ·
[Shift report](#-shift-report) ·
[Hand sort](#-rubaiya-against-the-machines) ·
[Start it](#-start-it) ·
[Customs declaration](#-customs-declaration)

</div>

> [!IMPORTANT]
> **This is a learning project, and it is not finished.** The data is public and was published by Amazon for
> research. The project has no connection to Amazon and says nothing about how Amazon's own search works.
> Claude, an AI assistant, wrote the code so far. The [customs declaration](#-customs-declaration) says exactly
> who packed what.

## 🧒 If a ten-year-old asks me

If I cannot explain it to a child, I have not understood it myself. So this is how I would do it.

> **What did you make?**
> Imagine a giant toy shop. You ask for "a red car without a remote control". A helper runs off and comes back
> with ten toys. The best one should be right at the front. My project is a contest to find the best helper.
>
> **Who is in the contest?**
> The first helper only listens for your *words*. If a box says "red" and "car", she brings it. The second helper
> thinks about what you *mean*. He knows that a car and a truck are a bit alike. The third one closes his eyes and
> grabs anything.
>
> **Why do you let him play? That is silly!**
> Because sometimes he is lucky! If another helper is not better than closed eyes, I should not hire that helper.
>
> **And how do you know who is good?**
> Before the contest, people looked at every toy and wrote on a card: *exactly right*, *almost*, *goes with it* or
> *wrong*. The helpers never see the cards. A right toy at the front gives many points, at the back only a few.
>
> **So who won?**
> The one who thinks about meaning, but only by a tiny bit. If you beat your friend by one point, are you really
> better, or was it luck? You play again, many times. The computer did that 5,000 times, and the answer was: could be
> luck. So nobody gets the trophy yet.
>
> **Can I play too?**
> Yes! [Here](#-rubaiya-against-the-machines).

**The same question, two other people**

| Who asks | What I say |
|---|---|
| ☕ A colleague, during the break | "You know when a new scanner arrives and everybody says it is better? I check if that is true, only for a search box." |
| 🧑‍🔬 An engineer | "I compare a BM25 index with MiniLM embeddings on 1,000 judged ESCI queries, by NDCG@10, with a paired bootstrap interval. The difference is not proven." |

## 📦 From parcels to products

I work as a sortation associate. A parcel comes down the belt, and it has to end up in the right place. A search
engine has the same job. It only has products instead of parcels, and a shopper who does not want to wait.

| In a parcel hall | In a search box | In this project |
|---|---|---|
| Parcels on the belt | Products that could fit | About 20 judged products for each search |
| The address on the label | The words the shopper typed | "snack bars without sugar" |
| The right chute | The top of the results | Exact matches first |
| A mis-sort | A product nobody asked for, in first place | Counted for every sorter |
| Two scanners that disagree | Two rankers that disagree | Compared search by search |
| "The new machine is better" | "The AI model is better" | Not believed until measured |

People judged every product: **E**xact, **S**ubstitute, **C**omplement or **I**rrelevant for its search. The
sorters never see these judgements.

## 🔀 Two searches, two winners

<img src="docs/assets/shelves.svg" alt="Shelves of ten products for two searches. For sunglasses without nose pads the keyword machine starts with an exact match and the meaning machine with an irrelevant product. For snack bars without sugar it is the other way round." width="100%">

Both searches say "without". For the sunglasses, the meaning machine puts a mis-sort at the very front. For the
snack bars, the keyword machine does. I picked these two because they disagree. The average over 1,000 searches is
in the [shift report](#-shift-report).

## 🏭 The sorting hall

<img src="docs/assets/sorting-hall.svg" alt="Judged products arrive, are split by query, go through four sorters and end at one inspection. The test queries wait behind a locked door." width="100%">

| House rule | Why |
|---|---|
| Random order also works a shift | 44% of the judged products are exact matches, so even chance gets a decent score |
| Split by search, never by product | a search in both parts would test memory |
| Shuffle the belt | with equal scores the first product wins, so the order must not give away the answer |
| Every comparison gets an interval | a small average gain can be luck |
| The keyword index is written without a search library | it is the core data structure, and a test compares it with an established one |
| The test searches stay locked | they are for the very last measurement, once |

## 📋 Shift report

1,000 searches, 19,858 products. The score is NDCG@10: 1 means that the ten products shown are in the best
possible order. An exact match counts ten times as much as a substitute, as in Amazon's paper. MRR@10 only asks
how early the first exact match comes.

<!-- results -->
| Ranker | NDCG@10 | MRR@10 | First product is exact | First product is irrelevant |
|---|---:|---:|---:|---:|
| Random order | 0.573 | 0.598 | 41.9% | 17.6% |
| Keyword search (BM25) | 0.706 | 0.756 | 62.7% | 10.4% |
| Search by meaning (MiniLM, not trained by me) | 0.713 | 0.765 | 64.3% | 8.6% |
| Both combined | open | open | open | open |

| Compared | Difference in NDCG@10 | 95% interval | |
|---|---:|---|---|
| keyword against random | +0.132 | +0.117 to +0.148 | better |
| meaning against keyword | +0.007 | -0.004 to +0.018 | not proven |

| Kind of query | Queries | Keyword | Meaning |
|---|---:|---:|---:|
| says without, not or no | 65 | 0.580 | 0.527 |
| contains a number | 217 | 0.694 | 0.692 |
| one or two words | 198 | 0.720 | 0.733 |
| six or more words | 135 | 0.653 | 0.658 |
<!-- /results -->

**What this shift says**

- The meaning machine is **not proven better** than plain keywords. Its average is higher, but that can be luck.
- On searches with "without", "not" or "no", it scores lower. These are only 65 searches, so it is a lead to
  follow, not a result.
- All numbers come from validation searches. The final test is still ahead.

## 🙋 Rubaiya against the machines

Sorting is something I do with my own hands, so there is a place for me in the table too. Ten searches with six
products each, which I will sort before I see any judgement. Same products, same score, no excuses.

<!-- hand sort -->
| Sorter | Score (1 is perfect) | Mis-sorts at the front |
|---|---:|---:|
| 🔤 Keyword machine | 0.784 | 1 of 10 |
| 🧠 Meaning machine | 0.737 | 1 of 10 |
| 📦 Rubaiya, by hand | shift not worked yet | |
<!-- /hand sort -->

You can work the same shift: download the project and open [docs/index.html](docs/index.html) in a browser. It
needs no installation. If the machines beat you, take comfort: they never once asked for a coffee.

## 📮 Undeliverable, or just human?

Real searches from the 1,000. People do not type like a test file, and this is why search is hard.

| Somebody typed | What makes it hard |
|---|---|
| "test only, do not order" | nobody wants to buy anything |
| ",how to view my orders that are not listed" | a customer service question in the wrong box |
| "definitely not paid enough for this" | a mood, or perhaps the text on a mug |
| "jump rope without the rope" | sounds like a joke, but cordless jump ropes exist |
| "1 airpod not charging case" | is the case not charging, or is the case not wanted? |

## 🚀 Start it

Python 3.12 or newer. The 1,000 searches are included, so the first run only downloads the language model (83 MB).

```bash
git clone https://github.com/rubak714/aislerank
cd aislerank
python -m venv .venv
source .venv/bin/activate          # Windows, Git Bash: source .venv/Scripts/activate
pip install -e ".[dev]"
pytest
python -m aislerank evaluate       # about 3 minutes on 4 processor cores
```

| Command | What it does |
|---|---|
| `python -m aislerank evaluate` | lets every sorter work and writes the shift report |
| `python -m aislerank check` | repeats the measurement and compares it with the report |
| `python -m aislerank failures` | collects 30 searches with a mis-sort at the front |
| `python -m aislerank pictures` | draws the shelves and packs the ten hand sort rounds |
| `python -m aislerank handsort` | adds my own hand sort to the table |
| `python -m aislerank declare` | writes the customs declaration |
| `python -m aislerank data` | rebuilds all sets from Amazon's files, 1.2 GB to download |

## 🚦 How a change gets in

```mermaid
flowchart LR
    I[📝 Issue<br/>what is wrong or missing?] --> B[🌿 Branch<br/>a safe place to try]
    B --> P[📬 Pull request<br/>what, how checked, who packed it]
    P --> T{🔬 Automatic tests<br/>Linux and Windows}
    P --> S{🔁 Repeat the shift<br/>same scores again?}
    T -- red --> B
    S -- red --> B
    T -- green --> M[✅ Merge]
    S -- green --> M
    classDef step fill:#FBF6EC,stroke:#A67C45,color:#3F2E16
    classDef gate fill:#6D28D9,stroke:#6D28D9,color:#fff
    classDef done fill:#0F766E,stroke:#0F766E,color:#fff
    class I,B,P step
    class T,S gate
    class M done
```

The first 49 commits built the base directly on the main branch. Since then, every change takes this way. GitHub
[repeats the measurement](.github/workflows/repeat-the-shift.yml) when the code or the data changes. The open work is
in the [issues](https://github.com/rubak714/aislerank/issues), and the ones marked *by-hand* are for me alone.

## 🗺️ Next stops

| | Milestone | Status |
|---|---|---|
| 1 | **Measure:** data, scores, keyword and meaning machine | built, my own parts are open |
| 2 | **Learn:** train an own ranking model with PyTorch and study its mistakes | next |
| 3 | **Serve:** search page and API in Docker, speed under load | planned |
| 4 | **Release:** refuse a worse model, roll back, and unlock the test searches once | planned |

## 🗝️ Small dictionary

| The big word | What it means | Like |
|---|---|---|
| **Ranking** | putting things in order, best first | the queue for the swing, but fair |
| **Inverted index** | a list that says for every word where to find it | the last pages of a school book |
| **BM25** | points for equal words, and rare words give more | "giraffe" helps more than "the" |
| **Embedding** | a place on a map where similar things live close together | "sofa" and "couch" are neighbours |
| **NDCG@10** | points for the first ten products, and the front counts most | a race where the first places get the big medals |
| **Validation and test** | the practice test and the real exam | nobody may see the exam before |
| **95% interval** | the range that is still believable after playing the contest again and again | "between 8 and 10 minutes to school" |
| **Mis-sort** | a wrong product in first place | a sock in the fridge |

## ⚠️ What this parcel does not contain

- **Finding.** Amazon's search had already preselected the products. This project only sorts them.
- **Other languages.** English searches only, with the title, brand and colour of each product.
- **A perfectly fresh test.** About a quarter of the products in Amazon's test part also appear in its training
  part, with other searches.
- **Sales.** Good scores here do not show that anybody buys more. That needs a test with real customers.

## 🧾 Customs declaration

> **Would you accept a parcel with "various things" on the customs form?** Me neither. So here is what is in this
> box and who packed it. Claude wrote the code, the tests and these texts, in my voice. I am responsible for them,
> because this is my repository. To make the work my own, I will take the core parts out again, one by one, and
> write them myself. The tests decide whether my version holds.

<!-- declaration -->
| In the box | Packed by | Rebuilt by my own hands | Proof |
|---|---|---|---|
| The goal, the job it is for, and the rule that nothing is claimed that did not happen | Rubaiya |  |  |
| The topic of product search and the dataset | ChatGPT suggested them, Rubaiya chose them |  |  |
| [Combining two rankings](src/aislerank/fusion.py) | nobody yet, reserved for Rubaiya | not yet |  |
| [The score for one ranking](src/aislerank/metrics.py) | Claude | not yet |  |
| [The interval that tells luck from progress](src/aislerank/metrics.py) | Claude | not yet |  |
| [The keyword index](src/aislerank/keyword.py) | Claude | not yet |  |
| [Splitting the queries](src/aislerank/data.py) | Claude | not yet |  |
| [Search by meaning](src/aislerank/meaning.py) | Claude | not yet |  |
| Tests, documents, drawings and the hand sort page | Claude |  |  |
| [Rubaiya's hand sort](docs/index.html) | open |  |  |

**Rebuilt by hand so far: 0 of 6.**
<!-- /declaration -->

A row only gets a date together with a proof. A [test](tests/test_declaration.py) refuses a date without one. My
open parts are described in [my contribution](docs/my-contribution.md).

## 📚 Return address

- [Shopping Queries Dataset](https://github.com/amazon-science/esci-data) by Amazon, Apache License 2.0. The files
  `data/validation.parquet` and `docs/game-data.js` are changed extracts: English only, a selection of searches,
  brand and colour added to the title. Paper: Reddy et al., [arXiv 2206.06588](https://arxiv.org/abs/2206.06588).
- all-MiniLM-L6-v2 by the Sentence Transformers project, in the ONNX version that Chroma hosts.
- Coding rules in [CLAUDE.md](CLAUDE.md) from
  [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (MIT).
