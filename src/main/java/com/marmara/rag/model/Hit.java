package com.marmara.rag.model;

/**
 * Retriever tarafından bulunan bir sonucu (Chunk + Skor) temsil ediyo
 * Reranker yapan kişi bu listeyi işlemeli
 */
public class Hit {
    
    private Chunk chunk;
    private double score; // Retriever veya Reranker tarafından atanan skor

    public Hit(Chunk chunk, double score) {
        this.chunk = chunk;
        this.score = score;
    }

    // --- Getters ve Setters ---
    public Chunk getChunk() { return chunk; }
    public void setChunk(Chunk chunk) { this.chunk = chunk; }

    public double getScore() { return score; }
    public void setScore(double score) { this.score = score; }
}