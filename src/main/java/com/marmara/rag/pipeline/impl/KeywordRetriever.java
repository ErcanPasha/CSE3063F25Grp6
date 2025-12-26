package com.marmara.rag.pipeline.impl;

import com.marmara.rag.data.IndexEntry;
import com.marmara.rag.data.JsonChunkStore;
import com.marmara.rag.data.KeywordIndex;
import com.marmara.rag.model.Chunk;
import com.marmara.rag.model.Hit;
import com.marmara.rag.core.RagContext;
import com.marmara.rag.pipeline.interfaces.IRetriever;

import java.util.*;

public class KeywordRetriever implements IRetriever {

    private final KeywordIndex index;
    private final JsonChunkStore chunkStore;
    private final int topK;

    public KeywordRetriever(KeywordIndex index, JsonChunkStore chunkStore, int topK) {
        this.index = index;
        this.chunkStore = chunkStore;
        this.topK = topK;
    }

    @Override
    public void retrieve(RagContext context) {
        List<String> queryTerms = context.getQueryTerms();
        if (queryTerms == null || queryTerms.isEmpty()) {
            System.out.println("warning: No query term, retrieval skipped.");
            return;
        }

        // 1. EKSİK KELİMELERİ TARAMA VE İNDEKSE EKLEME (Lazy Indexing)
        for (String term : queryTerms) {
            // Eğer bu terim indekste hiç yoksa (null veya boş liste)
            if (index.getEntries(term).isEmpty()) {
                System.out.println("[Retriever] Terim indekste yok, chunklar taraniyor: " + term);
                scanAndIndexTerm(term);
            }
        }

        // 2. SKORLAMA (Artık indeks dolu olduğu için normal akış devam eder)
        Map<String, Double> scoreMap = new HashMap<>();

        for (String term : queryTerms) {
            List<IndexEntry> entries = index.getEntries(term);

            for (IndexEntry entry : entries) {
                String key = entry.getDocId() + "_" + entry.getChunkId();
                scoreMap.put(key, scoreMap.getOrDefault(key, 0.0) + entry.getCount());
            }
        }

        // 3. Map'ten Hit listesine çevir
        List<Hit> allHits = new ArrayList<>();
        for (Map.Entry<String, Double> entry : scoreMap.entrySet()) {
            String key = entry.getKey();
            Double score = entry.getValue();

            // Güvenli Parçalama
            int lastUnderscore = key.lastIndexOf("_");
            if (lastUnderscore == -1) continue;

            String docId = key.substring(0, lastUnderscore);
            String chunkIdStr = key.substring(lastUnderscore + 1);

            try {
                int cId = Integer.parseInt(chunkIdStr);
                Chunk chunk = chunkStore.getChunk(docId, cId);
                if (chunk != null) {
                    allHits.add(new Hit(chunk, score));
                }
            } catch (Exception e) {
                System.err.println("Hit oluşturma hatası: " + key);
            }
        }

        // 4. Ranking
        allHits.sort((h1, h2) -> {
            int scoreCompare = Double.compare(h2.getScore(), h1.getScore());
            if (scoreCompare != 0) return scoreCompare;
            int docCompare = h1.getChunk().getDocId().compareTo(h2.getChunk().getDocId());
            if (docCompare != 0) return docCompare;
            return Integer.compare(h1.getChunk().getChunkId(), h2.getChunk().getChunkId());
        });

        // 5. Filtreleme ve Sonuç
        int limit = Math.min(allHits.size(), topK);
        context.setRetrievedHits(allHits.subList(0, limit));

        System.out.println("Retrieval completed. Total hits: " + allHits.size());
    }

    // Yardımcı Metot: Tek bir kelime için tüm chunkları tarar
    private void scanAndIndexTerm(String term) {
        String searchTerm = term.toLowerCase(Locale.ROOT);

        for (Chunk chunk : chunkStore.getAllChunks()) {
            String text = chunk.getText().toLowerCase(Locale.ROOT);

            int count = countOccurrences(text, searchTerm);

            if (count > 0) {
                // İndekse ekle
                IndexEntry entry = new IndexEntry(chunk.getDocId(), chunk.getChunkId(), count);
                index.addEntry(term, entry);
            }
        }
    }

    private int countOccurrences(String text, String term) {
        int count = 0;
        int idx = 0;
        while ((idx = text.indexOf(term, idx)) != -1) {
            count++;
            idx += term.length();
        }
        return count;
    }
}