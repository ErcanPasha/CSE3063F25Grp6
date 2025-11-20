package com.marmara.rag.pipeline.stage;

import com.marmara.rag.core.RagContext;

public interface IPipelineStage {
    String getName();
    void execute(RagContext context) throws Exception;
}
