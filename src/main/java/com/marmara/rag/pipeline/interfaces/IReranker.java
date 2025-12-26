package com.marmara.rag.pipeline.interfaces;

import com.marmara.rag.core.RagContext;

public interface IReranker{

    void rerank(RagContext context);
}