# 📖 Glossary

Every abbreviation and important word in this project, in simple English. Each entry says what it means, gives an
example, and explains why AisleRank needs it.

**Status:** ✅ used in the code today · 🔜 a planned step, not built yet

**Jump to:** [A](#a) · [B](#b) · [C](#c) · [D](#d) · [E](#e) · [F](#f) · [H](#h) · [I](#i) · [L](#l) · [M](#m) ·
[N](#n) · [O](#o) · [P](#p) · [R](#r) · [S](#s) · [T](#t) · [V](#v)

## A

### Agent ✅

**In simple words:** A language model that may use tools, look at the result, and decide what to do next. \
**Example:** A helper who may turn the dials of a radio and listens after each turn. \
**Why it matters here:** One agent looks for better settings of the keyword search. It is compared with random settings, and
it lost. See [agent.py](../src/aislerank/agent.py) and [the page about it](agent.md).

### AI ✅

**Full name:** Artificial Intelligence \
**In simple words:** Software that does tasks we normally connect with human thinking. \
**Example:** A program that understands that "sofa" and "couch" mean almost the same. \
**Why it matters here:** One of the two search methods uses an AI language model. The other one does not. The project
checks whether the AI is really better. See [meaning.py](../src/aislerank/meaning.py).

### API ✅

**Full name:** Application Programming Interface \
**In simple words:** An agreed way for one program to ask another program for something. \
**Example:** A shop page sends a search and gets a sorted list back. \
**Why it matters here:** The search page gets its products from an API, and other programs can use the same
address. See [web.py](../src/aislerank/web.py).

## B

### Baseline ✅

**In simple words:** The simple solution that a new solution has to beat. \
**Example:** Before buying a sports car for the city, compare it with the bus. \
**Why it matters here:** There are two baselines: random order and keyword search. Without them, a score of 0.71 would
say nothing. See [evaluate.py](../src/aislerank/evaluate.py).

### BM25 ✅

**Full name:** Best Matching 25 (the 25th version its inventors tried) \
**In simple words:** A formula that gives a product points for words it shares with the search. Rare words give more
points. \
**Example:** For "waterproof hiking boots", the word "waterproof" helps more than a word that is in every title. \
**Why it matters here:** It is the keyword search of this project, written without a search library. See
[keyword.py](../src/aislerank/keyword.py) and
[the original overview by Robertson and Zaragoza](https://doi.org/10.1561/1500000019).

### Bootstrap confidence interval ✅

**In simple words:** A way to see how much a result could change if the searches had been a bit different. \
**Example:** Put 1,000 results on cards. Draw 1,000 cards, put each card back after drawing, and take the average. Do it
5,000 times and look at the range of the averages. \
**Why it matters here:** If the range of a gain includes zero, the gain is not proven. The method reuses the same 1,000
searches. It does not create new customers. See `paired_difference()` in [metrics.py](../src/aislerank/metrics.py).

## C

### CD 🔜

**Full name:** Continuous Delivery \
**In simple words:** Every tested change can go to the users quickly and safely. \
**Example:** A tested app update reaches the store without manual copying. \
**Why it matters here:** Nothing is deployed on the internet, so there is no CD. The [release check](../src/aislerank/release.py)
is the first step: it refuses a method that is not proven better.

### CI ✅

**Full name:** Continuous Integration \
**In simple words:** A robot that tests every change. \
**Example:** A change breaks a score. The robot shows a red cross before the change is accepted. \
**Why it matters here:** GitHub Actions runs all checks on Linux and Windows. See
[ci.yml](../.github/workflows/ci.yml).

### Complement ✅

**In simple words:** A product that belongs to the searched product, but is something else. \
**Example:** A headphone case, when somebody searches for headphones. \
**Why it matters here:** It is the C in [ESCI](#esci-).

### Cosine similarity ✅

**In simple words:** A number that says if two arrows point in the same direction. 1 means the same direction, 0 means
nothing in common. \
**Example:** The arrows for "sofa" and "couch" point almost the same way. "Sofa" and "banana" do not. \
**Why it matters here:** Semantic search gives every text an arrow, and sorts products by this number. See `score()` in
[meaning.py](../src/aislerank/meaning.py).

## D

### Data leakage ✅

**In simple words:** The answers of the test were visible before the test. \
**Example:** A student sees the exam the evening before. The grade is great and says nothing. \
**Why it matters here:** Each search goes completely into one data set, never into two. A test checks this. See
[data.py](../src/aislerank/data.py).

## E

### Embedding ✅

**In simple words:** A list of numbers that describes the meaning of a text. Similar texts get similar numbers. \
**Example:** Think of a map where "sneakers" and "running shoes" live in the same street. \
**Why it matters here:** Each search and each product becomes a list of 384 numbers. See
[meaning.py](../src/aislerank/meaning.py).

### ESCI ✅

**Full name:** Exact, Substitute, Complement, Irrelevant \
**In simple words:** Four labels that say how well a product fits a search. \
**Example:** Search "black wireless headphones": black wireless ones are E, white wireless ones S, a case C, a coffee mug
I. \
**Why it matters here:** The labels are the correct answers of the whole project. The data comes from
[Amazon's public Shopping Queries Dataset](https://github.com/amazon-science/esci-data).

## F

### Fine-tuning ✅

**In simple words:** Teaching a trained model a special job with more examples. \
**Example:** A cook who can cook already learns the recipes of one restaurant. \
**Why it matters here:** MiniLM learned from 12,000 judged shopping searches. After that, it was proven better than keyword
search. See [training.py](../src/aislerank/training.py).

## H

### Hybrid search 🔜

**In simple words:** Using keyword search and semantic search together. \
**Example:** Ask one friend who listens to every word, and one who understands what you mean. Then use both opinions. \
**Why it matters here:** The two methods make different mistakes. Together they are proven better than each alone. See
[fusion.py](../src/aislerank/fusion.py), which combines two lists by their places.

### Hugging Face 🔜

**In simple words:** A website where people share AI models and data. It can also run models for you. \
**Example:** A public library, but for models. \
**Why it matters here:** MiniLM was published there. The agent can ask a larger model there, but this was not tried yet. See
[agent and MCP](agent.md).

## I

### Inference ✅

**In simple words:** Using a trained model. Training is learning, inference is working. \
**Example:** Learning to read takes years. Reading a sign takes a second. \
**Why it matters here:** The project only uses a ready-made model today, so all model work here is inference. See
[meaning.py](../src/aislerank/meaning.py).

### Inverted index ✅

**In simple words:** A list that says for every word which products contain it. \
**Example:** The last pages of a school book: "whale, pages 12 and 40". \
**Why it matters here:** Keyword search looks up a few words and does not read every product. See
[keyword.py](../src/aislerank/keyword.py).

## L

### Latency ✅

**In simple words:** The time one answer takes. \
**Example:** The seconds between ordering a coffee and getting it. \
**Why it matters here:** The report measures how long sorting takes, and the [load test](../src/aislerank/load_test.py)
measures the complete answer of the search page. See [P95](#p95-).

## M

### MCP ✅

**Full name:** Model Context Protocol \
**In simple words:** A shared way for AI assistants to use tools. \
**Example:** A wall socket: one shape, and every lamp fits. \
**Why it matters here:** Claude, VS Code or the agent can use the same five tools, with the same rules. See
[mcp_server.py](../src/aislerank/mcp_server.py) and [the official page](https://modelcontextprotocol.io/).

### MiniLM ✅

**Full name:** all-MiniLM-L6-v2 ("mini language model", 6 layers, version 2) \
**In simple words:** A small language model that turns a text into 384 numbers. \
**Example:** It places "gym shoes" close to "sneakers". \
**Why it matters here:** It is the model behind semantic search. Other people trained it. See the
[model card](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2).

### ML ✅

**Full name:** Machine Learning \
**In simple words:** A program learns from examples, and nobody writes every rule. \
**Example:** Show it many emails marked "spam", and it learns to notice new spam. \
**Why it matters here:** Semantic search uses an ML model. Keyword search follows a fixed formula and does not learn.

### MLOps ✅

**Full name:** Machine Learning Operations \
**In simple words:** Everything that keeps an ML model useful after it was built: versions, checks, releases and
watching it work. \
**Example:** A car needs more than an engine. It also needs inspections. \
**Why it matters here:** Fixed data, repeatable scores, automatic checks and a release check exist. Watching a running
model is still missing, because nothing runs on the internet.

### MRR@10 ✅

**Full name:** Mean Reciprocal Rank, for the first 10 products \
**In simple words:** How early does the first exact product appear? \
**Example:** First place gives 1, second place 1/2, third place 1/3. Then take the average over all searches. \
**Why it matters here:** It shows how long a shopper has to look. See `reciprocal_rank()` in
[metrics.py](../src/aislerank/metrics.py).

## N

### NDCG@10 ✅

**Full name:** Normalized Discounted Cumulative Gain, for the first 10 products \
**In simple words:** A score from 0 to 1 for a sorted list. Good products at the top give the most points. \
**Example:** The right headphones in first place give full points. In tenth place, they give less than a third. \
**Why it matters here:** It is the main score of this project. See `ndcg()` in
[metrics.py](../src/aislerank/metrics.py).

### NLP ✅

**Full name:** Natural Language Processing \
**In simple words:** Computers working with human language. \
**Example:** Finding out that "w/o sugar" and "sugar free" mean the same. \
**Why it matters here:** Searches are written by people, with short forms, typos and moods.

## O

### ONNX ✅

**Full name:** Open Neural Network Exchange \
**In simple words:** A file format for models, a bit like PDF for documents. \
**Example:** A model is made in one tool and runs in another one. \
**Why it matters here:** The model runs with ONNX Runtime, without installing a large training tool such as PyTorch. See
[onnx.ai](https://onnx.ai/).

### Ollama ✅

**In simple words:** A program that runs language models on your own computer. \
**Example:** Like a music player, but for models. No internet is needed after the download. \
**Why it matters here:** The agent uses it, so no text leaves the computer. See [agent and MCP](agent.md).

## P

### P95 ✅

**Full name:** 95th percentile \
**In simple words:** 95 of 100 searches are faster than this time, and 5 are slower. \
**Example:** The average queue takes 3 minutes, but the unlucky people wait 15. P95 shows the unlucky people. \
**Why it matters here:** The report has the P95 for sorting about 20 products on one computer. It is not the waiting
time of a real shop. See [evaluate.py](../src/aislerank/evaluate.py).

## R

### Ranking ✅

**In simple words:** Putting things in order, the best first. \
**Example:** The list of results after a search. \
**Why it matters here:** This is the job of AisleRank. It gets a list of products and sorts it.

### Reproducibility ✅

**In simple words:** Somebody else does the same steps and gets the same result. \
**Example:** A good recipe works in another kitchen, too. \
**Why it matters here:** Data and seeds are fixed, and
[a workflow repeats the whole measurement](../.github/workflows/repeat-the-shift.yml) on a computer of GitHub.

### RRF 🔜

**Full name:** Reciprocal Rank Fusion \
**In simple words:** A known way to join several ranked lists by using the places and not the scores. \
**Example:** Two friends rank ten films. Films that are high on both lists end up on top. \
**Why it matters here:** It is one possible idea for [hybrid search](#hybrid-search-). See
[the paper by Cormack, Clarke and Büttcher](https://doi.org/10.1145/1571941.1572114).

## S

### Semantic search ✅

**In simple words:** Search by meaning, not by equal words. \
**Example:** "Something to keep my coffee hot" finds a thermos, although the word "thermos" was never typed. \
**Why it matters here:** It is the second search method of this project. See [meaning.py](../src/aislerank/meaning.py).

### Substitute ✅

**In simple words:** Not exactly what was searched, but it could do the job. \
**Example:** White headphones, when somebody wanted black ones. \
**Why it matters here:** It is the S in [ESCI](#esci-) and gives a tenth of the points of an exact product.

## T

### Test dataset ✅

**In simple words:** The final exam, used once at the very end. \
**Example:** Nobody practises with the real exam questions. \
**Why it matters here:** 2,000 searches are prepared and locked. No result has been measured on them yet.

### Throughput ✅

**In simple words:** How many answers a system gives in one second. \
**Example:** A bakery that serves 100 people in an hour has a higher throughput than one that serves 20. \
**Why it matters here:** The search page answers about 50 searches per second on one computer. See
[load-test.json](../reports/load-test.json).

### Tokenization ✅

**In simple words:** Cutting a text into small pieces that a computer can count. \
**Example:** "Red shoes" becomes "red" and "shoes". Language models also cut long words into parts. \
**Why it matters here:** Both search methods start with it. See `words()` in
[keyword.py](../src/aislerank/keyword.py) and the tokenizer in [meaning.py](../src/aislerank/meaning.py).

### Training dataset ✅

**In simple words:** The exercises a model learns from. \
**Example:** Homework with the answers at the end. \
**Why it matters here:** The model practises with 12,000 searches that are used for nothing else.
No current result uses them.

## V

### Validation dataset ✅

**In simple words:** The practice test. It is used to compare ideas before the final exam. \
**Example:** A mock exam shows what still has to be learned. \
**Why it matters here:** All results in the README come from these 1,000 searches. See
[validation.json](../reports/validation.json).

---

[⬅️ Back to the README](../README.md) · [The difficult ideas, explained three ways](explained-three-ways.md)
