package com.marmara.rag.pipeline.interfaces;

import com.marmara.rag.core.RagContext;
import com.marmara.rag.model.Answer;
import com.marmara.rag.model.Hit;

import java.util.List;

public interface IAnswerAgent{

    void answer(RagContext context);
}