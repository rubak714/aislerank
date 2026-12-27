# ✋ My contribution

Four parts of this milestone are reserved for me, Rubaiya. Claude prepared the places and wrote no solution. An
entry gets a date only after I have done it.

| Part | Where | Status |
|---|---|---|
| [1. Combine two rankings](#-part-1-combine-two-rankings) | `src/aislerank/fusion.py` | open |
| [2. Read the failures](#-part-2-read-the-failures) | `reports/failures.csv` | open |
| [3. Sort by hand](#-part-3-sort-by-hand) | `docs/index.html` | open |
| [4. Rebuild the core](#-part-4-rebuild-the-core) | `customs-declaration.toml` | 0 of 6 |

## 🔀 Part 1: combine two rankings

`fuse_rankings(rankings)` gets several lists of product IDs, best first, and returns one list. Keyword search and
search by meaning make different mistakes, so together they may beat both.

Questions to decide first, on paper:

- Their scores have different scales. What can I use instead of the scores?
- How much more should place 1 count than place 2, and place 50 than place 51?
- What happens to a product that is in only one of the lists?
- Two products end up equal. How do I make sure the result is the same every time?
- How long does it take for `n` products in `m` lists?

A name to look up after thinking about it: *reciprocal rank fusion*.

Then write at least two tests in `tests/test_my_core_logic.py`, with the expected order worked out by hand
**before** writing the function. Finally run `python -m aislerank evaluate`. The row "Both combined" fills itself
in. If the result is "not proven", that is a finding and stays in the table.

## 🔍 Part 2: read the failures

`reports/failures.csv` holds 30 queries where the model put a product first that people judged irrelevant. For
each one, write a short reason into `my_reason`, for example *wrong size*, *only the topic fits*, *spelling* or
*the judgement looks wrong to me*. Then count the reasons. The largest group decides what milestone 2 should fix.
Running `python -m aislerank failures` again overwrites the file.

## 📦 Part 3: sort by hand

I open `docs/index.html` and sort all ten searches **once**, before looking at `docs/game-data.js`, because the
answers are in there. The button at the end saves `my-hand-sort.json`. It belongs in the `docs` folder. Then
`python -m aislerank handsort` adds my row to the README. The first try counts, also when it is embarrassing.

## 🔨 Part 4: rebuild the core

For each part that Claude packed: read the tests, delete the function, write an own version, and run `pytest`.
Then add the date and a proof in `customs-declaration.toml` and run `python -m aislerank declare`. A date without a
proof is refused.

## 🗣️ Questions I should be able to answer

- Why does random order already reach about 0.57?
- Why split by query and not by row?
- What does it mean when the interval includes zero?
- What does the inverted index store, and what does a lookup cost?
- Why does a language model struggle with "without"?
