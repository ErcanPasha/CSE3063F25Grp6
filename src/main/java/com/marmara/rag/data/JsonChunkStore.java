package com.marmara.rag.data;

import com.marmara.rag.model.Chunk;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class JsonChunkStore {
    // Hızlı erişim için Map kullanıyoruz: "docId_chunkId" -> Chunk
    private Map<String, Chunk> chunkMap = new HashMap<>();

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
}