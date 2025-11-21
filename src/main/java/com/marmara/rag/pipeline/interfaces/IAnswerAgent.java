package com.marmara.rag.pipeline.interfaces;

import com.marmara.rag.model.Answer;
import com.marmara.rag.model.Hit;

import java.util.List;

public interface IAnswerAgent{

    Answer answer(String question, List<Hit> rankedHits);
}