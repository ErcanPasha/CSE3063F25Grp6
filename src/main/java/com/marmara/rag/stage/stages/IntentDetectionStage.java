package com.marmara.rag.stage.stages;

import com.marmara.rag.core.RagContext;
import com.marmara.rag.stage.IPipelineStage;
import com.marmara.rag.pipeline.interfaces.IIntentDetector;

public class IntentDetectionStage implements IPipelineStage {

    private final IIntentDetector detector;

    public IntentDetectionStage(IIntentDetector detector) {
        this.detector = detector;
    }

    @Override
    public String getName() {
        return "IntentDetection";
    }

    @Override
    public void execute(RagContext ctx) {
        ctx.setIntent(detector.detect(ctx.getQuestion()));
    }
}
