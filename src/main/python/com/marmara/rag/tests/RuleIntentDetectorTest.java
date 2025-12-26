package com.marmara.rag.tests;

import com.marmara.rag.model.Intent;
import com.marmara.rag.pipeline.impl.RuleIntentDetector;

import org.junit.jupiter.api.Test;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

class RuleIntentDetectorTest {

    @Test
    void testDetectRegistrationIntent() {
        // Prepare keywords for each intent
        Map<Intent, Set<String>> keywords = new HashMap<>();
        keywords.put(Intent.Registration, new HashSet<>(Arrays.asList("register", "add", "drop", "enroll")));
        keywords.put(Intent.StaffLookup, new HashSet<>(Arrays.asList("office", "email", "professor")));
        keywords.put(Intent.PolicyFAQ, new HashSet<>(Arrays.asList("grading", "attendance", "exam")));
        keywords.put(Intent.Course, new HashSet<>(Arrays.asList("syllabus", "credit", "curriculum")));
        keywords.put(Intent.Unknown, new HashSet<>()); // empty

        RuleIntentDetector detector = new RuleIntentDetector(keywords);

        // Test cases
        String q1 = "I want to register for a new course";
        assertEquals(Intent.Registration, detector.detect(q1));

        String q2 = "What is the email of my professor?";
        assertEquals(Intent.StaffLookup, detector.detect(q2));

        String q3 = "What is the grading policy for midterms?";
        assertEquals(Intent.PolicyFAQ, detector.detect(q3));

        String q4 = "Show me the syllabus and credit information";
        assertEquals(Intent.Course, detector.detect(q4));

        String q5 = "Random unrelated question";
        assertEquals(Intent.Unknown, detector.detect(q5));
    }
}
