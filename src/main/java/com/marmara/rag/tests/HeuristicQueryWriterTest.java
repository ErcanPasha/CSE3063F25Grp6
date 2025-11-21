package com.marmara.rag.tests;
import com.marmara.rag.pipeline.impl.*;
import com.marmara.rag.model.Intent;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.util.*;

import static org.junit.jupiter.api.Assertions.*;

public class HeuristicQueryWriterTest {

    private HeuristicQueryWriter queryWriter;
    private Set<String> stopwords;
    private Map<Intent, Set<String>> boosters;

    @BeforeEach
    public void setup() {
        // Stopwords for the tests
        stopwords = new HashSet<>(Arrays.asList(
                "is", "the", "a", "an", "of", "in", "on", "at", "for", "to", "with",
                "and", "or", "by", "how", "what", "where", "when", "who", "which", "why",
                "can", "i", "you"
        ));

        // Intent boosters
        boosters = new HashMap<>();
        boosters.put(Intent.Registration, new HashSet<>(Arrays.asList("add", "drop", "quota")));
        boosters.put(Intent.StaffLookup, new HashSet<>(Arrays.asList("office", "professor", "advisor")));

        // Initialize query writer with maxTerms = 5
        queryWriter = new HeuristicQueryWriter(stopwords, boosters, 5);
    }

    @Test
    public void testStopwordsAreRemoved() {
        String question = "What is the office of Professor Ganiz?";
        List<String> terms = queryWriter.write(question, Intent.StaffLookup);

        assertFalse(terms.contains("what"));
        assertFalse(terms.contains("is"));
        assertFalse(terms.contains("the"));
        assertFalse(terms.contains("of"));
    }

    @Test
    public void testBoostersAreIncluded() {
        String question = "Professor Ganiz";
        List<String> terms = queryWriter.write(question, Intent.StaffLookup);

        // Boosters should be added
        assertTrue(terms.contains("office"));
        assertTrue(terms.contains("professor"));
        assertTrue(terms.contains("advisor"));
    }

    @Test
    public void testSimpleStemming() {
        String question = "Running tested books";
        List<String> terms = queryWriter.write(question, Intent.Registration);

        // "Running" -> "run", "tested" -> "test", "books" -> "book"
        assertTrue(terms.contains("run"));
        assertTrue(terms.contains("test"));
        assertTrue(terms.contains("book"));
    }

    @Test
    public void testMaxTermsLimit() {
        String question = "one two three four five six seven eight nine ten";
        List<String> terms = queryWriter.write(question, Intent.Registration);

        // Ensure only 5 terms returned
        assertEquals(5, terms.size());
    }

    @Test
    public void testEmptyQuestion() {
        List<String> terms = queryWriter.write("", Intent.Unknown);
        assertTrue(terms.isEmpty());
    }

    @Test
    public void testNullIntent() {
        String question = "Add course and drop quota";
        List<String> terms = queryWriter.write(question, null);

        // Stopwords removed, boosters skipped
        assertFalse(terms.contains("and"));
        assertTrue(terms.contains("add"));
        assertTrue(terms.contains("course"));
    }
}
