package com.marmara.rag.orchestrator;

import com.marmara.rag.config.ConfigLoader;
import com.marmara.rag.config.RagConfig;
import com.marmara.rag.core.RagContext;
import com.marmara.rag.model.Answer;

public class RagOrchestrator {

    private final String configPath;
    private final RagConfig config;

    // TODO: Bir sonraki adimda eklenecek:
    // private final Pipeline pipeline;
    // private final TraceBus traceBus;

    public RagOrchestrator(String configPath) {
        this.configPath = configPath;
        this.config = ConfigLoader.load(configPath);

        // TODO:
        // - TraceBus olusturulacak
        // - JsonlTraceSink traceBus'a eklenecek
        // - ComponentFactory ile PipelineStage listesi yaratilip, Pipeline nesnesi olusturulacak.
    }

    public Answer run(String question) {
        // 1) Soru icin context olustur
        RagContext context = new RagContext(question);

        // 2) pipeline cagrisini eklenecek
        // pipeline.run(context);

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
