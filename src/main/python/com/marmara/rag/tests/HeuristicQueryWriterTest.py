# src/rag/tests/test_heuristic_query_writer.py

import pytest
from com.marmara.rag.pipeline.impl import HeuristicQueryWriter
from com.marmara.rag.model.intent import Intent

class MockContext:
    def __init__(self, question, intent):
        self.question = question
        self.intent = intent
        self.query_terms = []


def test_basic_query_generation():
    context = MockContext("How do I enroll to a course?", Intent.REGISTRATION)

    writer = HeuristicQueryWriter(
        stopwords={"how", "do", "i", "to", "a"},
        intent_boosters={
            Intent.REGISTRATION: ["register", "course"],
            Intent.STAFF_LOOKUP: ["staff"],
        }
    )

    terms = writer.write_query(context)

    assert "enroll" in terms
    assert "course" in terms       # booster kelimesi
    assert "register" in terms     # booster kelimesi
    assert "how" not in terms      # stopword filtresi


def test_stopwords_removed():
    context = MockContext("How can I add a new course?", Intent.REGISTRATION)

    writer = HeuristicQueryWriter(
        stopwords={"how", "can", "i", "a"},
        intent_boosters={Intent.REGISTRATION: ["add", "course"]}
    )

    terms = writer.write_query(context)

    assert "how" not in terms
    assert "can" not in terms
    assert "course" in terms
