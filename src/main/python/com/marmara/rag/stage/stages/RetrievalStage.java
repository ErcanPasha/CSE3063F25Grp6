package com.marmara.rag.stage.stages;

import com.marmara.rag.core.RagContext;
import com.marmara.rag.pipeline.interfaces.IRetriever;
import com.marmara.rag.stage.IPipelineStage;

public class RetrievalStage implements IPipelineStage {

    private final IRetriever retriever;

    public RetrievalStage(IRetriever retriever) {
        this.retriever = retriever;
    }

    @Override
    public String getName() {
        return "Retrieval";
    }

    @Override
    public void execute(RagContext ctx) {
        /** Burası normalde contexti güncellemeli, şuanda güncellemeyi yapan implementation bu işlemi yapıyor.
         *  İmplementation return yapmalı ve stage aşamasında context gelen sonuç ile güncellenmeli
         *
         *  ctx.setRetrievedHits(retriever.retrieve(ctx)); */

        // burası yukarıdaki mesaja göre güncellenmeli.
        retriever.retrieve(ctx);

    }
}
