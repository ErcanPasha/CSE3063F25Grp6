package com.marmara.rag.stage.stages;

import com.marmara.rag.core.RagContext;
import com.marmara.rag.pipeline.interfaces.IIndexer;
import com.marmara.rag.stage.IPipelineStage;

public class IndexingStage implements IPipelineStage {

    private final IIndexer indexer;

    public IndexingStage(IIndexer indexer) {
        this.indexer = indexer;
    }

    @Override
    public String getName() {
        return "Indexing";
    }

    @Override
    public void execute(RagContext context) {
        indexer.index(context);
    }
}