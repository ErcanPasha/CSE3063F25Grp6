# src/rag/tests/test_heuristic_query_writer.py

import pytest
from typing import Set, Dict, List

from com.marmara.rag.pipeline.impl import HeuristicQueryWriter
from com.marmara.rag.model.intent import Intent


class MockContext:
    def __init__(self, question: str, intent: Intent) -> object:

        self.question: str = question
        self.intent: Intent = intent
        self.query_terms: List[str] = []


def test_basic_query_generation() -> object:

    context=MockContext("How do I enroll to a course?", Intent.REGISTRATION)

    writer=HeuristicQueryWriter(
        stopwords={"how", "do", "i", "to", "a"},
        intent_boosters={
            Intent.REGISTRATION: {"register", "course"},
            Intent.STAFF_LOOKUP: {"staff"},
        },
        max_terms=10
    )

    terms=writer.write(context.question, context.intent)

    assert "enroll" in terms
    assert "course" in terms      # booster
    assert "register" in terms    # booster
    assert "how" not in terms     # stopword
    assert "do" not in terms


def test_stopwords_removed() -> object:

    context=MockContext("How can I add a new course?", Intent.REGISTRATION)

    writer=HeuristicQueryWriter(
        stopwords={"how", "can", "i", "a"},
        intent_boosters={
            Intent.REGISTRATION: {"add", "course"},
        },
        max_terms=10
    )

    terms=writer.write(context.question, context.intent)

    assert "how" not in terms
    assert "can" not in terms
    assert "course" in terms
    assert "add" in terms
