# src/main/python/com/marmara/rag/model/intent.py

from enum import Enum


class Intent(Enum):
    REGISTRATION: str = "Registration"
    STAFF_LOOKUP: str = "StaffLookup"
    POLICY_FAQ: str = "PolicyFAQ"
    COURSE: str = "Course"
    UNKNOWN: str = "Unknown"
