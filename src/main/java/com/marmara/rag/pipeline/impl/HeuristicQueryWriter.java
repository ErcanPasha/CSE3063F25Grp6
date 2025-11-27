package com.marmara.rag.pipeline.impl;

import com.marmara.rag.model.Intent;
import com.marmara.rag.pipeline.interfaces.IQueryWriter;
import com.marmara.rag.data.KeywordIndex;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.File;
import java.io.IOException;
import java.util.*;

public class HeuristicQueryWriter implements IQueryWriter {

    private final Set<String> stopwords;
    private final Map<Intent, Set<String>> intentBoosters;
    private int maxTerms;

    public HeuristicQueryWriter(Set<String> stopwords, Map<Intent, Set<String>> intentBoosters, int maxTerm) {
        this.stopwords = (stopwords != null)
                ? new HashSet<>(stopwords)
                : new HashSet<>();
        this.intentBoosters = (intentBoosters != null)
                ? intentBoosters
                : new HashMap<>();
        this.maxTerms = maxTerm;
    }

    @Override
    public List<String> write(String question, Intent intent) {
        List<String> result = new ArrayList<>();
        Set<String> unique = new LinkedHashSet<>();

        // Add intent boosters
        if (intent != null && intentBoosters.containsKey(intent)) {
            unique.addAll(intentBoosters.get(intent));
        }

        // Tokenize the question
        String[] tokens = question.toLowerCase().split("\\W+");

        for (String token : tokens) {
            token = token.trim();

            if (token.length() <= 1 || stopwords.contains(token))
                continue;

            // Optional basic stemming
            token = simpleStem(token);
            unique.add(token);
        }

        // Keep top N tokens
        int count = 0;
        for (String term : unique) {
            if (count >= maxTerms)
                break;
            result.add(term);
            count++;
        }

        // Write terms to the keyword_index.json file
        writeToJsonFile(result);

        return result;
    }

    // Simple stemming method for token simplification
    private String simpleStem(String token) {
        if (token.endsWith("ing") && token.length() > 4)
            return token.substring(0, token.length() - 3);
        if (token.endsWith("ed") && token.length() > 3)
            return token.substring(0, token.length() - 2);
        if (token.endsWith("s") && token.length() > 2)
            return token.substring(0, token.length() - 1);
        return token;
    }

    // Write the query terms to the keyword_index.json file
    private void writeToJsonFile(List<String> terms) {
        KeywordIndex index = new KeywordIndex();

        // Add terms to the index (assuming we have a method to add terms to the index)
        for (String term : terms) {
            index.addTerm(term); // Assume there's a method to add terms to the index
        }

        // Get the project root directory dynamically
        String projectRoot = System.getProperty("user.dir"); // Get the current directory
        String metadataPath = projectRoot + File.separator + "metadata" + File.separator + "keyword_index.json";

        // Write to the keyword_index.json file
        ObjectMapper objectMapper = new ObjectMapper();
        File file = new File(metadataPath);

        try {
            objectMapper.writeValue(file, index);
        } catch (IOException e) {
            e.printStackTrace();
        }
    }
}
