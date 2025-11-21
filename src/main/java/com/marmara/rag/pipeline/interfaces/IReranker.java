package com.marmara.rag.pipeline.interfaces;

import com.marmara.rag.model.Hit;

import java.util.List;

public interface IReranker{

    List<Hit> rerank(String question, List<Hit> retrievedHits);
}