package com.marmara.rag.data;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.marmara.rag.model.Chunk;

import java.io.File;
import java.util.*;

public class JsonChunkStore {
    // Hızlı erişim için Map: "docId_chunkId" -> Chunk
    private Map<String, Chunk> chunkMap = new HashMap<>();

    // Bu map şu an kullanılmıyor ama yapıyı bozmayalım
    private final Map<String, List<Chunk>> chunksByDoc = new HashMap<>();

    public void addChunk(Chunk chunk) {
        chunkMap.put(chunk.getDocId() + "_" + chunk.getChunkId(), chunk);
        chunksByDoc
                .computeIfAbsent(chunk.getDocId(), k -> new ArrayList<>())
                .add(chunk);
    }

    public Chunk getChunk(String docId, int chunkId) {
        return chunkMap.get(docId + "_" + chunkId);
    }

    // --- YENİ EKLENEN METOT ---
    // Retriever'ın tarama yapabilmesi için tüm chunkları veriyoruz
    public Collection<Chunk> getAllChunks() {
        return chunkMap.values();
    }
    // --------------------------

    public static JsonChunkStore fromJson(String path) {
        if (path == null || path.isEmpty()) {
            throw new IllegalArgumentException("JsonChunkStore path bos olamaz");
        }

        try {
            ObjectMapper mapper = new ObjectMapper();
            List<Chunk> chunkList = mapper.readValue(
                    new File(path),
                    new TypeReference<List<Chunk>>() {}
            );

            JsonChunkStore store = new JsonChunkStore();
            for (Chunk c : chunkList) {
                store.addChunk(c);
            }
            return store;

        } catch (Exception e) {
            throw new RuntimeException("JsonChunkStore yuklenemedi: " + path, e);
        }
    }
}