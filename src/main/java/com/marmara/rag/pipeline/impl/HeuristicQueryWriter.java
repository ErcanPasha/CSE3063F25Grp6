package com.marmara.rag.pipeline.impl;

import com.marmara.rag.model.Intent;
import com.marmara.rag.pipeline.interfaces.IQueryWriter;
import com.marmara.rag.data.KeywordIndex;
import com.marmara.rag.data.IndexEntry; // BU IMPORTU EKLEMELİSİN
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.File;
import java.io.IOException;
import java.util.*;

public class HeuristicQueryWriter implements IQueryWriter {

    private final Set<String> stopwords;
    private final Map<Intent, Set<String>> intentBoosters;
    private int maxTerms;

    public HeuristicQueryWriter(Set<String> stopwords, Map<Intent, Set<String>> intentBoosters, int maxTerm) {
        this.stopwords = (stopwords != null) ? new HashSet<>(stopwords) : new HashSet<>();
        this.intentBoosters = (intentBoosters != null) ? intentBoosters : new HashMap<>();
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

        // Tokenize
        String[] tokens = question.toLowerCase().split("\\W+");

        for (String token : tokens) {
            token = token.trim();
            if (token.length() <= 1 || stopwords.contains(token))
                continue;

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

        // Write to JSON (Mevcut yapıyı koruyoruz)
        writeToJsonFile(result);

        return result;
    }

    private String simpleStem(String token) {
        if (token.endsWith("ing") && token.length() > 4)
            return token.substring(0, token.length() - 3);
        if (token.endsWith("ed") && token.length() > 3)
            return token.substring(0, token.length() - 2);
        if (token.endsWith("s") && token.length() > 2)
            return token.substring(0, token.length() - 1);
        return token;
    }

    // --- DÜZELTİLEN KISIM BURASI ---
    private void writeToJsonFile(List<String> terms) {
        KeywordIndex index = new KeywordIndex();

        for (String term : terms) {
            // HATA ÇÖZÜMÜ:
            // KeywordIndex bizden bir 'IndexEntry' bekliyor.
            // Sorgu kelimelerinin DocID'si olmadığı için "QUERY_LOG" gibi sahte bir ID
            // veriyoruz.

            IndexEntry dummyEntry = new IndexEntry("QUERY_LOG", 0, 1);

            // Artık metodun istediği 2 parametreyi de veriyoruz.
            index.addEntry(term, dummyEntry);
        }

        String projectRoot = System.getProperty("user.dir");
        String metadataPath = projectRoot + File.separator + "metadata" + File.separator + "keyword_index.json";

        ObjectMapper objectMapper = new ObjectMapper();
        File file = new File(metadataPath);

        // Klasör yoksa oluştur (Hata almamak için güvenlik önlemi)
        file.getParentFile().mkdirs();

        try {
            objectMapper.writeValue(file, index);
        } catch (IOException e) {
            e.printStackTrace();
        }
    }
}