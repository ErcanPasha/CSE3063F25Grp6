package com.marmara.rag.stage.stages;

import com.marmara.rag.core.RagContext;
import com.marmara.rag.pipeline.interfaces.IReranker;
import com.marmara.rag.stage.IPipelineStage;

public class RerankingStage implements IPipelineStage {

    private final IReranker reranker;

    public RerankingStage(IReranker reranker) {
        this.reranker = reranker;
    }

    @Override
    public String getName() {
        return "Reranking";
    }

    @Override
    public void execute(RagContext ctx) {
        ctx.setRankedHits(
                reranker.rerank(ctx.getQuestion(), ctx.getRetrievedHits())
        );
    }
}
