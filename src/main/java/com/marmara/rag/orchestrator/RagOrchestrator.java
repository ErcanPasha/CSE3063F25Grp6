package com.marmara.rag.orchestrator;

import com.marmara.rag.config.ConfigDataLoader;
import com.marmara.rag.config.ConfigLoader;
import com.marmara.rag.config.RagConfig;
import com.marmara.rag.core.RagContext;
import com.marmara.rag.data.JsonChunkStore;
import com.marmara.rag.data.KeywordIndex;
import com.marmara.rag.model.Answer;
import com.marmara.rag.model.Intent;
import com.marmara.rag.pipeline.impl.HeuristicQueryWriter;
import com.marmara.rag.pipeline.impl.KeywordRetriever;
import com.marmara.rag.pipeline.impl.RuleIntentDetector;
import com.marmara.rag.pipeline.interfaces.IIntentDetector;
import com.marmara.rag.pipeline.interfaces.IQueryWriter;
import com.marmara.rag.pipeline.interfaces.IRetriever;
import com.marmara.rag.stage.IPipelineStage;
import com.marmara.rag.stage.Pipeline;
import com.marmara.rag.stage.stages.IntentDetectionStage;
import com.marmara.rag.stage.stages.QueryWritingStage;
import com.marmara.rag.stage.stages.RetrievalStage;
import com.marmara.rag.trace.JsonlTraceSink;
import com.marmara.rag.trace.TraceBus;

import java.io.File;
import java.io.ObjectInputFilter;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.*;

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

        List<IPipelineStage> stages = buildStages(config);

        this.pipeline = new Pipeline(stages, this.traceBus);

    }

    /**
     * Pipeline'ta calisacak stage zincirini olusturur.
     * Burasi tamamen "wiring" (bağlama) katmanı; stage logic'leri baska takimin sorumlulugunda.
     */
    private List<IPipelineStage> buildStages(RagConfig config) {
        List<IPipelineStage> stages = new ArrayList<>();


        // === 1. Intent Detector ===

        Map<Intent, Set<String>> intentKeywords =
                ConfigDataLoader.loadIntentRules(
                        resolvePath(config != null && config.intentDetector != null
                                ? config.intentDetector.rulesFile
                                : null)
                );

        IIntentDetector intentDetector = new RuleIntentDetector(intentKeywords);
        stages.add(new IntentDetectionStage(intentDetector));


        // === 2. Query Writer ===

        Set<String> stopwords =
                ConfigDataLoader.loadStopwords(
                        resolvePath(config != null && config.queryWriter != null
                                ? config.queryWriter.stopwords
                                : null)
                );

        Map<Intent, Set<String>> intentBoosters =
                ConfigDataLoader.loadBoosters(
                        resolvePath(config != null && config.queryWriter != null
                                ? config.queryWriter.boosters
                                : null)
                );

        int maxTerms = (config != null && config.queryWriter != null)
                ? config.queryWriter.maxTerms
                : 10;

        IQueryWriter queryWriter = new HeuristicQueryWriter(stopwords, intentBoosters, maxTerms);
        stages.add(new QueryWritingStage(queryWriter));

        // === 3. Retriever (Keyword) ===
        String indexPath = resolvePath(
                config != null && config.retriever != null
                        ? config.retriever.indexPath
                        : null
        );
        KeywordIndex keywordIndex = KeywordIndex.fromJson(indexPath);

        JsonChunkStore chunkStore = JsonChunkStore.fromJson(
                resolvePath(config != null && config.retriever != null
                        ? config.retriever.chunkStorePath
                        : null)
        );

        int topK = (config != null && config.retriever != null)
                ? config.retriever.topK
                : 10;

        IRetriever retriever = new KeywordRetriever(keywordIndex, chunkStore, topK);
        stages.add(new RetrievalStage(retriever));


        // === 4. Reranker ===
        // IReranker icin implementation henuz yok. Hazir oldugunda uncomment edilebilir.
        // IReranker reranker = ...;
        // stages.add(new RerankingStage(reranker));

        // === 5. Answer Agent ===
        // IAnswerAgent icin implementation henuz yok. Hazir oldugunda uncomment edilebilir.
        // IAnswerAgent answerAgent = ...;
        // stages.add(new AnswerStage(answerAgent));




        return stages;
    }

    /**
     * Disaridan tek giris noktasi:
     * Soru alir, context olusturur, pipeline'i calistirir ve cevabi dondurur.
     */
    public Answer run(String question) {
        RagContext context = new RagContext(question);

        // Stage listesi su anda Intent + Query + Retrieval asamasini calistiriyor.
        pipeline.run(context);

        // AnswerStage bagli degilse null olabilir.
        return context.getAnswer();
    }

    public RagConfig getConfig() {
        return config;
    }

    public String getConfigPath() {
        return configPath;
    }

    private String resolvePath(String path) {
        if (path == null || path.isEmpty()) {
            return null;
        }
        File p = new File(path);
        if (p.isAbsolute()) {
            return path;
        }
        File cfgFile = new File(configPath);
        File baseDir = cfgFile.getParentFile();
        if (baseDir == null) {
            return path;
        }
        return new File(baseDir, path).getPath();
    }



}