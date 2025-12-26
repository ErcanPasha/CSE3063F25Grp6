package com.marmara.rag.pipeline.interfaces;

import com.marmara.rag.core.RagContext;

/**
 * İndeksleme stratejileri için ortak arayüz.
 * Verilen context içindeki sorgu terimlerini veya gerekli verileri kullanarak indeksi günceller.
 */
public interface IIndexer {
    void index(RagContext context);
}