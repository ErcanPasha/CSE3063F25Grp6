package com.marmara.rag.tests;

import com.marmara.rag.model.Intent;
import com.marmara.rag.pipeline.impl.HeuristicQueryWriter;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

import java.util.*;

import static org.junit.jupiter.api.Assertions.*;

public class HeuristicQueryWriterTest {

    private Set<String> stopwords;
    private Map<Intent, Set<String>> boosters;
    private HeuristicQueryWriter writer;

    @BeforeEach
    void setup() {
        stopwords = new HashSet<>(Arrays.asList("the", "is", "on", "in"));
        
        boosters = new HashMap<>();
        boosters.put(Intent.Unknown, new HashSet<>(Arrays.asList("university", "campus")));

        // maxTerms = 5
        writer = new HeuristicQueryWriter(stopwords, boosters, 5);
    }

    @Test
    void testStopwordsAreFiltered() {
        List<String> result = writer.write("The university is on the campus", Intent.Unknown);
        
        assertFalse(result.contains("the"));
        assertFalse(result.contains("is"));
        assertFalse(result.contains("on"));
    }

    @Test
    void testBoostersAreAdded() {
        List<String> result = writer.write("Where is the library?", Intent.Unknown);

        assertTrue(result.contains("university"));
        assertTrue(result.contains("campus"));
    }

    @Test
    void testStemmingWorks() {
        List<String> result = writer.write("students studying studies", Intent.Unknown);

        assertTrue(result.contains("student"));
        assertTrue(result.contains("study"));
    }

    @Test
    void testMaxTermsLimit() {
        List<String> result = writer.write(
                "library map course registration building engineering", 
                Intent.Unknown
        );

        assertTrue(result.size() <= 5);
    }

    @Test
    void testUniqueTerms() {
        List<String> result = writer.write("library library library", Intent.Unknown);

        long count = result.stream().filter(term -> term.equals("library")).count();
        assertEquals(1, count);
    }
}
