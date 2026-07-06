"""Report generation — markdown and HTML comparison reports."""

from pathlib import Path
from typing import Optional

from jinja2 import Template

from .scorers import Score

MD_TEMPLATE = """# Evaluation Report

**Test set:** {{ test_set }}
**Models:** {{ model_names }}
**Date:** {{ timestamp }}

## Summary

| Model | Avg Score | Pass Rate | Total Tests |
|-------|-----------|-----------|-------------|
{% for row in summary -%}
| {{ row.name }} | {{ row.avg_score }}/{{ row.max_score }} | {{ row.pass_rate }}% | {{ row.total }} |
{% endfor %}

## Detailed Results

{% for score in scores %}
### {{ score.test_id }} — {{ score.model_name }}
- **Score:** {{ score.total_score }}/{{ score.max_score }} {{ "✅" if score.passed else "❌" }}
- **Checks:** contains={{ "✓" if score.passed_contains else "✗" }} · not_contains={{ "✓" if score.passed_not_contains else "✗" }} · format={{ "✓" if score.passed_format else "✗" }} · length={{ "✓" if score.passed_length else "✗" }}
{% if score.judge_score is not none -%}
- **Judge:** {{ score.judge_score }}/10 — {{ score.judge_reasoning }}
{% endif -%}
- **Response (truncated):**
  > {{ score.response[:300] }}{{ "..." if score.response|length > 300 }}

{% endfor %}
"""

HTML_TEMPLATE = """<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>Eval Report — {{ test_set }}</title>
<style>
body { font-family: -apple-system, sans-serif; max-width: 900px; margin: 2em auto; padding: 0 1em; color: #1a1a1a; }
h1 { border-bottom: 2px solid #ddd; padding-bottom: .3em; }
table { border-collapse: collapse; width: 100%; margin: 1em 0; }
th, td { border: 1px solid #ddd; padding: 8px 12px; text-align: left; }
th { background: #f5f5f5; }
.pass { color: #2a7a2a; }
.fail { color: #c43636; }
.score { margin: 1.5em 0; padding: 1em; border-left: 3px solid {{ "'''#2a7a2a'''" if score.passed else "'''#c43636'''" }}; background: #fafafa; }
.score pre { white-space: pre-wrap; font-size: 0.85em; color: #555; }
</style>
</head>
<body>
<h1>Evaluation Report</h1>
<p><strong>Test set:</strong> {{ test_set }}<br>
<strong>Models:</strong> {{ model_names }}<br>
<strong>Date:</strong> {{ timestamp }}</p>

<h2>Summary</h2>
<table>
<tr><th>Model</th><th>Avg Score</th><th>Pass Rate</th><th>Total</th></tr>
{% for row in summary %}
<tr>
  <td>{{ row.name }}</td>
  <td>{{ row.avg_score }}/{{ row.max_score }}</td>
  <td>{{ row.pass_rate }}%</td>
  <td>{{ row.total }}</td>
</tr>
{% endfor %}
</table>

<h2>Detailed Results</h2>
{% for score in scores %}
<div class="score">
<h3>{{ score.test_id }} — {{ score.model_name }} {{ "✅" if score.passed else "❌" }}</h3>
<p>Score: {{ score.total_score }}/{{ score.max_score }} ·
Contains: {{ "✓" if score.passed_contains else "✗" }} ·
Format: {{ "✓" if score.passed_format else "✗" }} ·
Length: {{ "✓" if score.passed_length else "✗" }}
{% if score.judge_score is not none %}· Judge: {{ score.judge_score }}/10{% endif %}</p>
<pre>{{ score.response[:500] }}{{ "..." if score.response|length > 500 }}</pre>
</div>
{% endfor %}
</body>
</html>
"""


def generate_report(
    scores: list[Score],
    test_set_name: str,
    output_dir: str | Path = "results",
    timestamp: str = "",
) -> dict[str, str]:
    """Generate markdown and HTML reports. Returns file paths."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # Build summary
    model_names = sorted(set(s.model_name for s in scores))
    summary = []
    for name in model_names:
        model_scores = [s for s in scores if s.model_name == name]
        avg = sum(s.total_score for s in model_scores) / len(model_scores)
        passed = sum(1 for s in model_scores if s.passed)
        summary.append({
            "name": name,
            "avg_score": round(avg, 2),
            "max_score": 10.0,
            "pass_rate": round(passed / len(model_scores) * 100, 1),
            "total": len(model_scores),
        })

    context = {
        "test_set": test_set_name,
        "model_names": ", ".join(model_names),
        "timestamp": timestamp,
        "summary": summary,
        "scores": [s.to_dict() for s in scores],
    }

    # Markdown
    md_path = output_dir / f"{test_set_name}_report.md"
    md_path.write_text(Template(MD_TEMPLATE).render(**context))

    # HTML
    html_path = output_dir / f"{test_set_name}_report.html"
    html_path.write_text(Template(HTML_TEMPLATE).render(**context))

    return {"markdown": str(md_path), "html": str(html_path)}
