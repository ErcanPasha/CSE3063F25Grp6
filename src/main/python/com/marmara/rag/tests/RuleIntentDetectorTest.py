# src/rag/tests/test_rule_intent_detector.py

import pytest
from com.marmara.rag.pipeline.impl import RuleIntentDetector
from com.marmara.rag.model.intent import Intent

class MockContext:
    def __init__(self, question):
        self.question = question
        self.intent = None


def test_registration_intent():
    context = MockContext("How can I drop a course?")
    detector = RuleIntentDetector({
        "Registration": ["register", "add", "drop", "enroll"],
        "StaffLookup": ["staff", "email", "contact"],
        "PolicyFAQ": ["policy", "guideline", "rules"]
    })

    detected = detector.detect_intent(context)
    assert detected == Intent.REGISTRATION


def test_staff_lookup_intent():
    context = MockContext("Who is the head of Computer Engineering department?")
    detector = RuleIntentDetector({
        "Registration": ["register", "add", "drop", "enroll"],
        "StaffLookup": ["staff", "email", "contact", "department"],
        "PolicyFAQ": ["policy", "guideline", "rules"]
    })

    detected = detector.detect_intent(context)
    assert detected == Intent.STAFF_LOOKUP


def test_unknown_intent():
    context = MockContext("Tell me a joke")
    detector = RuleIntentDetector({
        "Registration": ["register", "add", "drop", "enroll"],
        "StaffLookup": ["staff", "email", "contact"],
        "PolicyFAQ": ["policy", "guideline", "rules"]
    })

    detected = detector.detect_intent(context)
    assert detected == Intent.UNKNOWN
