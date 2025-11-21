package com.marmara.rag.data;

import com.fasterxml.jackson.core.type.TypeReference;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.marmara.rag.model.Chunk;

import java.io.File;
import java.util.*;

public class JsonChunkStore {
    // Hızlı erişim için Map kullanıyoruz: "docId_chunkId" -> Chunk
    private Map<String, Chunk> chunkMap = new HashMap<>();
    private final Map<String, List<Chunk>> chunksByDoc = new HashMap<>();

    public void addChunk(Chunk chunk) {
        chunksByDoc
                .computeIfAbsent(chunk.getDocId(), k -> new ArrayList<>())
                .add(chunk);
    }


    // Listeyi Map'e çeviren yardımcı metot (Daha sonra veriyi yüklerken kullanacağız)
    public void loadChunks(List<Chunk> chunkList) {
        chunkMap.clear();
        for (Chunk c : chunkList) {
            String key = c.getDocId() + "_" + c.getChunkId();
            chunkMap.put(key, c);
        }
    }

    public Chunk getChunk(String docId, int chunkId) {
        return chunkMap.get(docId + "_" + chunkId);
    }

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