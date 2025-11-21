package com.marmara.rag.stage.stages;

import com.marmara.rag.core.RagContext;
import com.marmara.rag.model.Answer;
import com.marmara.rag.pipeline.interfaces.IAnswerAgent;
import com.marmara.rag.stage.IPipelineStage;

public class AnswerStage implements IPipelineStage {

    private final IAnswerAgent agent;

    public AnswerStage(IAnswerAgent agent) {
        this.agent = agent;
    }

    @Override
    public String getName() {
        return "Answer";
    }

    @Override
    public void execute(RagContext ctx) {
        Answer a = agent.answer(ctx.getQuestion(), ctx.getRankedHits());
        ctx.setAnswer(a);
    }
}
