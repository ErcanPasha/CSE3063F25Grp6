package com.marmara.rag.data;

public class IndexEntry {
    private String docId;
    private int chunkId;
    private int count; // Term Frequency (TF)

    public IndexEntry() {} // Jackson için

    public IndexEntry(String docId, int chunkId, int count) {
        this.docId = docId;
        this.chunkId = chunkId;
        this.count = count;
    }

    public String getDocId() { return docId; }
    public void setDocId(String docId) { this.docId = docId; }

    public int getChunkId() { return chunkId; }
    public void setChunkId(int chunkId) { this.chunkId = chunkId; }

    public int getCount() { return count; }
    public void setCount(int count) { this.count = count; }
}