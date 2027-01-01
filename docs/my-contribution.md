# ✋ My contribution

These are the parts that only I, Rubaiya, can do. I first wanted to write the combination of two rankings myself. On
29 December 2026, I decided to learn from finished code first, so Claude wrote it on 1 January 2027. A part gets a date only
after I have done it, together with a proof.

The order below goes from easy to difficult:

<table>
<tr><th width="280" align="left">Task</th><th width="360" align="left">Where</th><th width="200" align="left">Status</th></tr>
<tr><td><a href="#-task-1-sort-by-hand">1. Sort by hand</a></td><td><a href="index.html">docs/index.html</a></td><td>open</td></tr>
<tr><td><a href="#-task-2-read-the-mistakes">2. Read the mistakes</a></td><td><a href="../reports/failures.csv">reports/failures.csv</a></td><td>open</td></tr>
<tr><td><a href="#-task-3-explain-how-two-rankings-are-combined">3. Explain how two rankings are combined</a></td><td><a href="../src/aislerank/fusion.py">src/aislerank/fusion.py</a></td><td>open</td></tr>
<tr><td><a href="#-task-4-rebuild-the-core">4. Rebuild the core</a></td><td><a href="../customs-declaration.toml">customs-declaration.toml</a></td><td>0 of 7</td></tr>
<tr><td><a href="#-task-5-my-prediction-and-the-final-test">5. Predict, then open the final test</a></td><td><a href="my-prediction.md">my-prediction.md</a></td><td>open</td></tr>
<tr><td><a href="#-task-6-one-decision">6. One decision</a></td><td>this page</td><td>open</td></tr>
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

## 🤝 Task 3: explain how two rankings are combined

`fuse_rankings(rankings)` in [fusion.py](../src/aislerank/fusion.py) gets several lists of product IDs, best first, and returns
one list. I am done when I can answer these questions without looking:

- Why can I not simply add the points of both methods?
- How much more does place 1 count than place 2, and place 50 than place 51?
- What happens to a product that is in only one of the lists?
- Two products end up equal. Why is the result still always the same?
- How long does it take for `n` products in `m` lists?

Then I do [session 11](learning-guide.md#session-11-two-lists-become-one) of the learning guide: delete the inside, and write
it again.

## 🔨 Task 4: rebuild the core

For each part that Claude wrote: read the tests, delete the function, write an own version, and run `pytest`. Then add the
date and a proof in `customs-declaration.toml` and run `python -m aislerank declare`. A date without a proof is refused.

## 🔮 Task 5: my prediction and the final test

I fill in [my prediction](my-prediction.md) and save it with a commit. Only then, the program lets me open the final test:

```bash
python -m aislerank data         # builds data/test.parquet, needs 1.2 GB once
python -m aislerank.final_test   # runs exactly once
```

GitHub shows the time of both commits. So everybody can see that the prediction came first.

## ⚖️ Task 6: one decision

Which method should the shop use? Claude prepared the numbers, and I decide:

<table>
<tr><th width="280" align="left">Method</th><th width="140" align="left">NDCG@10</th><th width="420" align="left">Think about</th></tr>
<tr><td>Keyword search</td><td>0.705</td><td>No model, almost no cost, easy to explain</td></tr>
<tr><td>Keyword and ready-made model</td><td>0.722</td><td>No training, but two methods have to run</td></tr>
<tr><td>Trained model</td><td>0.734</td><td>In use today. Somebody has to train it again when the shop changes</td></tr>
<tr><td>Keyword and trained model</td><td>0.736</td><td>The best average, but the extra gain can be luck</td></tr>
</table>

- **My choice:** open
- **My reason:** open
- **Date:** open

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
