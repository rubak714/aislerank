<div align="center">

<img src="docs/assets/label.svg" alt="AisleRank as a shipping label: from Rubaiya, sortation associate, to whoever typed the search" width="820">

**A shopper types "sunglasses without nose pads". Which pair goes to the front of the shelf?**
AisleRank sorts products for real searches, and checks whether a smarter machine really sorts better.

[![CI](https://github.com/rubak714/aislerank/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/aislerank/actions/workflows/ci.yml)
![Python 3.13](https://img.shields.io/badge/python-3.13-3776AB?logo=python&logoColor=white)
![ONNX Runtime](https://img.shields.io/badge/ONNX-Runtime-6D28D9?logo=onnx&logoColor=white)
![Amazon ESCI data](https://img.shields.io/badge/data-Amazon%20ESCI-B45309)
![Milestone 1 of 4](https://img.shields.io/badge/milestone-1%20of%204-0F766E)
[![License: MIT](https://img.shields.io/badge/license-MIT-BE123C)](LICENSE)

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
