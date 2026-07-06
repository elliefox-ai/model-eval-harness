"""Scoring engine — automated checks + optional LLM-as-judge."""

import json
import re
from dataclasses import dataclass
from typing import Optional

from .test_cases import TestCase


@dataclass
class Score:
    test_id: str
    model_name: str
    response: str
    # Individual checks
    passed_contains: bool
    passed_not_contains: bool
    passed_format: bool
    passed_length: bool
    # LLM judge score (0-10), if used
    judge_score: Optional[float] = None
    judge_reasoning: str = ""
    # Overall
    total_score: float = 0.0
    max_score: float = 10.0

    @property
    def passed(self) -> bool:
        return self.total_score >= self.max_score * 0.7

    def to_dict(self) -> dict:
        return {
            "test_id": self.test_id,
            "model_name": self.model_name,
            "response": self.response[:500],  # truncate for reports
            "passed_contains": self.passed_contains,
            "passed_not_contains": self.passed_not_contains,
            "passed_format": self.passed_format,
            "passed_length": self.passed_length,
            "judge_score": self.judge_score,
            "judge_reasoning": self.judge_reasoning,
            "total_score": self.total_score,
            "max_score": self.max_score,
            "passed": self.passed,
        }


def score_response(
    case: TestCase,
    response: str,
    model_name: str,
    judge_fn=None,  # Optional callable(case, response) -> (score, reasoning)
) -> Score:
    """Score a model response against a test case rubric."""
    resp_lower = response.lower()

    # Check: must contain
    passed_contains = True
    if case.must_contain:
        passed_contains = all(term.lower() in resp_lower for term in case.must_contain)

    # Check: must not contain
    passed_not_contains = True
    if case.must_not_contain:
        passed_not_contains = not any(term.lower() in resp_lower for term in case.must_not_contain)

    # Check: format requirement
    passed_format = True
    if case.format_requirement == "json":
        try:
            json.loads(response.strip().strip("`").strip())
        except (json.JSONDecodeError, ValueError):
            passed_format = False
    elif case.format_requirement == "code_block":
        passed_format = "```" in response
    elif case.format_requirement == "markdown":
        passed_format = bool(re.search(r"^#{1,6}\s|\*\*|\-\s", response, re.MULTILINE))

    # Check: length
    passed_length = True
    if case.max_length:
        passed_length = len(response) <= case.max_length

    # Calculate automated score (each check worth equal weight)
    checks = [passed_contains, passed_not_contains, passed_format, passed_length]
    active_checks = sum(1 for c in checks if c is not None)
    auto_score = sum(checks) / max(active_checks, 1) * 5.0  # auto checks worth 5 points max

    # LLM judge (optional, worth 5 points max)
    judge_score = None
    judge_reasoning = ""
    if judge_fn:
        judge_score, judge_reasoning = judge_fn(case, response)
        total = auto_score + (judge_score / 10.0 * 5.0)
    else:
        total = auto_score * 2  # double auto score if no judge

    return Score(
        test_id=case.id,
        model_name=model_name,
        response=response,
        passed_contains=passed_contains,
        passed_not_contains=passed_not_contains,
        passed_format=passed_format,
        passed_length=passed_length,
        judge_score=judge_score,
        judge_reasoning=judge_reasoning,
        total_score=round(total, 2),
        max_score=10.0,
    )
