package com.marmara.rag.pipeline.interfaces;

import com.marmara.rag.core.RagContext;

/**
 * Arama stratejileri için ortak arayüz.
 * (Strategy Pattern)
 */
public interface IRetriever {
    
    /**
     * Verilen context içindeki sorguyu kullanarak arama yapar 
     * ve bulunan sonuçları yine context içine (setRetrievedHits) yazar.
     * * @param context Pipeline bağlamı
     */
    void retrieve(RagContext context);
}