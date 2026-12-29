# 🤖 The agent and the MCP server

What both parts do, how to start them, and what really came out.

## In simple words

Imagine a radio with eight dials. You want the clearest sound. You could turn the dials yourself, or ask a helper.

- **The radio** is keyword search. The dials are its settings.
- **The helper** is the agent: a language model that may use tools, look at the result, and decide what to do next.
- **The toolbox** is the MCP server. It says exactly what the helper may touch, and what not.

## The five tools

Any assistant that speaks MCP can use them:

<table>
<tr><th width="240" align="left">Tool</th><th width="400" align="left">What it does</th><th width="200" align="left">The rule</th></tr>
<tr><td><code>search_products</code></td><td>Finds products by keywords</td><td>At most 20 results</td></tr>
<tr><td><code>read_shift_report</code></td><td>Gives the measured results</td><td>Reading only</td></tr>
<tr><td><code>look_at_failures</code></td><td>Shows searches with a bad order</td><td>Practice searches only</td></tr>
<tr><td><code>try_recipe</code></td><td>Measures new settings</td><td>Practice searches only</td></tr>
<tr><td><code>confirm_recipe</code></td><td>Measures one recipe on the validation searches</td><td>Once per start, written into <a href="../reports/confirmations.jsonl">a log</a></td></tr>
</table>

There is no tool for the locked test searches, and none that changes the search.

## The eight dials

Together, one position of all dials is called a *recipe*:

<table>
<tr><th width="240" align="left">Dial</th><th width="600" align="left">Meaning</th></tr>
<tr><td><code>k1</code></td><td>How quickly repeating a word stops helping</td></tr>
<tr><td><code>b</code></td><td>How much long titles are punished</td></tr>
<tr><td><code>same_word_forms</code></td><td>"Shoe" and "shoes" count as the same word</td></tr>
<tr><td><code>ignore_small_words</code></td><td>Do not listen to "for", "with" and "the"</td></tr>
<tr><td><code>word_pairs</code></td><td>Bonus for two words side by side, as in the search</td></tr>
<tr><td><code>coverage</code></td><td>Bonus for having many of the search words</td></tr>
<tr><td><code>numbers</code></td><td>Bonus for equal sizes and model numbers</td></tr>
<tr><td><code>unwanted</code></td><td>Minus points for "sugar" in "without sugar"</td></tr>
</table>

## Start the agent

**With a model on your own computer.** Install [Ollama](https://ollama.com/), then:

```bash
pip install -e ".[agent]"
ollama pull qwen3:4b-instruct
python -m aislerank.agent
```

It needs about 15 minutes on 4 processor cores. Start Ollama with `OLLAMA_CONTEXT_LENGTH=16384`. Otherwise, the model may
forget the beginning of its work.

**With a larger model from Hugging Face.** Create a [token](https://huggingface.co/settings/tokens) that may call Inference
Providers. Put it into the environment variable `HF_TOKEN`, and never into a file of this project. Then:

```bash
python -m aislerank.agent --huggingface MODEL_NAME
```

⚠️ **Not tried yet:** `ollama pull` and the Hugging Face way. The recorded run used the same local model, but its file came
from Docker Hub.

## Connect your own assistant

The settings for [Claude Code](../.mcp.json) and [VS Code](../.vscode/mcp.json) are included. Start the assistant in this
folder with the virtual environment active, and ask for example:

> "Look at the failures of the keyword search. Which dial could help, and why? Try it."

The server was tested with a small MCP program. Claude Code and VS Code themselves have not been tested yet.

## What came out

The table is in the [README](../README.md#-an-ai-agent-that-tries-to-improve-the-search), and the full diary of the agent is in
[reports/agent](../reports/agent).

- ✅ **The better settings are real.** They were confirmed on 1,000 searches that the agent never saw.
- 🎲 **The agent lost against random settings,** in all 20 rounds with the same number of tries.
- 🔎 **A likely reason:** it turned one dial at a time, and most of the dials it picked did not help. Random settings turn
  several dials at once.
- ✏️ **The instructions changed once.** In a first test, the agent repeated similar recipes. Then "one dial at a time" was
  added. The recorded run is the only complete run with the final instructions.
- 🤏 **It was a small model.** A larger one may do better. That is an open question and not an excuse.

---

[⬅️ Back to the README](../README.md) · [Glossary](glossary.md) · [Architecture](architecture.md)
