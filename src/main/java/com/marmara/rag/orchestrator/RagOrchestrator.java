package com.marmara.rag.orchestrator;

import com.marmara.rag.config.ConfigDataLoader;
import com.marmara.rag.config.ConfigLoader;
import com.marmara.rag.config.RagConfig;
import com.marmara.rag.core.RagContext;
import com.marmara.rag.data.JsonChunkStore;
import com.marmara.rag.data.KeywordIndex;
import com.marmara.rag.model.Answer;
import com.marmara.rag.model.Intent;
import com.marmara.rag.pipeline.impl.*;
import com.marmara.rag.pipeline.interfaces.*;
import com.marmara.rag.stage.IPipelineStage;
import com.marmara.rag.stage.Pipeline;
import com.marmara.rag.stage.stages.*;
import com.marmara.rag.trace.JsonlTraceSink;
import com.marmara.rag.trace.TraceBus;

import java.io.File;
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

        // Log klasörü yoksa oluştur
        try {
            String timestamp = LocalDateTime.now().format(DateTimeFormatter.ofPattern("yyyyMMdd-HHmmss"));
            String logPath = "logs/run-" + timestamp + ".jsonl";

            this.traceBus.addSink(new JsonlTraceSink(logPath));
        } catch (Exception e) {
            System.err.println("[WARN] Log sistemi baslatilamadi: " + e.getMessage());
        }

        List<IPipelineStage> stages = buildStages(config);
        this.pipeline = new Pipeline(stages, this.traceBus);
    }

    private List<IPipelineStage> buildStages(RagConfig config) {
        List<IPipelineStage> stages = new ArrayList<>();

        // 1. Intent
        String rulesPath = resolvePath(config.intentDetector != null ? config.intentDetector.rulesFile : null);
        var intentKeywords = ConfigDataLoader.loadIntentRules(rulesPath);
        stages.add(new IntentDetectionStage(new RuleIntentDetector(intentKeywords)));

        // 2. Query Writer
        String stopwordsPath = resolvePath(config.queryWriter != null ? config.queryWriter.stopwords : null);
        var stopwords = ConfigDataLoader.loadStopwords(stopwordsPath);

        String boostersPath = resolvePath(config.queryWriter != null ? config.queryWriter.boosters : null);
        var boosters = ConfigDataLoader.loadBoosters(boostersPath);

        int maxTerms = (config.queryWriter != null) ? config.queryWriter.maxTerms : 10;
        stages.add(new QueryWritingStage(new HeuristicQueryWriter(stopwords, boosters, maxTerms)));

        // 3. Retriever (DİNAMİK)
        String indexPath = resolvePath(config.retriever != null ? config.retriever.indexPath : null);
        String chunkPath = resolvePath(config.retriever != null ? config.retriever.chunkStorePath : null);

        // İndeks dosyası boş olsa bile nesneyi oluşturuyoruz, Retriever içini dolduracak.
        KeywordIndex keywordIndex = new KeywordIndex();
        try {
            // Eğer dosya varsa yükle, yoksa boş başlat
            if (indexPath != null && new File(indexPath).exists()) {
                keywordIndex = KeywordIndex.fromJson(indexPath);
            }
        } catch (Exception e) {
            System.out.println("Index yüklenemedi, boş başlatılıyor (Runtime'da dolacak).");
        }

        JsonChunkStore chunkStore = JsonChunkStore.fromJson(chunkPath);
        int topK = (config.retriever != null) ? config.retriever.topK : 10;

        stages.add(new RetrievalStage(new KeywordRetriever(keywordIndex, chunkStore, topK)));

        // 4. Reranker
        stages.add(new RerankingStage(new SimpleReranker(15, 5.0, 3.0)));

        // 5. Answer
        stages.add(new AnswerStage(new TemplateAnswerAgent()));

        return stages;
    }

    public Answer run(String question) {
        RagContext context = new RagContext(question);
        pipeline.run(context);
        return context.getAnswer();
    }

    private String resolvePath(String path) {
        if (path == null || path.isEmpty()) return null;
        File p = new File(path);
        if (p.isAbsolute()) return path;
        File cfgFile = new File(configPath);
        File baseDir = cfgFile.getParentFile();
        if (baseDir == null) return path;
        return new File(baseDir, path).getPath();
    }
}