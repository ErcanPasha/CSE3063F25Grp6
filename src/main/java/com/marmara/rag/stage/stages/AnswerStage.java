package com.marmara.rag.stage.stages;

import com.marmara.rag.core.RagContext;
import com.marmara.rag.pipeline.interfaces.IAnswerAgent;
import com.marmara.rag.stage.IPipelineStage;

public class AnswerStage implements IPipelineStage {

    private final IAnswerAgent answerAgent;

    public AnswerStage(IAnswerAgent answerAgent) {
        this.answerAgent = answerAgent;
    }

    @Override
    public void execute(RagContext context) {
        answerAgent.answer(context);
    }

    @Override
    public String getName() {
        return "AnswerStage";
    }
}
