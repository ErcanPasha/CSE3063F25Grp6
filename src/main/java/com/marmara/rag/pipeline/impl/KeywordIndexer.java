package com.marmara.rag.pipeline.impl;

import com.marmara.rag.core.RagContext;
import com.marmara.rag.data.IndexEntry;
import com.marmara.rag.data.JsonChunkStore;
import com.marmara.rag.data.KeywordIndex;
import com.marmara.rag.model.Chunk;
import com.marmara.rag.pipeline.interfaces.IIndexer;

import java.util.List;
import java.util.Locale;

public class KeywordIndexer implements IIndexer {

    private final KeywordIndex index;
    private final JsonChunkStore chunkStore;

    public KeywordIndexer(KeywordIndex index, JsonChunkStore chunkStore) {
        this.index = index;
        this.chunkStore = chunkStore;
    }

    @Override
    public void index(RagContext context) {
        List<String> queryTerms = context.getQueryTerms();
        if (queryTerms == null || queryTerms.isEmpty()) {
            return;
        }

        // Lazy Indexing: Sadece sorguda geçen ve indekste olmayan kelimeleri tara
        for (String term : queryTerms) {
            // Eğer bu terim indekste hiç yoksa (null veya boş liste)
            if (index.getEntries(term).isEmpty()) {
                scanAndIndexTerm(term);
            }
        }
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