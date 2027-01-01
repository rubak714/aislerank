# 🧩 Architecture and data flow

This page shows how the parts work together, what each file does, and why it is built this way.

## The whole way of the data

Read it from the top. Grey and dashed means: not built yet.

```mermaid
flowchart TD
    A[(Amazon ESCI files<br/>public, 1.2 GB)] -->|"download.py<br/>checks every file"| B[data.py<br/>picks and splits the searches]
    B --> T[(train<br/>12,000 searches)]
    B --> V[(validation<br/>1,000 searches)]
    B --> X[("test, locked<br/>2,000 searches")]
    V --> R[random order]
    V --> K[keyword.py<br/>BM25]
    V --> M[meaning.py<br/>MiniLM]
    K & M & O --> F[fusion.py<br/>combines two lists]
    R & K & M & O --> E[metrics.py<br/>NDCG, MRR, interval]
    F --> E
    E --> J[(reports/validation.json)]
    J --> P[README tables and picture]
    T --> L[training.py<br/>PyTorch]
    L --> N[(models/trained<br/>23 MB)]
    N --> O[meaning.py<br/>trained model]
    V --> O
    E --> G[release.py<br/>three rules]
    X -.-> Z[final_test.py<br/>built, still locked]
    classDef done fill:#DBEAFE,stroke:#1D4ED8,color:#172554
    classDef data fill:#FBF6EC,stroke:#A67C45,color:#3F2E16
    classDef open fill:#F3F4F6,stroke:#6B7280,color:#374151,stroke-dasharray:5 5
    class B,R,K,M,L,O,E,P,G,F done
    class A,T,V,J,N data
    class Z,X open
```

## What happens in one search

1. The query is "sunglasses without nose pads". People already judged about 20 products for it.
2. **Keyword search** looks up each word in its index and adds the points.
3. **Semantic search** turns the query into 384 numbers and compares them with the numbers of each product.
4. Each method sorts the same products. Neither one sees the labels.
5. Only now, the labels are used to score each order.

## What happens on the search page

1. The server starts, reads all products once, and saves their vectors in a file.
2. A shopper types a search. An empty search or a very long one is refused before any method runs.
3. Every method scores all 19,500 products, and only the best few are picked out. The rest is never sorted.
4. The page shows product texts as plain text only. So a text can never become a part of the page and do harm.

This is **finding** and not only sorting: here, a method has to pick from all products. The scores in the README are only
about sorting, because most of these products were never judged for a typed search.

## What each file does

Every file has one job, so it can be read and tested alone:

