package com.marmara.rag.orchestrator;

import com.marmara.rag.config.ConfigLoader;
import com.marmara.rag.config.RagConfig;
import com.marmara.rag.core.RagContext;
import com.marmara.rag.model.Answer;
import com.marmara.rag.stage.IPipelineStage;
import com.marmara.rag.stage.Pipeline;
import com.marmara.rag.trace.JsonlTraceSink;
import com.marmara.rag.trace.TraceBus;

import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.Collections;
import java.util.List;

public class RagOrchestrator {

    private final String configPath;
    private final RagConfig config;
    private final TraceBus traceBus;
    private final Pipeline pipeline;


    public RagOrchestrator(String configPath) {
        this.configPath = configPath;
        this.config = ConfigLoader.load(configPath);

        this.traceBus = new TraceBus();

        String timestamp = LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyyMMdd-HHmmss"));
        String logPath = "logs/run-" + timestamp + ".jsonl";

        this.traceBus.addSink(new JsonlTraceSink(logPath));

        // 3) PipelineStage listesini olustur (SIMDI BOS, ekip daha sonra dolduracak)
        List<IPipelineStage> stages = Collections.emptyList();
        // TODO: ileride burada config'e gore:
        // - IntentDetectionStage
        // - QueryWritingStage
        // - RetrievalStage
        // - RerankingStage
        // - AnswerStage

        this.pipeline = new Pipeline(stages, this.traceBus);

    }

    public Answer run(String question) {
        // 1) Soru icin context olustur
        RagContext context = new RagContext(question);

        pipeline.run(context);

        // 3) Simdilik dummy/placeholder answer
        // (Ilerde Answer'a text + citations eklendiginde burasi guncellenecek.)
        return null;
    }

    public RagConfig getConfig() {
        return config;
    }
    public String getConfigPath() {
        return configPath;
    }
}