package com.marmara.rag.pipeline.interfaces;

import com.marmara.rag.core.RagContext;

public interface IAnswerAgent {

    void answer(RagContext context);
}