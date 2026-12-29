# 🎤 Interview preparation

36 questions an interviewer could ask about this project. The answers are **sample explanations, written with AI help**,
to learn from. They do not say that Rubaiya can already explain all of them. A good way to use this page: cover the
answer, say your own one aloud, then compare.

⭐ marks the questions to practise first. They have a longer answer.

**Jump to:** [Business](#-business) · [Machine learning](#-machine-learning-basics) · [Data](#-data) ·
[Keyword search](#-keyword-search-and-data-structures) · [Semantic search](#-semantic-search) ·
[Measuring](#-measuring) · [Software](#-software-design-and-testing) · [Speed and growth](#-speed-growth-and-release) ·
[Lessons](#-lessons)

## 💼 Business

### ⭐ 1. What problem does this project solve?

**Short answer:** It sorts products for a search, and checks if a more complicated method is really better than a simple
one. \
**In easy words:** A shopper looks at the first few results. If they are wrong, the shopper leaves or searches again. \
**Deeper:** The task is re-ranking: the candidates are given, and the system orders them. Finding candidates in a full
catalogue is a separate step and not measured here. \
**They may ask next:** How would you measure the value for a business? *(With an online A/B test on purchases or repeated
searches. This project has only offline labels.)* \
**File:** [README](../README.md)

### 2. Why did you choose product search?

**Short answer:** The job ad names retail search matching, and Amazon published real, judged shopping searches. So the
problem is real and the data is legal to use. \
**File:** [job alignment](job-alignment.md)

### 3. Does your project show that customers would buy more?

**Short answer:** No. It shows how well an order agrees with the judgement of people. Sales need a test with real
customers. \
**File:** [README, limits](../README.md#-current-limits)

## 🧠 Machine learning basics

### ⭐ 4. Why do you need a baseline?

**Short answer:** A score alone has no meaning. It needs something to compare with. \
**In easy words:** "I ran 5 km in 30 minutes" is good or bad, depending on who runs next to you. \
**Deeper:** Random order already gets an NDCG@10 of about 0.57, because 43% of the judged products are exact. BM25 gets
about 0.71. Without these two, 0.71 for the model would look like a success. \
**They may ask next:** What if the baseline wins? *(Then use the baseline. It is cheaper and easier to repair.)* \
**File:** [evaluate.py](../src/aislerank/evaluate.py)

### 5. What is the difference between training and inference?

**Short answer:** Training changes the numbers inside a model. Inference only uses them. This project trains once
with PyTorch, and then only uses the result with ONNX Runtime. \
**File:** [training.py](../src/aislerank/training.py), [meaning.py](../src/aislerank/meaning.py)

### ⭐ 6. Which model did you use, and did you train it?

**Short answer:** all-MiniLM-L6-v2, a small ready-made language model. It was measured as it is, and then trained further
with 12,000 judged searches. \
**In easy words:** First test the bought bicycle. Then adjust it to your legs. \
**Deeper:** It is a transformer with 6 layers and 384 output numbers. It was trained by others to put similar texts close
together, and not to judge shop results. Fine-tuning raised NDCG@10 from 0.713 to 0.734. \
**They may ask next:** How did the fine-tuning work? *(For one query, turn the similarities of its products into
probabilities, and move them towards the labels. Compare on validation only.)* \
**File:** [training.py](../src/aislerank/training.py)

### 7. What is overfitting, and where could it happen here?

**Short answer:** A model learns its exercises by heart and fails with new ones. It can also happen to people: if I try 50
settings on the validation set, the best one may only fit that set. The locked test set shows it. For the trained model, I
also looked at 234 searches with only new products: the gain is still proven. \
**File:** [data.py](../src/aislerank/data.py)

## 📂 Data

### 8. What is in the ESCI dataset?

**Short answer:** Real shopping searches with products, and a label from people for each pair: Exact, Substitute,
Complement or Irrelevant. This project uses only English searches from the smaller, harder version. \
**File:** [data.py](../src/aislerank/data.py)

### ⭐ 9. What is data leakage, and how do you prevent it?

**Short answer:** Information from the test reaches the training. I split whole searches, so no search is in two sets. \
**In easy words:** Nobody may see the exam before the exam. \
**Deeper:** With a split by rows, products of the same query would be on both sides. A unit test checks that each
`query_id` has one part. The rows are also shuffled, because equal scores keep the row order, and the order could give
away the labels. \
**They may ask next:** Is there still a leak? *(A weak one: about a quarter of the test products also appear in Amazon's
training part with other queries. A stricter split would separate products too.)* \
**File:** [data.py](../src/aislerank/data.py), [test_data.py](../tests/test_data.py)

### 10. How did you handle missing values?

**Short answer:** Brand and colour are often missing. They become empty text, and extra spaces are removed. The title is
always there. \
**File:** `product_text()` in [data.py](../src/aislerank/data.py)

### 11. Why do you check the hash of downloaded files?

**Short answer:** If a file changes, the results change, and nobody would know why. The program stops instead. \
**File:** [download.py](../src/aislerank/download.py)

## 🔤 Keyword search and data structures

### ⭐ 12. Explain BM25.

**Short answer:** It adds points for each shared word. Rare words count more, repeating a word helps less and less, and
long titles get a small penalty. \
**In easy words:** "Waterproof" says more about what I want than "the". \
**Deeper:** Score = sum of idf × tf / (tf + k1 × (1 − b + b × length / average length)). k1 controls how fast repeating
stops helping, b controls the length penalty. \
**They may ask next:** What does BM25 do badly? *(Synonyms, typos, plurals, and the meaning of "without".)* \
**File:** [keyword.py](../src/aislerank/keyword.py)

### ⭐ 13. Which data structure is behind keyword search?

**Short answer:** An inverted index: a dictionary from each word to the products that contain it. \
**In easy words:** The word list at the end of a school book. \
**Deeper:** In Python, a dictionary of dictionaries. Finding a word takes O(1) on average. Scoring costs O(query words ×
candidates). The memory grows with the number of different word-product pairs. \
**They may ask next:** How do large search engines store it? *(As sorted, compressed lists on disk, in several parts, with
tricks to skip products that cannot win.)* \
**File:** [keyword.py](../src/aislerank/keyword.py)

### 14. What is the time complexity of building the index?

**Short answer:** O(T) for T words in all products, because each word is read a fixed number of times. Adding one product
would change the average length, so this simple version is built again from zero. \
**File:** [keyword.py](../src/aislerank/keyword.py)

### 15. Why did you not use a library?

**Short answer:** The goal is to understand the core data structure. A test compares the scores with the library `bm25s`.
In a company, I would start with a proven search engine. \
**File:** [test_keyword.py](../tests/test_keyword.py)

### 16. What do list comprehensions and `Counter` do in your code?

**Short answer:** A list comprehension builds a list in one line, for example the points of every product. `Counter`
counts how often each word appears. \
**File:** [keyword.py](../src/aislerank/keyword.py)

## 🧭 Semantic search

### ⭐ 17. What is an embedding?

**Short answer:** A list of numbers that stands for the meaning of a text. Similar texts get similar numbers. \
**In easy words:** An address on a map where similar things live close together. \
**Deeper:** The model gives one vector per token. The code averages the real tokens and makes the length 1, so the dot
product is the cosine similarity. \
**They may ask next:** Why make the length 1? *(Then only the direction counts, and one matrix multiplication scores all
products.)* \
**File:** [meaning.py](../src/aislerank/meaning.py)

### 18. Is the model worse than keyword search at "without"?

**Short answer:** No. It looked like that on 65 searches, but not on 954 others. Both methods have trouble: about 0.55 there,
and 0.71 on other searches. \
**In easy words:** "With sugar" and "without sugar" are both about sugar. The model puts them close together, and keyword
search finds the word "sugar" in both. \
**They may ask next:** What did you learn from it? *(A small group can tell a story that more data does not confirm.)* \
**File:** [without.json](../reports/without.json), [without.py](../experiments/without.py)

### 19. What is the difference between a bi-encoder and a cross-encoder?

**Short answer:** A bi-encoder reads query and product separately, so product vectors can be prepared. A cross-encoder
reads both together, is often more exact, and much slower. This project uses a bi-encoder. \
**File:** [meaning.py](../src/aislerank/meaning.py)

### 20. Why are texts sorted by length before the model reads them?

**Short answer:** All texts in one batch need the same length, so short ones are filled up. Similar lengths together mean
less filling and less wasted time. \
**File:** `embed()` in [meaning.py](../src/aislerank/meaning.py)

### 21. What would hybrid search add?

**Short answer:** The two methods make different mistakes, so combining them may help. It is not built or measured yet. \
**File:** [fusion.py](../src/aislerank/fusion.py)

## 📏 Measuring

### ⭐ 22. Explain NDCG@10.

**Short answer:** A score from 0 to 1 for the first ten results. Good products near the top count most. \
**In easy words:** Points for each product, multiplied by how visible its place is, divided by the best possible result. \
**Deeper:** DCG = sum of gain / log2(place + 1), and NDCG = DCG / ideal DCG. The gains are E 1, S 0.1, C 0.01, I 0. \
**They may ask next:** What is a weakness? *(A search without any exact product can still get 1, because the score only
compares with the best order of what is there.)* \
**File:** [metrics.py](../src/aislerank/metrics.py)

### 23. Why did you use MRR as well?

**Short answer:** MRR asks how early the first exact product appears. That is easy to explain. NDCG looks at all ten
places. \
**File:** [metrics.py](../src/aislerank/metrics.py)

### ⭐ 24. The ready-made model has a higher average. Why do you not say it is better?

**Short answer:** The gain is 0.008, and its 95% interval goes from −0.004 to +0.019. Zero is inside, so it may be luck. \
**In easy words:** Winning a card game by one point does not make you the better player. \
**Deeper:** The differences per query are resampled with replacement 5,000 times. "Not proven" does not mean "equal". It
means that 1,000 searches are not enough to decide. \
**They may ask next:** What would you do? *(Measure more searches, look at groups, or keep the simpler method.)* \
**File:** `paired_difference()` in [metrics.py](../src/aislerank/metrics.py)

### 25. Did you simulate 5,000 groups of customers?

**Short answer:** No. The bootstrap draws from the same 1,000 measured searches again and again. It shows how uncertain the
average is. It adds no new information about customers. \
**File:** [metrics.py](../src/aislerank/metrics.py)

### 26. Why is the comparison paired?

**Short answer:** Both methods sort the same searches. Some searches are hard for everybody. Looking at the difference per
search removes this noise. \
**File:** [metrics.py](../src/aislerank/metrics.py)

### 27. Why have you not opened the test set?

**Short answer:** It can be used honestly only once. Decisions are still open, so it stays locked. \
**File:** [data.py](../src/aislerank/data.py)

## 🧱 Software design and testing

### ⭐ 28. How is the code organised?

**Short answer:** One file, one job. Both search methods have the same function `score(query, product_ids)`. \
**In easy words:** Like plugs with the same shape: the socket does not care which lamp it is. \
**Deeper:** The experiment depends on this shared shape and not on a model. A third method needs one more entry and no new
evaluation code. In the tests, a small fake replaces the model. \
**They may ask next:** Is this an interface? *(Yes, an informal one, called duck typing in Python. A `Protocol` could
write it down.)* \
**File:** [architecture](architecture.md)

### ⭐ 29. How do you test ML code?

**Short answer:** Small functions get exact tests. The whole measurement is repeated and compared with the saved report. \
**In easy words:** First I check the ruler, and then I measure. \
**Deeper:** NDCG is compared with a calculation by hand, BM25 with a library, and the interval with steady gains and with
pure noise. A workflow repeats all 1,000 searches and allows a small difference, because processors round differently. \
**They may ask next:** What is not tested? *(The quality of the labels, and the behaviour with other languages.)* \
**File:** [tests](../tests), [repeat-the-shift.yml](../.github/workflows/repeat-the-shift.yml)

### 30. What does your CI do?

**Short answer:** For each pull request, it installs the project on Linux and Windows, checks the style and runs all
tests. \
**File:** [ci.yml](../.github/workflows/ci.yml)

### 31. How do you use AI when you program?

**Short answer:** Say it openly: an AI assistant wrote most of this code. The contribution record shows which parts were
rebuilt by hand, and a date there needs a proof. Prepare one part that you can write again live. \
**File:** [contribution record](../README.md#-development-approach-and-personal-contributions)

## ⚡ Speed, growth and release

### 32. How fast is it?

**Short answer:** The slowest 5% of searches take more than about 0.1 ms with keywords and 7 ms with the model, on one
computer and only for sorting about 20 products. The search page looks through all 19,500 products. With 16 shoppers at once, half of the answers came within
300 ms, and the slowest 5% needed more than 428 ms. Shoppers and server shared one computer. \
**File:** [validation.json](../reports/validation.json), [load-test.json](../reports/load-test.json)

### ⭐ 33. What changes with 100 million products?

**Short answer:** Two steps: first find a few hundred candidates quickly, then sort them carefully. \
**In easy words:** First walk to the right aisle, then compare the boxes. \
**Deeper:** Keyword candidates come from an inverted index in several parts. Vector candidates come from an approximate
nearest neighbour index, for example HNSW, which gives up a little accuracy for a lot of speed. A slower model sorts only
the candidates. \
**They may ask next:** Where would it break first? *(Here: memory, because all vectors are in one table. 100 million × 384
numbers × 4 bytes is about 154 GB.)* \
**File:** [architecture](architecture.md#how-it-could-grow)

### 34. How would you release a new model safely?

**Short answer:** Compare it with the current one on fixed searches, refuse it without a proven gain, start with a small
share of the traffic, and keep the old one ready. The refusal and the way back are built. Real traffic is missing. \
**File:** [release.py](../src/aislerank/release.py)

### 35. What would you monitor?

**Short answer:** Speed, errors, searches without results, and changes in the kind of searches. Changed searches are a
warning. Only new labels can prove that the quality fell. \
**File:** not built, see [job alignment](job-alignment.md)

## 🌱 Lessons

### ⭐ 36. What is the most important result?

**Short answer:** The ready-made AI model was not proven better than keyword search. After training with shopping data, it
was: +0.029, with an interval from +0.018 to +0.040. \
**In easy words:** Do not give the trophy before you checked the race. And training for the race helps. \
**Deeper:** The gain also holds on 234 searches in which every product is new for the model. So it did not only remember
products. The final test is still locked. \
**They may ask next:** What did *you* learn? *(Answer this one yourself. Nobody can prepare it for you.)* \
**File:** [README, results](../README.md#-results-and-what-they-mean)

---

[⬅️ Back to the README](../README.md) · [Learning guide](learning-guide.md) · [Glossary](glossary.md)