<table>
<tr><th width="200" align="left">File</th><th width="340" align="left">Job</th><th width="300" align="left">Gets → gives</th></tr>
<tr><td><a href="../src/aislerank/download.py">download.py</a></td><td>Fetches public files and refuses changed ones</td><td>a name → a checked file</td></tr>
<tr><td><a href="../src/aislerank/data.py">data.py</a></td><td>Chooses searches and splits them</td><td>Amazon's files → four tables</td></tr>
<tr><td><a href="../src/aislerank/keyword.py">keyword.py</a></td><td>Keyword search with BM25</td><td>query and product IDs → scores</td></tr>
<tr><td><a href="../src/aislerank/meaning.py">meaning.py</a></td><td>Semantic search with MiniLM</td><td>query and product IDs → scores</td></tr>
<tr><td><a href="../src/aislerank/fusion.py">fusion.py</a></td><td>Combines two rankings by their places</td><td>several rankings → one ranking</td></tr>
<tr><td><a href="../src/aislerank/metrics.py">metrics.py</a></td><td>Scores one ranking, compares two methods</td><td>labels in order → a number</td></tr>
<tr><td><a href="../src/aislerank/training.py">training.py</a></td><td>Teaches the model with judged searches</td><td>training searches → a better model</td></tr>
<tr><td><a href="../src/aislerank/evaluate.py">evaluate.py</a></td><td>Runs the experiment and writes the report</td><td>judged pairs → report and tables</td></tr>
<tr><td><a href="../src/aislerank/release.py">release.py</a></td><td>Decides if a new method may replace the old one</td><td>scores and speed → yes or no</td></tr>
<tr><td><a href="../src/aislerank/final_test.py">final_test.py</a></td><td>Runs the last measurement, once</td><td>locked searches → the final report</td></tr>
<tr><td><a href="../src/aislerank/web.py">web.py</a></td><td>Search page, API and health check</td><td>a search → the best products</td></tr>
<tr><td><a href="../src/aislerank/load_test.py">load_test.py</a></td><td>Many shoppers at the same time</td><td>400 searches → waiting times</td></tr>
<tr><td><a href="../src/aislerank/workbench.py">workbench.py</a></td><td>Tries other settings of keyword search</td><td>settings → gain and interval</td></tr>
<tr><td><a href="../src/aislerank/mcp_server.py">mcp_server.py</a></td><td>Offers tools to AI assistants, with fixed rules</td><td>a tool call → a result</td></tr>
<tr><td><a href="../src/aislerank/agent.py">agent.py</a></td><td>Lets a language model look for better settings</td><td>the tools → a report</td></tr>
<tr><td><a href="../src/aislerank/scoreboard.py">scoreboard.py</a></td><td>Draws the results</td><td>report → SVG picture</td></tr>
<tr><td><a href="../src/aislerank/shelf.py">shelf.py</a></td><td>Draws two example searches</td><td>labels in order → SVG picture</td></tr>
<tr><td><a href="../src/aislerank/handsort.py">handsort.py</a></td><td>Prepares the game and scores a saved game</td><td>ten searches → game data</td></tr>
<tr><td><a href="../src/aislerank/declaration.py">declaration.py</a></td><td>Checks the contribution record</td><td>a TOML file → README table</td></tr>
<tr><td><a href="../src/aislerank/__main__.py">__main__.py</a></td><td>Connects a command with a function</td><td>a command → the right program</td></tr>
</table>

## Decisions, and what they cost

Each choice has a price. These are the important ones:

<table>
<tr><th width="240" align="left">Decision</th><th width="300" align="left">Why</th><th width="300" align="left">The price</th></tr>
<tr><td>Keyword index written by hand</td><td>It is the core data structure and worth understanding. A test compares it with a library.</td><td>Fewer features than a real search engine</td></tr>
<tr><td>Both methods have the same <code>score()</code></td><td>The experiment does not need to know which method it is testing.</td><td>Only two inputs: query and product IDs</td></tr>
<tr><td>A small ready-made model</td><td>It runs on a normal laptop without a graphics card.</td><td>It had to be trained to know what a good shop result is</td></tr>
<tr><td>PyTorch only for training</td><td>Using the model needs only the small ONNX Runtime.</td><td>The trained model has to be converted</td></tr>
<tr><td>Numbers with 1 byte instead of 4</td><td>The model fits into the repository: 23 MB instead of 90 MB.</td><td>A small, proven loss: 0.741 becomes 0.734</td></tr>
<tr><td>A bi-encoder and no cross-encoder</td><td>Product vectors can be prepared before the search.</td><td>Reading both texts together would often be more exact</td></tr>
<tr><td>Validation data inside the repository</td><td>Anybody can repeat the result without a 1.2 GB download.</td><td>2 MB of data in Git</td></tr>
<tr><td>Sorting judged products only</td><td>Every product has a label, so the score is fair.</td><td>It does not measure finding products in a full shop</td></tr>
<tr><td>Results written by the program</td><td>Nobody can type a wrong number into the README.</td><td>Special markers in the README have to stay</td></tr>
</table>

## How it could grow

This is a plan, not a feature. The [roadmap](../README.md#-development-roadmap) has the order.

- **Millions of products** would need an approximate vector index, because comparing with every product gets slow.
- **New products** would need an index that can be updated. Today it is built from zero.

---

[⬅️ Back to the README](../README.md) · [Glossary](glossary.md) · [Ideas explained three ways](explained-three-ways.md)
