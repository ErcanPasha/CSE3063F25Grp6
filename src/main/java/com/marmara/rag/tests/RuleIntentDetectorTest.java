package com.marmara.rag.tests;

import com.marmara.rag.model.Intent;
import com.marmara.rag.pipeline.impl.RuleIntentDetector;

import org.junit.jupiter.api.Test;

import java.util.*;

import static org.junit.jupiter.api.Assertions.*;

class RuleIntentDetectorTest {

    @Test
    void testDetectIntentCorrectly() {

        Map<Intent, Set<String>> keywords = new HashMap<>();
        keywords.put(Intent.Registration,
                new HashSet<>(Arrays.asList("register", "add", "drop", "enroll")));

        keywords.put(Intent.StaffLookup,
                new HashSet<>(Arrays.asList("office", "email", "professor")));

        keywords.put(Intent.PolicyFAQ,
                new HashSet<>(Arrays.asList("grading", "attendance", "exam")));

        keywords.put(Intent.Course,
                new HashSet<>(Arrays.asList("syllabus", "credit", "curriculum")));

        keywords.put(Intent.Unknown, new HashSet<>()); // fallback intent

        RuleIntentDetector detector = new RuleIntentDetector(keywords);

        // --- Test Registration Intent ---
        assertEquals(
                Intent.Registration,
                detector.detect("I want to register for a new course"));

        // --- Test Staff Lookup Intent ---
        assertEquals(
                Intent.StaffLookup,
                detector.detect("What is the email of my professor?"));

        // --- Test Policy FAQ Intent ---
        assertEquals(
                Intent.PolicyFAQ,
                detector.detect("What is the grading policy for midterms?"));

        // --- Test Course Intent ---
        assertEquals(
                Intent.Course,
                detector.detect("Show me the syllabus and credit information"));

        // --- Unknown Intent ---
        assertEquals(
                Intent.Unknown,
                detector.detect("This sentence has nothing related"));
    }
}
