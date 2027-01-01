# 🎯 How the project fits the job

The target is **Software Dev Engineer (ML), L4, Berlin, Job ID 10619009** at Amazon. This page compares the job ad with
what is really in this repository. Gaps are shown as gaps.

This is an independent learning project with public data. It is not connected to Amazon.

**Status:** ✅ in the repository · 🟡 partly there · 🔜 planned · ⬜ not planned here

## What the job asks for

Every row names a file or an issue, so it can be checked:

<table>
<tr><th width="190" align="left">Job requirement</th><th width="180" align="left">Part of the project</th><th width="200" align="left">Evidence</th><th width="80" align="left">Status</th><th width="190" align="left">What is missing</th></tr>
<tr><td>Data structures and algorithms</td><td>Inverted index, BM25, sorting</td><td><a href="../src/aislerank/keyword.py">keyword.py</a>, <a href="../tests/test_keyword.py">its tests</a></td><td>✅</td><td>Rubaiya's own version</td></tr>
<tr><td>Python and software engineering</td><td>Small modules, tests, reviews by pull request</td><td><a href="../src/aislerank">src</a>, <a href="../tests">tests</a>, <a href="../.github/workflows/ci.yml">CI</a></td><td>✅</td><td>Rubaiya's own version of the core parts</td></tr>
<tr><td>Data processing and feature engineering</td><td>Fetching, checking and splitting the data</td><td><a href="../src/aislerank/data.py">data.py</a>, <a href="../src/aislerank/download.py">download.py</a></td><td>✅</td><td>More product fields, such as the description</td></tr>
<tr><td>ML evaluation frameworks</td><td>NDCG, MRR, paired intervals, groups of difficult searches</td><td><a href="../src/aislerank/metrics.py">metrics.py</a>, <a href="../reports/validation.json">report</a></td><td>✅</td><td>The final test</td></tr>
<tr><td>Statistics, A/B testing</td><td>Paired bootstrap interval</td><td><a href="../tests/test_metrics.py">test_metrics.py</a></td><td>🟡</td><td>An offline comparison is not an A/B test with customers</td></tr>
<tr><td>NLP</td><td>Embeddings from MiniLM</td><td><a href="../src/aislerank/meaning.py">meaning.py</a></td><td>✅</td><td>Reading product attributes from text</td></tr>
<tr><td>Developing ML models, PyTorch</td><td>Fine-tuning MiniLM in PyTorch, with a proven gain</td><td><a href="../src/aislerank/training.py">training.py</a>, <a href="../reports/training.json">training report</a></td><td>✅</td><td>Rubaiya's own version of the training loop</td></tr>
<tr><td>Combining methods (hybrid ranking)</td><td>Reciprocal rank fusion, proven better than both single methods without training</td><td><a href="../src/aislerank/fusion.py">fusion.py</a>, <a href="../reports/validation.json">report</a></td><td>✅</td><td>Rubaiya's own version</td></tr>
<tr><td>Inference and product integration</td><td>Search page and API</td><td><a href="../src/aislerank/web.py">web.py</a>, <a href="../Dockerfile">Dockerfile</a></td><td>✅</td><td>A public address on the internet</td></tr>
<tr><td>Latency and resource use</td><td>Load test with 1, 4 and 16 shoppers, a compressed model</td><td><a href="../reports/load-test.json">load test</a>, <a href="../reports/compressed.json">compressed model</a></td><td>🟡</td><td>Memory use, a second computer for the shoppers</td></tr>
<tr><td>ML deployment, MLOps</td><td>Repeatable measurement on GitHub, a release check, going back</td><td><a href="../src/aislerank/release.py">release.py</a>, <a href="../.github/workflows/repeat-the-shift.yml">workflow</a></td><td>🟡</td><td>A real deployment with real traffic</td></tr>
<tr><td>Experiment tracking</td><td>Saved reports and a log of confirmed settings</td><td><a href="../reports">reports</a></td><td>🟡</td><td>A history of experiments</td></tr>
<tr><td>Monitoring</td><td>None</td><td>None</td><td>⬜</td><td>Counting errors and slow answers of the API</td></tr>
<tr><td>Cloud and distributed systems</td><td>None</td><td>None</td><td>⬜</td><td>The data fits on one computer</td></tr>
<tr><td>Tools and platforms for ML</td><td>An MCP server and an agent that looks for better settings</td><td><a href="../src/aislerank/mcp_server.py">mcp_server.py</a>, <a href="agent.md">agent page</a></td><td>✅</td><td>A run with a larger model</td></tr>
<tr><td>Explaining technical ideas</td><td>README, glossary, three-level explanations</td><td><a href="glossary.md">glossary</a>, <a href="explained-three-ways.md">explanations</a></td><td>✅</td><td>Rubaiya explaining it live</td></tr>
</table>

## The gaps, and a plan that one graduate can do

The order matters. Each step gives the next one something to work with:

<table>
<tr><th width="60" align="left">Step</th><th width="260" align="left">Gap</th><th width="260" align="left">First small version</th><th width="260" align="left">Done when</th></tr>
<tr><td>1</td><td>Hybrid ranking</td><td>Done by Claude: <code>fuse_rankings()</code> with five tests</td><td>Rubaiya has written an own version from memory</td></tr>
<tr><td>2</td><td>Supervised training</td><td>Done by Claude: MiniLM learned from 12,000 searches</td><td>Rubaiya has written an own training loop</td></tr>
<tr><td>3</td><td>Experiment tracking</td><td>Save the settings and the result of every run</td><td>An old result can be repeated from its record</td></tr>
<tr><td>4</td><td>Inference API</td><td>One search address and one health address</td><td>A stranger can start it with one command</td></tr>
<tr><td>5</td><td>Performance and resource use</td><td>Load test, memory, a compressed model</td><td>Speed and lost quality are in one table</td></tr>
<tr><td>6</td><td>Deployment</td><td>A Docker image and a release check</td><td>A worse model is refused</td></tr>
<tr><td>7</td><td>Monitoring</td><td>Count searches, errors and slow answers</td><td>A broken model is noticed in a rehearsal</td></tr>
</table>

---

[⬅️ Back to the README](../README.md) · [Interview preparation](interview-preparation.md) ·
[Learning guide](learning-guide.md)
