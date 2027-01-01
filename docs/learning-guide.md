# 🎒 Learning guide

Twelve sessions, from Python lists to statistics. Each one uses real code from this repository and takes about an hour.
Tick a box only when you can explain the idea without looking.

**How to use it**

- Do one session at a time. Try first, then open the hint.
- The challenges break things on purpose. Do them on a practice branch: `git switch -c practice`
- To undo everything in a file: `git restore src/aislerank/keyword.py`
- Work with an AI as a tutor: ask for a question or a hint, never for the solution.

| | Session | File |
|---|---|---|
| ⬜ | [1. Lists, dictionaries and words](#session-1-lists-dictionaries-and-words) | `keyword.py` |
| ⬜ | [2. Sorting](#session-2-sorting) | `evaluate.py` |
| ⬜ | [3. Reading a test](#session-3-reading-a-test) | `tests/` |
| ⬜ | [4. The inverted index](#session-4-the-inverted-index) | `keyword.py` |
| ⬜ | [5. BM25 points](#session-5-bm25-points) | `keyword.py` |
| ⬜ | [6. Tables with pandas](#session-6-tables-with-pandas) | `data.py` |
| ⬜ | [7. Splitting without leaking](#session-7-splitting-without-leaking) | `data.py` |
| ⬜ | [8. Scoring a list with NDCG](#session-8-scoring-a-list-with-ndcg) | `metrics.py` |
| ⬜ | [9. Arrows and embeddings](#session-9-arrows-and-embeddings) | `meaning.py` |
| ⬜ | [10. Better, or lucky?](#session-10-better-or-lucky) | `metrics.py` |
| ⬜ | [11. Two lists become one](#session-11-two-lists-become-one) | `fusion.py` |
| ⬜ | [12. Reading mistakes](#session-12-reading-mistakes) | `reports/failures.csv` |

**Before you start:** install the project as in [Quick start](../README.md#-quick-start). `pytest` should show no failed
test.

---

## Session 1: lists, dictionaries and words

**🎯 Goal:** Understand how a sentence becomes countable words. \
**📂 File:** `words()` in [keyword.py](../src/aislerank/keyword.py) \
**📚 Know before:** what a list and a dictionary are

**💡 The idea:** A list keeps things in order: `["red", "shoe"]`. A dictionary connects a name with a value:
`{"red": 2}`. `Counter` is a dictionary that counts for you.

**✏️ Exercise:** Open Python with `python` and type:

```python
from collections import Counter
from aislerank.keyword import words

Counter(words("Red shoes, RED laces"))
```

Before you press Enter, write down what you expect.

**🔧 Challenge:** What does `words("T-shirt size 10.5")` return? Is this good for a shop? Write down one search where it
hurts.

**❓ Check yourself:** Why are all letters made small? What happens to the comma?

<details><summary>✅ How to check</summary>

The counter shows `red` 2 times, `shoes` 1 and `laces` 1. The second one gives `['t', 'shirt', 'size', '10', '5']`. A
search for shoe size 10.5 now also likes a size 5.

</details>

---

## Session 2: sorting

**🎯 Goal:** Turn points into an order. \
**📂 File:** `by_score()` in [evaluate.py](../src/aislerank/evaluate.py) \
**📚 Know before:** `zip()` and `lambda`, session 1

**💡 The idea:** `zip` puts each product next to its points, like closing a zipper. `sorted` puts the pairs in order. The
minus sign turns "small to large" into "large to small".

**✏️ Exercise:** On paper: what is `by_score(["a", "b", "c"], [1, 3, 1])`? Then run it.

**🔧 Challenge:** Two products have the same points. Who comes first? Change one character, so that the *worst* product
comes first, and run `pytest tests/test_evaluate.py`. Which test complains?

**❓ Check yourself:** What does "stable sorting" mean? Why could it be unfair if the data listed all good products
first?

<details><summary>✅ How to check</summary>

The answer is `['b', 'a', 'c']`. With equal points, the old order stays. That is why `data.py` shuffles the rows.

</details>

---

## Session 3: reading a test

**🎯 Goal:** Use a test as an explanation. \
**📂 File:** [test_metrics.py](../tests/test_metrics.py) \
**📚 Know before:** functions, `assert`

**💡 The idea:** A test says: "If I put this in, I want that out." It is documentation that can be run.

**✏️ Exercise:** Read only the names of the tests in the folder [tests](../tests). Guess what each file protects.

**🔧 Challenge:** In `metrics.py`, change `"S": 0.1` to `"S": 0.5`. Run `pytest`. Read the red text from the bottom to the
top. Then undo it.

**❓ Check yourself:** Which mistake would *no* test here find?

<details><summary>✅ How to check</summary>

At least one test in `test_metrics.py` fails and shows two different numbers. After `git restore`, everything is green
again.

</details>

---

## Session 4: the inverted index

**🎯 Goal:** Explain the most important data structure of this project. \
**📂 File:** `KeywordIndex.__init__()` in [keyword.py](../src/aislerank/keyword.py) \
**📚 Know before:** a dictionary inside a dictionary, session 1

**💡 The idea:** First, each product knows its words. Then the list is turned around: each word knows its products. A
search then opens only a few drawers and not the whole shop.

**✏️ Exercise:** Draw the index on paper for these products: `p1` "red shoe", `p2` "blue shoe", `p3` "red hat".

**🔧 Challenge:** Build an index for the three products and look inside:

```python
from aislerank.keyword import KeywordIndex

index = KeywordIndex({"p1": "red shoe", "p2": "blue shoe", "p3": "red hat"})
index.postings
```

Now add a fourth product with 30 words. Whose points change, and why?

**❓ Check yourself:** How many drawers are opened for the search "red shoe"? What does the index not know about the order
of words?

<details><summary>✅ How to check</summary>

`postings["shoe"]` contains `p1` and `p2`. Two drawers are opened. The new product changes the number of products and the
average length, so all points move a little.

</details>

---

## Session 5: BM25 points

**🎯 Goal:** Calculate one score by hand. \
**📂 File:** `KeywordIndex` in [keyword.py](../src/aislerank/keyword.py) \
**📚 Know before:** the logarithm, session 4

**💡 The idea:** Points = how rare is the word × how often is it here, with a brake. The brake stops a title that says
"shoe shoe shoe shoe" from winning.

**✏️ Exercise:** Take the three products of session 4. Calculate the points of `p1` for the search "red" with a pocket
calculator. All products have two words, so the length part is exactly 1.

**🔧 Challenge:** Set `B` to 0. What does the machine no longer care about? Which test fails?

**❓ Check yourself:** Why does a word that is in every product give almost nothing? Why is `K1` called a brake?

<details><summary>✅ How to check</summary>

Rarity: ln(1 + (3 − 2 + 0.5) / (2 + 0.5)) = ln(1.6) = 0.470. Then 0.470 × 1 / (1 + 1.5) = 0.188. Compare it with
`index.score("red", ["p1"])`. With `B = 0`, long and short titles are treated the same, and the comparison with the
library fails.

</details>

---

## Session 6: tables with pandas

**🎯 Goal:** Look at the real data. \
**📂 File:** [data.py](../src/aislerank/data.py) \
**📚 Know before:** rows, columns, sessions 1 and 2

**💡 The idea:** pandas is a spreadsheet for Python. `groupby` makes one pile for each search.

**✏️ Exercise:**

```python
import pandas as pd

pairs = pd.read_parquet("data/validation.parquet")
pairs.head()
pairs.label.value_counts(normalize=True)
```

Which label is the most common one?

**🔧 Challenge:** How many rows are there, and how many *different* products? Find the function yourself.

**❓ Check yourself:** What is the difference between a query, a product and a query-product pair?

<details><summary>💡 Hint</summary>

Look up `len()` and `nunique()`.

</details>
<details><summary>✅ How to check</summary>

19,858 rows, but 19,527 different products. Some products were judged for more than one search.

</details>

---

## Session 7: splitting without leaking

**🎯 Goal:** Explain data leakage with this code. \
**📂 File:** `choose_queries()` in [data.py](../src/aislerank/data.py) \
**📚 Know before:** training, validation and test, session 6

**💡 The idea:** Shuffle the *searches*, then deal them like cards. All products of a search stay together.

**✏️ Exercise:** Take 6 searches with 3 products each. Split them once by row and once by search, on paper. Where does an
answer leak?

**🔧 Challenge:** Call the function with another `seed`. What changes? What stays the same? Read
[test_data.py](../tests/test_data.py) and find the line that catches a leak.

**❓ Check yourself:** Why is a fixed seed useful? Why does the test part come from Amazon's own test part?

<details><summary>✅ How to check</summary>

With another seed, other searches are chosen, but the sizes stay the same. The test asks that every `query_id` has
exactly one part.

</details>

---

## Session 8: scoring a list with NDCG

**🎯 Goal:** Calculate NDCG by hand. \
**📂 File:** `ndcg()` in [metrics.py](../src/aislerank/metrics.py) \
**📚 Know before:** NumPy arrays, session 2

**💡 The idea:** Each place on the list has a value: 1.00, 0.63, 0.50 and so on. Multiply it with the gain of the product.
Then divide by the best possible result, so a perfect list always gets 1.

**✏️ Exercise:** Two products, first `I`, then `E`. What is the score? Use the values above.

**🔧 Challenge:** Find two *different* orders of `["E", "E", "I"]` that get the same NDCG. Then find an order of
`["S", "I"]` that gets a perfect 1, although nothing exact was found. Is this a weakness?

**❓ Check yourself:** What does `gains @ discount` do? Why is 0.8 for one search and 0.8 for another not the same shelf?

<details><summary>✅ How to check</summary>

`ndcg(["I", "E"])` is about 0.63. `ndcg(["S", "I"])` is 1: the score only says "the best that was possible with these
products".

</details>

---

## Session 9: arrows and embeddings

**🎯 Goal:** Explain search by meaning. \
**📂 File:** [meaning.py](../src/aislerank/meaning.py) \
**📚 Know before:** a vector is a list of numbers, session 8

**💡 The idea:** The model makes an arrow with 384 numbers for each text. All arrows get the same length. Then multiplying
two arrows tells you how similar their direction is.

**✏️ Exercise:** By hand: arrow `a = [3, 4]`. How long is it? Make it length 1. Now multiply it with itself:
`a @ a`.

**🔧 Challenge:** Compare texts of your choice (the first run downloads the model):

```python
from aislerank.meaning import MeaningIndex

index = MeaningIndex({"1": "sofa", "2": "couch", "3": "banana"})
index.score("sofa", ["1", "2", "3"])
```

Then try "with sugar" and "without sugar". What do you notice?

**❓ Check yourself:** Why is the average taken only over real tokens? Why can product arrows be made before the shopper
comes?

<details><summary>✅ How to check</summary>

The arrow has length 5, becomes `[0.6, 0.8]`, and `a @ a` is 1. "Couch" is much closer to "sofa" than "banana". "With" and
"without" are probably closer than a shopper would like.

</details>

---

## Session 10: better, or lucky?

**🎯 Goal:** Explain a confidence interval to a friend. \
**📂 File:** `paired_difference()` in [metrics.py](../src/aislerank/metrics.py) \
**📚 Know before:** average, percentile, session 8

**💡 The idea:** Draw the measured differences again and again from a bag, with putting back. If nearly all averages are
above zero, the gain is believable.

**✏️ Exercise:** Write ten differences on paper: `+1, +1, −1, 0, +1, −1, 0, +1, 0, −1`. Is the average proven to be above
zero? Guess first, then run the function with `new` as this list and `old` as ten zeros.

**🔧 Challenge:** Put the same list in 100 times (`list * 100`). What happens to the range, and why?

**❓ Check yourself:** Do the 5,000 rounds create new customers? What does "paired" mean here?

<details><summary>✅ How to check</summary>

With ten values, the range includes zero. With 1,000 values, it becomes about ten times narrower (the square root of
100). But careful: copying data is cheating. In real life, you need 1,000 *real* searches.

</details>

---

## Session 11: two lists become one

**🎯 Goal:** Understand `fuse_rankings()` so well that you can write it again without looking. \
**📂 File:** [fusion.py](../src/aislerank/fusion.py) \
**📚 Know before:** sessions 1, 2 and 3

**💡 The idea:** Two lists go in, one list comes out. The points of the two methods have different units, so only the places
count. Each list gives `1 / (60 + place)` points.

**✏️ Exercise:** On paper: list one is `a, b, c`. List two is `b, c, a`. Which order comes out? Calculate the three
sums, and check them with `python -c "print(1/61 + 1/63)"`.

**🔧 Challenge:** Turn your example into a sixth test in `tests/test_my_core_logic.py`. Then delete the inside of the function,
watch the tests fail, and write it again. More questions are in [my contribution](my-contribution.md).

**❓ Check yourself:** What happens with a product that is on only one list? What happens if two products are equal?

<details><summary>✅ How to check</summary>

`b` wins with 1/62 + 1/61 = 0.0325, then `a` with 1/61 + 1/63 = 0.0323, then `c` with 1/63 + 1/62 = 0.0320. After your own
version, all tests pass and `python -m aislerank check` still finds the same scores.

</details>

---

## Session 12: reading mistakes

**🎯 Goal:** Find out *why* a model fails. \
**📂 File:** [failures.csv](../reports/failures.csv) \
**📚 Know before:** the ESCI labels, session 9

**💡 The idea:** A score says how often something goes wrong. Only reading says why.

**✏️ Exercise:** Take five rows. Write a short reason in your own words for each one.

**🔧 Challenge:** Do all 30 and count your reasons. Which one would you fix first?

**❓ Check yourself:** Do you disagree with a label sometimes? What does this mean for the score?

<details><summary>✅ How to check</summary>

There is no solution. Every row has a reason, and you can defend your largest group with examples.

</details>

---

[⬅️ Back to the README](../README.md) · [Glossary](glossary.md) · [Interview preparation](interview-preparation.md)
