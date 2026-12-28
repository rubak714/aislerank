# ✋ My contribution

Four parts of this project are reserved for me, Rubaiya. Claude prepared the places and wrote no solution. A part gets a
date only after I have done it, together with a proof.

The order below goes from easy to difficult:

<table>
<tr><th width="280" align="left">Task</th><th width="360" align="left">Where</th><th width="200" align="left">Status</th></tr>
<tr><td><a href="#-task-1-sort-by-hand">1. Sort by hand</a></td><td><a href="index.html">docs/index.html</a></td><td>open</td></tr>
<tr><td><a href="#-task-2-read-the-mistakes">2. Read the mistakes</a></td><td><a href="../reports/failures.csv">reports/failures.csv</a></td><td>open</td></tr>
<tr><td><a href="#-task-3-combine-two-rankings">3. Combine two rankings</a></td><td><a href="../src/aislerank/fusion.py">src/aislerank/fusion.py</a></td><td>open</td></tr>
<tr><td><a href="#-task-4-rebuild-the-core">4. Rebuild the core</a></td><td><a href="../customs-declaration.toml">customs-declaration.toml</a></td><td>0 of 7</td></tr>
</table>

## 📦 Task 1: sort by hand

I open `docs/index.html` and sort all ten searches **once**. I do not look at `docs/game-data.js` before, because the answers
are in there. The button at the end saves `my-hand-sort.json`, and I put this file into the `docs` folder. Then this command
adds my row to the README:

```bash
python -m aislerank handsort
```

The first try counts, also when it is embarrassing.

## 🔍 Task 2: read the mistakes

`reports/failures.csv` has 30 searches in which the model put a wrong product in first place. For each one, I write a short
reason into the column `my_reason`. Examples: *wrong size*, *only the topic fits*, *spelling*, *the label looks wrong to me*.

Then I count the reasons. The largest group helps to decide what the next training should improve.

⚠️ Do not run `python -m aislerank failures` again. It writes a new file, and the notes would be gone.

## 🤝 Task 3: combine two rankings

`fuse_rankings(rankings)` gets several lists of product IDs, best first, and returns one list. Keyword search and semantic
search make different mistakes, so together they may beat both.

Questions to answer first, on paper:

- Their scores have different scales. What can I use instead of the scores?
- How much more should place 1 count than place 2, and place 50 than place 51?
- What happens to a product that is in only one of the lists?
- Two products end up equal. How do I make sure that the result is always the same?
- How long does it take for `n` products in `m` lists?

A name to look up *after* thinking about it: *reciprocal rank fusion*.

The steps:

1. Write at least two tests in `tests/test_my_core_logic.py`. Work out the expected order by hand.
2. Run `pytest` and see them fail.
3. Write the function until they pass.
4. Run `python -m aislerank evaluate`. The row "Both combined" fills itself in.

If the result is "not proven", that is a finding and stays in the table.

## 🔨 Task 4: rebuild the core

For each part that Claude wrote: read the tests, delete the function, write an own version, and run `pytest`. Then add the
date and a proof in `customs-declaration.toml` and run `python -m aislerank declare`. A date without a proof is refused.

## 🗣️ Questions I should be able to answer

- Why does random order already get about 0.57?
- Why are whole searches split, and not single rows?
- What does it mean when the interval includes zero?
- What is stored in the inverted index, and what does a lookup cost?
- Why is "without" hard for a language model, and also for keyword search?

More questions with sample answers: [interview preparation](interview-preparation.md). A path to get there, step by step:
[learning guide](learning-guide.md)

---

[⬅️ Back to the README](../README.md)
