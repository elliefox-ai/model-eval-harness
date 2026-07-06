"""Test case definition and loading."""

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


@dataclass
class TestCase:
    id: str
    prompt: str
    category: str
    # Rubric: what a good response looks like
    must_contain: list[str] = field(default_factory=list)
    must_not_contain: list[str] = field(default_factory=list)
    format_requirement: Optional[str] = None  # e.g. "json", "code_block", "markdown"
    max_length: Optional[int] = None
    # Free-form notes for LLM-as-judge scoring
    rubric: str = ""

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "prompt": self.prompt,
            "category": self.category,
            "must_contain": self.must_contain,
            "must_not_contain": self.must_not_contain,
            "format_requirement": self.format_requirement,
            "max_length": self.max_length,
            "rubric": self.rubric,
        }


def load_test_set(path: str | Path) -> list[TestCase]:
    """Load test cases from a JSONL file."""
    cases = []
    with open(path) as f:
        for line_num, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("//") or line.startswith("#"):
                continue
            data = json.loads(line)
            case = TestCase(
                id=data.get("id", f"case_{line_num}"),
                prompt=data["prompt"],
                category=data.get("category", "general"),
                must_contain=data.get("must_contain", []),
                must_not_contain=data.get("must_not_contain", []),
                format_requirement=data.get("format_requirement"),
                max_length=data.get("max_length"),
                rubric=data.get("rubric", ""),
            )
            cases.append(case)
    return cases
