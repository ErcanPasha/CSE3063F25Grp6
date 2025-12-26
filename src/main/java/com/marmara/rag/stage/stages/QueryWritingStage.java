package com.marmara.rag.stage.stages;

import com.marmara.rag.core.RagContext;
import com.marmara.rag.stage.IPipelineStage;
import com.marmara.rag.pipeline.interfaces.IQueryWriter;

public class QueryWritingStage implements IPipelineStage {

    private final IQueryWriter writer;

    public QueryWritingStage(IQueryWriter writer) {
        this.writer = writer;
    }

    @Override
    public String getName() {
        return "QueryWriting";
    }

    @Override
    public void execute(RagContext ctx) {
        ctx.setQueryTerms(writer.write(ctx.getQuestion(), ctx.getIntent()));
    }
}
