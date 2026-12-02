# Kimi Dev Cookbook

**Production patterns for the Kimi API: privacy-first prompts, audited tool calls, validated JSON output, long-document Q&A. Tested against kimi-k3.**

[中文说明](README.zh-CN.md) · MIT licence · Python 3.10+ · offline unit tests

Teams that move a product onto Kimi hit the same questions: *Can personal data go to the model? How do we keep prices and limits deterministic? How do we prove what the model did?* Each recipe answers one of them in a short script you can copy into your own code. The examples use payments and health data because that is where these questions are hardest.

| # | Recipe | Kimi feature | Production pattern |
|---|---|---|---|
| 00 | [List models](examples/00_list_models.py) | `/v1/models` | Pin the exact model id you validated |
| 01 | [Quickstart](examples/01_quickstart.py) | OpenAI-compatible chat | Global vs China endpoint, keys outside code |
| 02 | [Redact → ask → restore](examples/02_redact_then_ask.py) | Chat | UK PII never leaves your machine (NHS no., NI no., IBAN, card, sort code, phone, postcode, email) |
| 03 | [Tool calling for payments](examples/03_tool_calling_payments.py) | `tools` / `tool_calls` | Rates and screening rules stay in your code; every tool call goes to an audit log |
| 04 | [Structured extraction](examples/04_structured_extraction.py) | JSON mode | Local schema validation + one self-correcting retry |
| 05 | [Long-document Q&A](examples/05_long_document_qa.py) | Long context | Whole policy in the prompt, paragraph citations on every claim, no vector DB |

## Quick start

```bash
git clone https://github.com/d5out/kimi-dev-cookbook
cd kimi-dev-cookbook
pip install -e .

cp .env.example .env          # add your key; .env is git-ignored
set -a; source .env; set +a

python examples/00_list_models.py
python examples/01_quickstart.py
```

Get a key at [platform.moonshot.ai](https://platform.moonshot.ai) (global) or platform.moonshot.cn (China). **Keys only work in their own region** — set `KIMI_REGION=china` for a .cn key. This is the most common "401 Invalid Authentication" cause.

## Three things worth knowing about Kimi

1. **It speaks the OpenAI API.** Point the official `openai` SDK at `https://api.moonshot.ai/v1` and existing code mostly just works — see [`client.py`](kimi_cookbook/client.py).
2. **Model ids change.** New Kimi versions ship often. Don't hard-code; run recipe 00, then pin `KIMI_MODEL` to the version you tested.
3. **Long context changes the architecture.** For a single policy, contract or rulebook, putting the whole document in the prompt (recipe 05) is simpler and easier to audit than a retrieval pipeline.

## Troubleshooting

All six recipes were run against `kimi-k3` on the global endpoint on 30 November 2026.

| Error or surprise | Cause | Fix |
|---|---|---|
| `401 Invalid Authentication` | The key belongs to the other region | Set `KIMI_REGION=china` for a .cn key, or use a key from platform.moonshot.ai |
| `400 invalid temperature: only 1 is allowed for this model` | `kimi-k3` is a reasoning model and only accepts its default temperature | Remove `temperature` from code ported from OpenAI. The recipes here leave it unset |
| Answers are slower and use more tokens than expected | Reasoning tokens count as output: in recipe 01, 860 of 1,053 output tokens were reasoning | Budget for them in cost and latency estimates; check `usage.completion_tokens_details.reasoning_tokens` |

## Design choices for production

- **The model decides, your code computes.** In recipe 03, Kimi chooses which tool to call and explains the result, but FX rates, fee maths and screening thresholds are plain Python functions you can test and show an auditor.
- **Minimise before you send.** Recipe 02 swaps identifiers for placeholders like `[NHS_NUMBER_1]`, using checksums (NHS mod-11, IBAN mod-97, Luhn) to avoid false positives. Names and free-text addresses need a named-entity model on top — this is a teaching example, not a certified DLP tool.
- **Trust, then verify.** JSON mode guarantees valid JSON, not correct JSON. Recipe 04 validates locally and feeds the errors back once.
- **Log everything.** `run_tool_loop(..., audit_log=[])` records each tool name, arguments and result.

## Tests

```bash
python -m unittest discover -s tests -t . -v
```

The tests use a fake client, so they run offline with no key — the same pattern you can use to test your own Kimi integrations in CI.

## Disclaimer

Sample rates, thresholds, the high-risk country list and the clinic policy are **fictional demo data**, not legal or compliance advice.

## Contributing

Issues and PRs welcome — especially recipes for EU markets and other languages.
