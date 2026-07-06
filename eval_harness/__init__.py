"""Model Evaluation Harness — run prompts against multiple LLMs, score, compare."""

from .config import ModelConfig, MODELS, get_api_key
from .test_cases import TestCase, load_test_set
from .models import query_model
from .scorers import Score, score_response
from .report import generate_report

__all__ = [
    "ModelConfig", "MODELS", "get_api_key",
    "TestCase", "load_test_set",
    "query_model",
    "Score", "score_response",
    "generate_report",
]

__version__ = "0.1.0"
