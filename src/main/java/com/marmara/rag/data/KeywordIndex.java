package com.marmara.rag.data;

import com.fasterxml.jackson.databind.ObjectMapper;

import java.io.File;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class KeywordIndex {
    // Token -> List of Entries map'i
    private Map<String, List<IndexEntry>> index = new HashMap<>();

    public void addEntry(String term, IndexEntry entry) {
        index.computeIfAbsent(term, k -> new ArrayList<>()).add(entry);
    }

    public List<IndexEntry> getEntries(String term) {
        return index.getOrDefault(term, new ArrayList<>());
    }

    // Getters Setters
    public Map<String, List<IndexEntry>> getIndex() { return index; }
    public void setIndex(Map<String, List<IndexEntry>> index) { this.index = index; }

    public static KeywordIndex fromJson(String path) {
        try {
            ObjectMapper mapper = new ObjectMapper();
            return mapper.readValue(new File(path), KeywordIndex.class);
        } catch (Exception e) {
            throw new RuntimeException("KeywordIndex JSON yuklenemedi: " + path, e);
        }
    }
}