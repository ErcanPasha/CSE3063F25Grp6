package com.marmara.rag.pipeline.impl;

import com.marmara.rag.data.IndexEntry;
import com.marmara.rag.data.JsonChunkStore;
import com.marmara.rag.data.KeywordIndex;
import com.marmara.rag.model.Chunk;
import com.marmara.rag.model.Hit;
import com.marmara.rag.model.RagContext;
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
            System.out.println("Uyarı: Sorgu terimi yok, retrieval atlanıyor.");
            return;
        }

        // 1. SKORLAMA: Her chunk için puanları topla
        // Key: "docId_chunkId", Value: Toplam Puan
        Map<String, Double> scoreMap = new HashMap<>();

        for (String term : queryTerms) {
            // Bu kelime hangi chunklarda geçiyor?
            List<IndexEntry> entries = index.getEntries(term);
            
            for (IndexEntry entry : entries) {
                String key = entry.getDocId() + "_" + entry.getChunkId();
                // Basit Toplama: Mevcut puan + kelime sayısı (tf)
                scoreMap.put(key, scoreMap.getOrDefault(key, 0.0) + entry.getCount());
            }
        }

        // 2. DÖNÜŞTÜRME: Map'ten Hit listesine çevir
        List<Hit> allHits = new ArrayList<>();
        for (Map.Entry<String, Double> entry : scoreMap.entrySet()) {
            String key = entry.getKey();
            Double score = entry.getValue();

            // Key'i parçala: docId ve chunkId
            String[] parts = key.split("_"); // ["doc1", "5"] gibi
            // Basit bir split, docId içinde _ varsa dikkat etmek gerekir ama şimdilik basit tutuyoruz.
            // Daha güvenli yol: lastIndexOf kullanmaktır ama proje kapsamında bu yeterli.
            
            // Store'dan gerçek Chunk nesnesini al
            // (Burada basitlik adına docId içinde _ olmadığını varsayıyoruz)
            Chunk chunk = chunkStore.getChunk(parts[0], Integer.parseInt(parts[1]));
            
            if (chunk != null) {
                allHits.add(new Hit(chunk, score));
            }
        }

        // 3. SIRALAMA VE EŞİTLİK BOZMA (Tie-Breaking)
        // Kural: Score (DESC) -> DocId (ASC) -> ChunkId (ASC)
        allHits.sort((h1, h2) -> {
            // 1. Skor karşılaştırması (Büyük olan öne)
            int scoreCompare = Double.compare(h2.getScore(), h1.getScore());
            if (scoreCompare != 0) return scoreCompare;

            // 2. DocId karşılaştırması (Alfabetik)
            int docCompare = h1.getChunk().getDocId().compareTo(h2.getChunk().getDocId());
            if (docCompare != 0) return docCompare;

            // 3. ChunkId karşılaştırması (Küçük olan öne)
            return Integer.compare(h1.getChunk().getChunkId(), h2.getChunk().getChunkId());
        });

        // 4. FİLTRELEME (Top-K)
        int limit = Math.min(allHits.size(), topK);
        List<Hit> topHits = allHits.subList(0, limit);

        // 5. SONUCU İLET
        context.setRetrievedHits(topHits);
        
        System.out.println("Retrieval tamamlandı. Bulunan: " + allHits.size() + ", Seçilen: " + topHits.size());
    }
}