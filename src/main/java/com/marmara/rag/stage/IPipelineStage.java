package com.marmara.rag.stage;

import com.marmara.rag.core.RagContext;

public interface IPipelineStage {
    String getName();
    void execute(RagContext context) throws Exception;
}
