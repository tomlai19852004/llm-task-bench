"""Task definitions. All checks are automatic. No model judges another model."""
from tasks.agent import (
    AGENT,
    chk_cal,
    chk_docs,
    chk_fx,
    chk_orders,
    chk_stock,
)
from tasks.coding import CODING
from tasks.helpers import check_reasoning, extract_code, final_answer, fn, run_tests
from tasks.reasoning import REASONING

ALL = CODING + AGENT + REASONING

__all__ = [
    "ALL",
    "CODING",
    "AGENT",
    "REASONING",
    "extract_code",
    "final_answer",
    "run_tests",
    "check_reasoning",
    "fn",
    "chk_orders",
    "chk_fx",
    "chk_cal",
    "chk_docs",
    "chk_stock",
]
