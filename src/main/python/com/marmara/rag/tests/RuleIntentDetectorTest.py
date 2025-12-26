# src/rag/tests/test_rule_intent_detector.py

import pytest
from typing import Dict, List, Set

from com.marmara.rag.pipeline.impl import RuleIntentDetector
from com.marmara.rag.model.intent import Intent


class MockContext:
    def __init__(self, question: str) -> object:

        self.question: str = question
        self.intent: Intent | None = None


def test_registration_intent() -> object:

    context=MockContext("How can I drop a course?")

    detector=RuleIntentDetector({
        Intent.REGISTRATION: {"register", "add", "drop", "enroll"},
        Intent.STAFF_LOOKUP: {"staff", "email", "contact"},
        Intent.POLICY_FAQ: {"policy", "guideline", "rules"},
    })

    detected=detector.detect(context.question)
    assert detected == Intent.REGISTRATION


def test_staff_lookup_intent() -> object:

    context=MockContext("Who is the head of Computer Engineering department?")

    detector=RuleIntentDetector({
        Intent.REGISTRATION: {"register", "add", "drop", "enroll"},
        Intent.STAFF_LOOKUP: {"staff", "email", "contact", "department"},
        Intent.POLICY_FAQ: {"policy", "guideline", "rules"},
    })

    detected=detector.detect(context.question)
    assert detected == Intent.STAFF_LOOKUP


def test_unknown_intent() -> object:

    context=MockContext("Tell me a joke")

    detector=RuleIntentDetector({
        Intent.REGISTRATION: {"register", "add", "drop", "enroll"},
        Intent.STAFF_LOOKUP: {"staff", "email", "contact"},
        Intent.POLICY_FAQ: {"policy", "guideline", "rules"},
    })

    detected=detector.detect(context.question)
    assert detected == Intent.UNKNOWN
