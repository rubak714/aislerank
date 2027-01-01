<div align="center">

<img src="docs/assets/label.svg" alt="AisleRank as a shipping label: from Rubaiya, sortation associate, to whoever typed the search" width="780">

# AisleRank

**Which product should a shopper see first? And is the AI really better at choosing it?**

[![CI](https://github.com/rubak714/aislerank/actions/workflows/ci.yml/badge.svg)](https://github.com/rubak714/aislerank/actions/workflows/ci.yml)
![Python 3.12 or newer](docs/assets/badges/python.svg)
![ONNX Runtime](docs/assets/badges/onnx.svg)
![Data: Amazon ESCI](docs/assets/badges/data.svg)
![Milestone 3 of 4](docs/assets/badges/milestone.svg)
[![License: MIT](docs/assets/badges/license.svg)](LICENSE)

</div>

AisleRank sorts products for real shopping searches. It compares a simple keyword search with an AI language model, and
measures which one puts the right products first.

**The name:** an *aisle* is the way between two shelves in a shop. *Rank* means putting things in order. AisleRank brings
the right product to the front of the aisle.

> [!NOTE]
> **Project status: milestones 2 and 3 are built.** A trained model is proven better, and you can try it on a search page.
> My own parts and the final test are still open. This is an independent learning project with public research data. It is not an Amazon
> project. How AI helped, and what is mine: [my contributions](#-development-approach-and-personal-contributions).

**[▶️ Play the sorting game online](https://rubak714.github.io/demo/aislerank/)**, with nothing to install: can you sort better than the machines?

## 🧭 Find your way

<table>
<tr><th width="280" align="left">You have</th><th width="560" align="left">Go to</th></tr>
<tr><td>⏰ One minute</td><td><a href="#-the-project-in-60-seconds">The project in 60 seconds</a></td></tr>
<tr><td>🎮 Five minutes</td><td><a href="#-the-search-page">The search page</a>, <a href="#-try-the-game">The game</a>, <a href="#-how-it-works-in-simple-words">how it works</a> and the <a href="#-results-and-what-they-mean">results</a></td></tr>
<tr><td>🔧 An engineer's questions</td><td><a href="#-architecture-and-data-flow">Architecture</a>, <a href="#-how-the-experiment-works">method</a>, <a href="#-tests-and-automatic-checks">tests</a> and <a href="#-current-limits">limits</a></td></tr>
<tr><td>📚 Time to learn</td><td><a href="docs/glossary.md">Glossary</a>, <a href="docs/explained-three-ways.md">ten ideas explained three ways</a>, <a href="docs/learning-guide.md">learning guide</a></td></tr>
<tr><td>🤖 Interest in AI agents</td><td><a href="#-an-ai-agent-that-tries-to-improve-the-search">The agent and its MCP server</a></td></tr>
<tr><td>🎯 A job to fill</td><td><a href="docs/job-alignment.md">How the project fits the job</a>, with the gaps</td></tr>
</table>

## ⏰ The project in 60 seconds

<table>
<tr><th width="200" align="left">Question</th><th width="640" align="left">Answer</th></tr>
<tr><td>❓ The problem</td><td>Shoppers look at the first few results. If the right product is in place 15, it is almost invisible.</td></tr>
<tr><td>🛠️ What I compare</td><td>Random order, keyword search (BM25), a ready-made AI model (MiniLM), the same model after training, and keyword search combined with each model.</td></tr>
<tr><td>📦 The data</td><td>1,000 real shopping searches with 19,858 answers from people about how well a product fits.</td></tr>
<tr><td>📊 The result</td><td>The ready-made AI is <b>not proven better</b> than keyword search. After training with 12,000 shopping searches, it <b>is</b>. Combining it with keyword search also helps, without any training.</td></tr>
<tr><td>💡 Why it matters</td><td>AI costs more time and money. Before giving it a trophy, I check if it earned one.</td></tr>
<tr><td>🔜 What is next</td><td><a href="docs/my-prediction.md">My prediction</a>, and then the final test.</td></tr>
</table>

<img src="docs/assets/scoreboard.svg" alt="Bar chart of the scores. Keyword search has 0.705, the ready-made model 0.713 and the trained model 0.734. Random order has 0.573." width="840">

## 🔤 Short words you will meet

<table>
<tr><th width="160" align="left">Short</th><th width="280" align="left">Long</th><th width="400" align="left">In simple words</th></tr>
<tr><td><b>AI</b> / <b>ML</b></td><td>Artificial Intelligence / Machine Learning</td><td>Software for "thinking" tasks / software that learns from examples</td></tr>
<tr><td><b>NLP</b></td><td>Natural Language Processing</td><td>Computers working with human language</td></tr>
<tr><td><b>ESCI</b></td><td>Exact, Substitute, Complement, Irrelevant</td><td>Four labels: how well does a product fit?</td></tr>
<tr><td><b>BM25</b></td><td>Best Matching 25</td><td>Points for equal words, more for rare words</td></tr>
<tr><td><b>MiniLM</b></td><td>all-MiniLM-L6-v2</td><td>A small language model made by others</td></tr>
<tr><td><b>ONNX</b></td><td>Open Neural Network Exchange</td><td>A file format for models</td></tr>
<tr><td><b>NDCG@10</b></td><td>Normalized Discounted Cumulative Gain</td><td>Score for the first 10 products. 1 is perfect.</td></tr>
<tr><td><b>MRR@10</b></td><td>Mean Reciprocal Rank</td><td>How early does the first exact product appear?</td></tr>
<tr><td><b>MCP</b></td><td>Model Context Protocol</td><td>A wall socket for AI assistants</td></tr>
<tr><td><b>P95</b></td><td>95th percentile</td><td>95 of 100 searches are faster than this</td></tr>
<tr><td><b>API</b></td><td>Application Programming Interface</td><td>An agreed way for programs to ask each other</td></tr>
<tr><td><b>CI</b></td><td>Continuous Integration</td><td>A robot that tests every change</td></tr>
</table>

Every other word is in the [full glossary](docs/glossary.md), with an example for each one.

## 🚚 Why I built this: from sorting parcels to sorting products

I work as a sortation associate at Amazon. A parcel arrives, and it has to go to the right place. A search box has a
similar job: a product has to go to the right place on the page.

I also have a master's degree in Communication Systems and Networks from TH Köln, and I want to work as a software engineer
for machine learning. This project connects the job I do with the job I want.

It uses only public data. It contains nothing from my workplace and says nothing about how Amazon's own search works.
Unlike me, the ranking model does not need a coffee break.

## 💼 The business problem

These people have a problem when the order is wrong:

<table>
<tr><th width="200" align="left">Who</th><th width="320" align="left">The problem</th><th width="320" align="left">What a good order changes</th></tr>
<tr><td>🛍️ Shopper</td><td>Types a clear wish and gets something else</td><td>Finds the product without scrolling</td></tr>
<tr><td>🏪 Shop</td><td>Has the right product, but nobody sees it</td><td>The right product is visible</td></tr>
<tr><td>👩‍💻 Search team</td><td>Has to decide if a new AI model is worth its cost</td><td>Decides with a measured gain and not with a feeling</td></tr>
</table>

**The expected value:** better first results, and no money for a model that is not better. I measure the quality of the
order. I have **not** measured sales, because this needs a real shop and real customers.

## 🧒 How it works, in simple words

> **You ask a friend:** "Bring me a red car, but without a remote control!"

<img src="docs/assets/contest.svg" alt="Three helpers bring toys. The first one listens to the words, the second one thinks about the meaning, the third one grabs anything with closed eyes." width="840">

Three helpers run to the toy box.

- 🔤 **The first one listens to your words.** You said "red" and "car", so it looks for these words.
- 🧠 **The second one thinks about what you mean.** It also finds a toy that is called "racer".
- 🎲 **The third one closes its eyes** and takes anything.

Then we look: who has the best toy in front? We play this 1,000 times and count.

**Why does the third one play?** Because it is sometimes lucky. If a clever helper is not better than closed eyes, it is not
that clever.

**Who won?** At first, nobody. The second one had a tiny bit more points, like winning a card game by one point. So it went to
school: it practised with 12,000 searches where people had already marked the right answers. After school, it won clearly.
Now it gets a small trophy.

<details>
<summary>💼 The same for a recruiter</summary>

<br>

The project compares a cheap, proven method with an AI model on the same 1,000 searches. A ready-made AI model was not
clearly better, so buying one would not have been worth it. Training it with shopping data made the difference, and the gain
is measured and not guessed.

</details>

<details>
<summary>🔧 The same for an engineer</summary>

<br>

The task is re-ranking judged candidates. An own BM25 index is compared with a MiniLM bi-encoder by NDCG@10 and MRR@10, with
a paired bootstrap interval over queries. The bi-encoder was fine-tuned in PyTorch with a listwise loss. All ideas on three levels: [explained three ways](docs/explained-three-ways.md).

</details>

## 🎮 Try the game

You sort ten real searches yourself, and see if you beat the machines. After each search, the game shows your score, the
reason for it, and what both methods did. Three short questions wait at the end.

<img src="docs/assets/game.png" alt="The game after one search: six products with labels, a score with a reason, and the orders of keyword search and semantic search" width="420">

**How to start:** [open the game](https://rubak714.github.io/demo/aislerank/) in a browser. Nothing has to be
installed, and nothing you do there is sent anywhere.

These are the results so far. My own row stays empty until I have sorted all ten searches, once and without looking:

<!-- hand sort -->
<table>
<tr><th width="360" align="left">Sorter</th><th width="240" align="left">Score (1 is perfect)</th><th width="240" align="left">Wrong product in front</th></tr>
<tr><td>🔤 Keyword search</td><td>0.784</td><td>1 of 10</td></tr>
<tr><td>🧠 Semantic search</td><td>0.737</td><td>1 of 10</td></tr>
<tr><td>📦 Rubaiya, by hand</td><td>not sorted yet</td><td></td></tr>
</table>
<!-- /hand sort -->

## 📂 The data

The [Shopping Queries Dataset](https://github.com/amazon-science/esci-data) was published by Amazon for research. It has
real searches, and people judged how well each product fits. The four labels are called ESCI:

<img src="docs/assets/esci-example.svg" alt="A shopper searches for black wireless headphones. Black wireless headphones are exact, white ones are a substitute, a case is a complement and a coffee mug is irrelevant." width="840">

The products in this picture are an invented example. Four words help to read the rest:

<table>
<tr><th width="240" align="left">Word</th><th width="600" align="left">Example</th></tr>
<tr><td><b>Query</b> (the search)</td><td>"black wireless headphones"</td></tr>
<tr><td><b>Product</b></td><td>One pair of headphones in the shop</td></tr>
<tr><td><b>Query-product pair</b></td><td>This search together with this one product</td></tr>
<tr><td><b>Label</b></td><td>The answer of a person for this pair: E, S, C or I</td></tr>
</table>

**Pairs are not products.** The validation set has 1,000 searches and 19,858 judged pairs. They contain 19,527 different
products, because some products were judged for more than one search.

The searches are split like at school, so that nobody sees the exam too early:

<table>
<tr><th width="200" align="left">Part</th><th width="140" align="left">Searches</th><th width="240" align="left">Like</th><th width="260" align="left">Used today?</th></tr>
<tr><td>Training</td><td>12,000</td><td>Exercises</td><td>✅ Yes, to teach the model</td></tr>
<tr><td>Validation</td><td>1,000</td><td>A practice test</td><td>✅ Yes, for all results here</td></tr>
<tr><td>Practice</td><td>1,000</td><td>Scribbling paper</td><td>✅ Yes, for trying out settings</td></tr>
<tr><td>Test</td><td>2,000</td><td>The final exam</td><td>🔒 No, locked until the end</td></tr>
</table>

## 🧩 Architecture and data flow

The data goes from left to right. Combining needs no new model, only the two lists that exist already:

```mermaid
flowchart LR
    A[(Amazon ESCI<br/>public data)] --> B[Pick and split<br/>the searches]
    B --> V[(1,000 validation<br/>searches)]
    B --> T[(12,000 training<br/>searches)]
    T --> L[🎓 Train the model<br/>PyTorch]
    L --> N[🎓 Trained model]
    V --> N
    V --> R[🎲 Random order]
    V --> K[🔤 Keyword search<br/>BM25]
    V --> M[🧠 Semantic search<br/>MiniLM]
    K & M & N --> F[🤝 Combined<br/>only the places count]
    R & K & M & N --> E[📏 Score and<br/>check for luck]
    F --> E
    E --> P[(Report, tables<br/>and pictures)]
    classDef step fill:#DBEAFE,stroke:#1D4ED8,color:#172554
    classDef data fill:#FBF6EC,stroke:#A67C45,color:#3F2E16
    class B,R,K,M,N,L,E,F step
    class A,V,T,P data
```

No method sees the labels. Only the scoring step does. More details, design decisions and their price:
[architecture](docs/architecture.md)

## 🔩 The methods

<table>
<tr><th width="160" align="left">Method</th><th width="300" align="left">How it decides</th><th width="190" align="left">Good at</th><th width="190" align="left">Weak at</th></tr>
<tr><td>🎲 Random order</td><td>It does not decide. It is the line to beat.</td><td>Showing how much is luck</td><td>Everything else</td></tr>
<tr><td>🔤 <a href="src/aislerank/keyword.py">Keyword search</a></td><td>Counts equal words. Rare words give more points. The index is written by hand, without a search library.</td><td>Exact words, speed, clear reasons</td><td>"Sofa" and "couch"</td></tr>
<tr><td>🧠 <a href="src/aislerank/meaning.py">Semantic search</a></td><td>Turns each text into 384 numbers. Similar meaning gives similar numbers.</td><td>Different words with the same meaning</td><td>Speed, and saying why</td></tr>
<tr><td>🎓 <a href="src/aislerank/training.py">Trained model</a></td><td>The same model after practising with 12,000 judged searches</td><td>Knowing what shoppers want</td><td>Needs an hour of training</td></tr>
<tr><td>🤝 <a href="src/aislerank/fusion.py">Both combined</a></td><td>Looks only at the places in both lists. A product that is high in both wins.</td><td>Covering the mistakes of one method</td><td>Two methods have to run</td></tr>
</table>

**What was trained, and what not?** MiniLM was made and trained by other people. This project trained it further, which is
called *fine-tuning*. It did not start from zero.

Two real searches show that both methods have good and bad days. The best place is on the left:

<img src="docs/assets/shelves.svg" alt="Two searches with ten products each. For sunglasses without nose pads, keyword search starts with an exact product and semantic search with an irrelevant one. For snack bars without sugar, it is the other way round." width="840">

I picked these two searches because the methods disagree. The fair answer needs all 1,000.

## 🔬 How the experiment works

1. **Same products for everybody.** For each search, all methods sort the same judged products.
2. **Same score for everybody.** NDCG@10 gives points for good products, and most points for the first places.
3. **Compare search by search.** Some searches are hard for every method. Comparing pairs removes this effect.
4. **Check for luck.** A 95% interval shows how much the gain could move. If it includes zero, the gain is not proven.
5. **Lock the final exam.** 2,000 test searches wait until all decisions are made.

<details>
<summary>🔧 The rules behind it, for engineers</summary>

<br>

<table>
<tr><th width="320" align="left">Rule</th><th width="520" align="left">Why</th></tr>
<tr><td>Split by search and not by row</td><td>Products of one search in two sets would leak answers.</td></tr>
<tr><td>Shuffle the rows</td><td>Equal scores keep the row order, so the order must not give away the labels.</td></tr>
<tr><td>Gains E 1, S 0.1, C 0.01, I 0</td><td>The same values as in Amazon's paper.</td></tr>
<tr><td>Bootstrap with 5,000 rounds</td><td>Draws the 1,000 measured differences again, with replacement. It does <b>not</b> create new customers.</td></tr>
<tr><td>Compare BM25 with a library</td><td>An own index can have own mistakes. A test looks for them.</td></tr>
<tr><td>Fixed seeds and file checks</td><td>Another computer gets the same data and the same order.</td></tr>
</table>

</details>

## 📊 Results, and what they mean

The program writes these tables from [validation.json](reports/validation.json). Nobody types a number by hand.

<!-- results -->
### 🏅 The scores

Averages over all searches. Higher is better, except in the last column.

<table>
<tr><th width="320" align="left">Method</th><th width="110" align="left">NDCG@10</th><th width="110" align="left">MRR@10</th><th width="150" align="left">First product is right</th><th width="150" align="left">First product is wrong</th></tr>
<tr><td>Random order</td><td>0.573</td><td>0.611</td><td>43.4%</td><td>17.0%</td></tr>
<tr><td>Keyword search (BM25)</td><td>0.705</td><td>0.754</td><td>62.4%</td><td>10.6%</td></tr>
<tr><td>Semantic search (ready-made MiniLM)</td><td>0.713</td><td>0.765</td><td>64.3%</td><td>8.6%</td></tr>
<tr><td>Semantic search, trained in this project</td><td>0.734</td><td>0.788</td><td>67.4%</td><td>8.2%</td></tr>
<tr><td>Keyword and ready-made MiniLM combined</td><td>0.722</td><td>0.778</td><td>64.9%</td><td>9.8%</td></tr>
<tr><td>Keyword and trained model combined</td><td>0.736</td><td>0.794</td><td>67.8%</td><td>8.1%</td></tr>
</table>

### 🍀 Better, or only lucky?

If the range includes zero, it may have been luck.

<table>
<tr><th width="280" align="left">Compared</th><th width="160" align="left">Gain in NDCG@10</th><th width="200" align="left">95% interval</th><th width="200" align="left">Verdict</th></tr>
<tr><td>Keyword against random</td><td>+0.133</td><td>+0.117 to +0.149</td><td>✅ better</td></tr>
<tr><td>Semantic against keyword</td><td>+0.008</td><td>-0.004 to +0.019</td><td>🤷 not proven</td></tr>
<tr><td>Trained against semantic</td><td>+0.021</td><td>+0.013 to +0.030</td><td>✅ better</td></tr>
<tr><td>Trained against keyword</td><td>+0.029</td><td>+0.018 to +0.040</td><td>✅ better</td></tr>
<tr><td>Combined against keyword</td><td>+0.016</td><td>+0.009 to +0.024</td><td>✅ better</td></tr>
<tr><td>Combined against semantic</td><td>+0.009</td><td>+0.003 to +0.015</td><td>✅ better</td></tr>
<tr><td>Combined with trained against trained</td><td>+0.002</td><td>-0.004 to +0.008</td><td>🤷 not proven</td></tr>
</table>

### 🧗 Difficult kinds of searches

The same NDCG@10, but only for one kind of search at a time.

<table>
<tr><th width="240" align="left">Kind of search</th><th width="120" align="left">Searches</th><th width="160" align="left">Keyword</th><th width="160" align="left">Semantic</th><th width="160" align="left">Trained</th></tr>
<tr><td>says without, not or no</td><td>65</td><td>0.578</td><td>0.527</td><td>0.587</td></tr>
<tr><td>contains a number</td><td>217</td><td>0.697</td><td>0.692</td><td>0.739</td></tr>
<tr><td>one or two words</td><td>198</td><td>0.716</td><td>0.734</td><td>0.754</td></tr>
<tr><td>six or more words</td><td>135</td><td>0.655</td><td>0.658</td><td>0.696</td></tr>
</table>
<!-- /results -->

**What do these numbers say?**

🎲 **Random order already gets 0.573.** 43% of the pairs are exact matches, so even closed eyes find some. A score only means
something next to this line.

🔤 **Keyword search is hard to beat.** Shoppers often type words that are also in the title, such as a brand or a size.

🤷 **The ready-made AI is not proven better.** Its average is a little higher. But the interval goes from a small loss to a
small gain, so this may be luck. "Not proven" does not mean "equal". It means that these searches cannot decide it.

🎓 **The trained AI is proven better.** It gains 0.029 on keyword search, and the whole interval is above zero. In
these tests, the first product is right in 67 of 100 searches. With keyword search, it is 62 of 100.

🤝 **Two weak friends are stronger together.** The ready-made AI alone was not proven better than keyword search. Both
together are, and nothing had to be trained. But together with the trained model, the extra gain is not proven. So a shop
without training data could start with combining, and a shop with a trained model may not need it.

🚫 **The word "without" gives everybody a bad day.** On 65 searches with "without", "not" or "no", the AI looked weaker. But
65 is a small group, so I looked again with 954 other searches:

<table>
<tr><th width="360" align="left">Kind of search</th><th width="160" align="left">Searches</th><th width="160" align="left">Keyword</th><th width="160" align="left">Semantic</th></tr>
<tr><td>says without, not or no</td><td>954</td><td>0.540</td><td>0.552</td></tr>
<tr><td>other searches</td><td>954</td><td>0.713</td><td>0.711</td></tr>
</table>

So my first idea was wrong. These searches are hard for **both** methods, and the AI is not worse at them. A small group had
told a nice story that was not true. Source: [without.json](reports/without.json)

💶 **Better is not free.** The trained model needs a training, more computing power, and somebody who takes care of it. A
shop has to decide if the gain is worth it.

**And the speed?** For 95 of 100 searches, sorting takes less than 0.2 ms with keywords and 10 ms with the model. This is
only the sorting of about 20 products on one computer. It is **not** the speed of a website or an API.

## 🎓 How the model went to school

The model practises like a pupil with a teacher:

```mermaid
flowchart LR
    A[📖 Read a search<br/>and its products] --> B[✍️ Give every<br/>product points]
    B --> C[👩‍🏫 Compare with<br/>the people's labels]
    C --> D[🔧 Change the model<br/>a tiny bit]
    D -->|2,000 times| A
    classDef step fill:#DBEAFE,stroke:#1D4ED8,color:#172554
    class A,B,C,D step
```

This took about an hour on a normal computer without a graphics card. The program is
[training.py](src/aislerank/training.py), written with PyTorch.

**Did it only learn by heart?** That would be cheating, so I checked. 18% of the validation products also appear in the
training. But on the 234 searches with only new products, the trained model is still proven better: 0.758 against 0.735 for
keyword search. Source: [seen-products.json](reports/seen-products.json)

**Smaller, but not for free.** The trained model stores each number with 4 bytes. With 1 byte, it fits into this repository:

<table>
<tr><th width="240" align="left">Version</th><th width="200" align="left">File</th><th width="200" align="left">NDCG@10</th><th width="200" align="left">Slowest 5% take longer than</th></tr>
<tr><td>Large, 4 bytes</td><td>90 MB</td><td>0.741</td><td>2.1 ms</td></tr>
<tr><td>Small, 1 byte</td><td>23 MB</td><td>0.734</td><td>1.7 ms</td></tr>
</table>

The small version loses a little quality, and this loss is proven. All results on this page use the small one, because that
is the one you can download. Source: [compressed.json](reports/compressed.json)

## 🚪 The release check

A new method may only replace the old one if it passes three rules. I fixed the rules **before** the trained model was ready,
because rules that are written after a result always fit the result:

<table>
<tr><th width="280" align="left">Rule</th><th width="560" align="left">In simple words</th></tr>
<tr><td>📈 Proven better</td><td>"Could be luck" is a no.</td></tr>
<tr><td>🩹 No hidden damage</td><td>It may not be proven worse for any difficult kind of search.</td></tr>
<tr><td>⏱️ Fast enough</td><td>Even a slow search is sorted within 100 milliseconds.</td></tr>
</table>

This is what happened when both AI models asked for the job of keyword search:

<table>
<tr><th width="280" align="left">Rule</th><th width="280" align="left">🧠 Ready-made model</th><th width="280" align="left">🎓 Trained model</th></tr>
<tr><td>📈 Proven better</td><td>❌ No</td><td>✅ Yes</td></tr>
<tr><td>🩹 No hidden damage</td><td>❌ No, "without" was worse</td><td>✅ Yes</td></tr>
<tr><td>⏱️ Fast enough</td><td>✅ Yes</td><td>✅ Yes</td></tr>
<tr><td><b>Decision</b></td><td><b>Refused</b></td><td><b>Released</b></td></tr>
</table>

So the trained model is now the current method in [released.json](models/released.json). The second rule is strict on purpose:
the 65 searches with "without" were enough for a no, although a larger group later told another story. The ready-made model
would also have failed because of the first rule.

If something goes wrong later, one command brings the old method back:

```bash
python -m aislerank.release back
```

**The final test is locked, too.** The program refuses to open the 2,000 test searches until I have written down
[my prediction](docs/my-prediction.md). After that, it runs exactly once.

## 🔎 The search page

Type a search and see both methods next to each other, with the time each one needed:

<img src="docs/assets/search-page.png" alt="The search page: one search box, and the best products of keyword search and semantic search side by side" width="840">

**Start it** in the project folder, then open <http://localhost:8000>:

```bash
pip install -e ".[web]"
python -m aislerank.web
```

The first start takes a few minutes, because the model has to read about 19,500 products once. Or use Docker, a box in which
everything is already installed:

```bash
docker build -t aislerank .
docker run -p 8000:8000 aislerank
```

Other programs can ask the same server through its **API**, an agreed address that answers with data:

```bash
curl "localhost:8000/api/search?q=red+shoes&limit=3"
```

**What if many people search at once?** A small test sends 400 searches from 1, 4 and 16 shoppers:

<table>
<tr><th width="210" align="left">Shoppers at once</th><th width="210" align="left">Searches per second</th><th width="210" align="left">Usual waiting time</th><th width="210" align="left">Slowest 5% wait longer than</th></tr>
<tr><td>1</td><td>36</td><td>28 ms</td><td>33 ms</td></tr>
<tr><td>4</td><td>52</td><td>76 ms</td><td>108 ms</td></tr>
<tr><td>16</td><td>52</td><td>300 ms</td><td>428 ms</td></tr>
</table>

More shoppers do not get more answers per second here. They only wait longer, because the 4 processor cores are busy. A real
shop would add more computers.

One computer ran the shoppers and the server together. So this is a first check and not a promise for
a real shop. Source: [load-test.json](reports/load-test.json)

## 🤖 An AI agent that tries to improve the search

Keyword search has settings, for example: should "shoe" and "shoes" count as the same word? I call them *dials*, like on a
radio. A small AI agent turns these dials, measures the result, and decides what to try next.

```mermaid
flowchart LR
    G[🤖 Agent<br/>small language model] -->|asks| S[🔌 MCP server<br/>5 tools, fixed rules]
    S -->|"try, 8 times"| P[(1,000 practice<br/>searches)]
    S -->|"confirm, once"| V[(1,000 validation<br/>searches)]
    P & V --> R[📄 Report]
    R --> H[🙋 I read it<br/>and decide]
    classDef step fill:#DBEAFE,stroke:#1D4ED8,color:#172554
    classDef data fill:#FBF6EC,stroke:#A67C45,color:#3F2E16
    class G,S,H step
    class P,V,R data
```

**MCP** is like a wall socket for AI assistants: one shape, and every assistant fits. So Claude or VS Code can use the same
tools. The rules are in the code. The agent cannot see the locked test, and it cannot change the search.

This is what the agent did, with a model that runs on a normal computer:

<!-- agent -->
<table>
<tr><th width="360" align="left">What it tried</th><th width="110" align="left">Gain</th><th width="210" align="left">95% interval</th><th width="160" align="left">Verdict</th></tr>
<tr><td><code>ignore_small_words</code> on</td><td>+0.0015</td><td>-0.0000 to +0.0031</td><td>🤷 not proven</td></tr>
<tr><td><code>b</code> 0.0</td><td>-0.0084</td><td>-0.0139 to -0.0030</td><td>❌ worse</td></tr>
<tr><td><code>same_word_forms</code> on</td><td>+0.0067</td><td>+0.0020 to +0.0115</td><td>✅ better</td></tr>
<tr><td><code>word_pairs</code> 1.0</td><td>-0.0029</td><td>-0.0076 to +0.0015</td><td>🤷 not proven</td></tr>
<tr><td><code>coverage</code> 5.0</td><td>+0.0000</td><td>-0.0026 to +0.0026</td><td>🤷 not proven</td></tr>
<tr><td><code>numbers</code> 1.0</td><td>+0.0027</td><td>+0.0009 to +0.0045</td><td>✅ better</td></tr>
<tr><td><code>same_word_forms</code> on, <code>numbers</code> 1.0</td><td>+0.0093</td><td>+0.0044 to +0.0145</td><td>✅ better</td></tr>
</table>

**Confirmed on 1,000 other searches:** from 0.705 to 0.715. That is a
gain of +0.010 (+0.005 to +0.015), so it is
proven.

**Against random settings:** the agent was better in 0 of 20
rounds. Its best gain on the practice searches was +0.0093. Random settings
with the same number of tries reached +0.0096 to +0.0192.
<!-- /agent -->

**What do I learn from this?** The settings are really better. But the agent is not the hero: closed eyes and a bit of luck
found even better settings. It found the useful dial for word forms, and then used most of its tries on others. So the
workbench brings the value here, and a clever name like "AI agent" proves nothing.

I have not changed the search yet. How to start the agent or connect an own assistant: [agent and MCP](docs/agent.md)

## 🔍 Mistakes, and what they teach

Searches by real people are not tidy. These are from the 1,000:

> 🪢 **"jump rope without the rope"** sounds like a joke, but cordless jump ropes exist.
>
> 🎧 **"1 airpod not charging case"** Is the case not charging, or is the case not wanted?
>
> 😮‍💨 **"definitely not paid enough for this"** A mood, or the text on a mug?

What the experiment teaches so far:

- **An average hides things.** The groups of difficult searches show weak spots that one number does not show.
- **"Without sugar" and "with sugar" look alike for the model.** Both are about sugar. Keyword search has the same problem.
- **Distrust small groups.** The story about "without" was gone after looking at more searches.
- **Start simple.** Without the keyword baseline, the ready-made AI would look like a big success.

30 wrong first places are collected in [failures.csv](reports/failures.csv). The reasons are empty, because reading them is
[my task](docs/my-contribution.md).

## 🚀 Quick start

You need [Python 3.12 or newer](https://www.python.org/downloads/) and [Git](https://git-scm.com/). Copy the block for your
computer.

**Windows, PowerShell**

```powershell
git clone https://github.com/rubak714/aislerank
cd aislerank
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
```

**Windows, Git Bash**

```bash
git clone https://github.com/rubak714/aislerank
cd aislerank
python -m venv .venv
source .venv/Scripts/activate
pip install -e ".[dev]"
```

**Linux and macOS**

```bash
git clone https://github.com/rubak714/aislerank
cd aislerank
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

**Then, on every computer**

```bash
pytest                       # all tests, a few seconds
python -m aislerank check    # repeats the experiment, about 3 minutes on 4 processor cores
```

The first `check` downloads the language model (83 MB). The 1,000 searches are already included.

<details>
<summary>⚠️ PowerShell says that running scripts is disabled?</summary>

<br>

Allow it for this one window, then activate again:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
```

</details>

<details>
<summary>⌨️ All commands</summary>

<br>

<table>
<tr><th width="320" align="left">Command</th><th width="520" align="left">What it does</th></tr>
<tr><td><code>python -m aislerank check</code></td><td>Repeats the experiment and compares it with the saved report</td></tr>
<tr><td><code>python -m aislerank evaluate</code></td><td>Runs the experiment and writes a new report</td></tr>
<tr><td><code>python -m aislerank.training</code></td><td>Trains the model, about an hour. Needs <code>data</code> first and <code>pip install -e ".[train]"</code></td></tr>
<tr><td><code>python -m aislerank.release try trained</code></td><td>Asks if the trained model may replace the current method</td></tr>
<tr><td><code>python -m aislerank.web</code></td><td>Starts the search page</td></tr>
<tr><td><code>python -m aislerank.load_test</code></td><td>Sends many searches to the running page</td></tr>
<tr><td><code>python -m aislerank failures</code></td><td>Collects 30 searches with a wrong first product</td></tr>
<tr><td><code>python -m aislerank pictures</code></td><td>Draws the example searches and prepares the game</td></tr>
<tr><td><code>python -m aislerank handsort</code></td><td>Adds my own game result to the table</td></tr>
<tr><td><code>python -m aislerank declare</code></td><td>Writes the contribution record</td></tr>
<tr><td><code>python -m aislerank data</code></td><td>Builds all data sets again, 1.2 GB to download</td></tr>
</table>

</details>

## 📁 Code structure

```text
aislerank/
├── src/aislerank/     the program: one file, one job
│   ├── data.py            picks and splits the searches
│   ├── keyword.py         keyword search (BM25)
│   ├── meaning.py         semantic search (MiniLM)
│   ├── fusion.py          combines two rankings
│   ├── metrics.py         NDCG, MRR and the check for luck
│   ├── training.py        teaches the model (PyTorch)
│   ├── evaluate.py        the experiment
│   ├── release.py         the release check
│   ├── final_test.py      runs once, still locked
│   ├── web.py             search page and API
│   ├── load_test.py       many searches at once
│   ├── workbench.py       settings to try out
│   ├── mcp_server.py      tools for AI assistants
│   └── agent.py           the AI agent
├── tests/             what must never break
├── data/              1,000 validation and 1,000 practice searches
├── models/            the trained model
├── experiments/       three smaller questions, each with its own report
├── reports/           measured results
└── docs/              explanations, pictures and the game
```

What goes into each file and what comes out: [architecture](docs/architecture.md#what-each-file-does)

## 🧪 Tests and automatic checks

A wrong ruler gives wrong results. So the ruler is tested first:

<table>
<tr><th width="280" align="left">What is checked</th><th width="560" align="left">How</th></tr>
<tr><td>The score</td><td>Compared with a calculation by hand</td></tr>
<tr><td>Keyword search</td><td>Compared with the library <code>bm25s</code></td></tr>
<tr><td>The check for luck</td><td>A steady gain must be proven, and pure noise must not</td></tr>
<tr><td>The training</td><td>The right order must cost less than the wrong one, and no search may get lost</td></tr>
<tr><td>The release check</td><td>Worse, lucky, damaging and slow methods must all be refused</td></tr>
<tr><td>The final test</td><td>It must not start early, and not twice</td></tr>
<tr><td>The agent</td><td>A fake model tries to break the rules: more tries, forbidden tools, nonsense</td></tr>
<tr><td>The search page</td><td>Senseless searches are refused, and GitHub starts the Docker box for every change</td></tr>
<tr><td>The data</td><td>No search may be in two sets</td></tr>
<tr><td>This README</td><td>Tables must match the report, and links to files must work</td></tr>
<tr><td>The contribution record</td><td>A date without a proof is refused</td></tr>
</table>

GitHub runs [all tests](.github/workflows/ci.yml) on Linux and Windows for every change. A second workflow
[repeats the whole experiment](.github/workflows/repeat-the-shift.yml) when code or data changes.

## 🚧 Current limits

- **Sorting is measured, finding is not.** The scores are about products that were already selected. The search page also has
  to find them among all products, and nobody has judged how well it does that.
- **English only,** with title, brand and colour. Descriptions and pictures are not used.
- **One training run.** The settings were tried briefly on fewer searches, and then the model was trained once. Other settings
  may be better.
- **No public website and no monitoring.** The search page runs on your own computer.
- **Labels are opinions.** People can disagree about what is exact.
- **The locked test is not perfectly fresh.** About a quarter of its products also appear in Amazon's training part, with
  other searches.
- **No sales numbers.** A better order does not prove that anybody buys more.

## 🤝 Development approach and personal contributions

I develop this project with AI assistance, and I want to be open about it. Claude, an AI assistant, wrote the code, the tests
and these texts, following my goals and feedback. The next step is to rebuild the core parts myself, one by one. The tests
decide if my version holds.

<!-- declaration -->
<table>
<tr><th width="340" align="left">In the box</th><th width="260" align="left">Packed by</th><th width="140" align="left">Rebuilt by me</th><th width="100" align="left">Proof</th></tr>
<tr><td>The goal, the job it is for, and the rule that nothing is claimed that did not happen</td><td>Rubaiya</td><td></td><td></td></tr>
<tr><td>The topic of product search and the dataset</td><td>ChatGPT suggested them, Rubaiya chose them</td><td></td><td></td></tr>
<tr><td><a href="src/aislerank/fusion.py">Combining two rankings</a></td><td>First reserved for Rubaiya, who then asked Claude to write it</td><td>not yet</td><td></td></tr>
<tr><td><a href="src/aislerank/metrics.py">The score for one ranking</a></td><td>Claude</td><td>not yet</td><td></td></tr>
<tr><td><a href="src/aislerank/metrics.py">The interval that tells luck from progress</a></td><td>Claude</td><td>not yet</td><td></td></tr>
<tr><td><a href="src/aislerank/keyword.py">The keyword index</a></td><td>Claude</td><td>not yet</td><td></td></tr>
<tr><td><a href="src/aislerank/data.py">Splitting the queries</a></td><td>Claude</td><td>not yet</td><td></td></tr>
<tr><td><a href="src/aislerank/meaning.py">Search by meaning</a></td><td>Claude</td><td>not yet</td><td></td></tr>
<tr><td><a href="src/aislerank/training.py">Training the model</a></td><td>Claude</td><td>not yet</td><td></td></tr>
<tr><td><a href="src/aislerank/release.py">Release check and locked final test</a></td><td>Claude</td><td></td><td></td></tr>
<tr><td><a href="src/aislerank/web.py">Search page, API and load test</a></td><td>Claude</td><td></td><td></td></tr>
<tr><td><a href="docs/agent.md">Workbench, MCP server and agent</a></td><td>Rubaiya asked for it, Claude wrote it</td><td></td><td></td></tr>
<tr><td>Tests, documents, drawings and the hand sort page</td><td>Claude</td><td></td><td></td></tr>
<tr><td><a href="docs/index.html">Rubaiya's hand sort</a></td><td>open</td><td></td><td></td></tr>
</table>

**Rebuilt by hand so far: 0 of 7.**
<!-- /declaration -->

A part only gets a date together with a proof, and a [test](tests/test_declaration.py) checks this. My open tasks:
[my contribution](docs/my-contribution.md)

## 🚦 Development roadmap

<img src="docs/assets/route.svg" alt="Four milestones: measure is built with personal parts still open, learn and serve are built, release has a check and a locked final test." width="840">

<table>
<tr><th width="200" align="left">Milestone</th><th width="440" align="left">Goal</th><th width="200" align="left">Status</th></tr>
<tr><td>1. Measure</td><td>Fair experiment, also with both methods combined</td><td>🟡 Built, my parts are open</td></tr>
<tr><td>2. Learn</td><td>Teach a model with the training searches</td><td>✅ <a href="#-how-the-model-went-to-school">Built, proven better</a></td></tr>
<tr><td>3. Serve</td><td>Search page, API and speed test</td><td>✅ <a href="#-the-search-page">Built</a></td></tr>
<tr><td>4. Release</td><td>Refuse worse models, then open the final exam once</td><td>🟡 <a href="#-the-release-check">Check built</a>, exam locked</td></tr>
</table>

Each change starts as an [issue](https://github.com/rubak714/aislerank/issues), gets its own branch and pull request, and must
pass all checks.

## 📚 References and thanks

- **Data:** [Shopping Queries Dataset](https://github.com/amazon-science/esci-data) by Amazon, Apache License 2.0.
  `data/validation.parquet` and `docs/game-data.js` are changed extracts: English only, a selection of searches, brand and
  colour added to the title. Paper: Reddy et al., [arXiv 2206.06588](https://arxiv.org/abs/2206.06588)
- **Model:** [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2) by the Sentence Transformers
  project, Apache License 2.0, in the ONNX version hosted by Chroma. `models/trained` is a changed version of it.
- **BM25:** Robertson and Zaragoza, [The Probabilistic Relevance Framework](https://doi.org/10.1561/1500000019)
- **Coding rules** in [CLAUDE.md](CLAUDE.md) from
  [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (MIT)
- **AI assistance:** Claude by Anthropic. ChatGPT suggested the topic of product search.
- **License:** [MIT](LICENSE) for the code
