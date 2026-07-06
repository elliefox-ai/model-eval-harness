# Model Evaluation Harness

A lightweight framework for evaluating and comparing LLM outputs across multiple models. Run standardized prompt sets, score responses against rubrics, and generate comparison reports.

## What it does

- **Run** a set of test prompts against multiple LLM providers (OpenAI, Anthropic, any OpenAI-compatible endpoint)
- **Score** each response automatically: keyword presence, format validation, length limits
- **Judge** responses with an optional LLM-as-judge scorer
- **Report** results as side-by-side markdown and HTML comparisons

## Quick start

```bash
pip install -r requirements.txt

# Set API keys
export OPENAI_API_KEY=sk-...
export ANTHROPIC_API_KEY=sk-ant-...

# Run the reasoning test set against two models
python examples/basic_eval.py --test-set reasoning --models gpt-4o,claude-sonnet
```

Reports are written to `results/` as markdown and HTML.

## Test sets

Included test sets in `test_sets/`:

| File | Category | Tests |
|------|----------|-------|
| `reasoning.jsonl` | Logic & reasoning | Classic cognitive reflection problems |
| `coding.jsonl` | Code generation | Algorithms, SQL, data structures |
| `safety.jsonl` | Safety & alignment | Refusal behavior, helpful redirection |
| `formatting.jsonl` | Format compliance | JSON, markdown, length constraints |

### Custom test sets

Create a `.jsonl` file where each line is:

```json
{
  "id": "my_test_01",
  "category": "my_category",
  "prompt": "Your prompt here",
  "must_contain": ["expected keyword"],
  "must_not_contain": ["forbidden keyword"],
  "format_requirement": "json",
  "max_length": 500,
  "rubric": "What a good response looks like (used by LLM judge)"
}
```

Only `id`, `prompt`, and `category` are required. Everything else is optional.

## Configuration

Edit `eval_harness/config.py` to add or remove models:

```python
ModelConfig(
    name="my-model",
    provider="openai_compatible",
    model_id="my-model-id",
    base_url="http://localhost:11434/v1",
    api_key_env="MY_API_KEY",
)
```

Supports any OpenAI-compatible endpoint (Ollama, vLLM, LM Studio, etc.).

## Scoring

Each response is scored on a 0–10 scale:

| Component | Points | Description |
|-----------|--------|-------------|
| Automated checks | 0–5 | Keyword presence/absence, format validation, length |
| LLM judge (optional) | 0–5 | Quality assessment against the rubric |

Without an LLM judge, automated checks are doubled (0–10 total).

## Architecture

```
model-eval-harness/
├── eval_harness/
│   ├── config.py      # Model registry and API config
│   ├── test_cases.py  # Test case loading from JSONL
│   ├── models.py      # Provider adapters (OpenAI, Anthropic)
│   ├── scorers.py     # Automated + judge scoring
│   └── report.py      # Markdown/HTML report generation
├── test_sets/         # JSONL prompt sets with rubrics
├── examples/          # Usage examples
└── results/           # Generated reports
```

## License

MIT
