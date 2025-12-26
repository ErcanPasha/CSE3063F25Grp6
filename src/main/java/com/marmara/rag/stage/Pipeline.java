package com.marmara.rag.stage;

import com.marmara.rag.core.RagContext;
import com.marmara.rag.trace.TraceBus;
import com.marmara.rag.trace.TraceEvent;

import java.util.List;

public class Pipeline {

    private final List<IPipelineStage> stages;
    private final TraceBus traceBus;

    public Pipeline(List<IPipelineStage> stages, TraceBus traceBus) {
        this.stages = stages;
        this.traceBus = traceBus;
    }

    public void run(RagContext ctx) {

        for (IPipelineStage stage : stages) {

            long start = System.currentTimeMillis();

            TraceEvent event = new TraceEvent(stage.getName(), ctx.snapshot());

            try {
                stage.execute(ctx);   // Stage’in işi
                event.setOutputs(ctx.snapshot());
            } catch (Exception ex) {
                event.setError(ex.getMessage());
            }

            long end = System.currentTimeMillis();
            event.setDurationMs(end - start);

            traceBus.publish(event);
        }
    }
}
