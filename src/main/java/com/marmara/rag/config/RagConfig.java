package com.marmara.rag.config;

import com.fasterxml.jackson.annotation.JsonIgnoreProperties;

@JsonIgnoreProperties(ignoreUnknown = true)
public class RagConfig {

    public IntentDetectorConfig intentDetector;
    public QueryWriterConfig queryWriter;
    public RetrieverConfig retriever;
    public RerankerConfig reranker;
    public AnswerAgentConfig answerAgent;

    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class IntentDetectorConfig {
        public String type;
        public String rulesFile;
    }

    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class QueryWriterConfig {
        public String type;
        public String stopwords;
        public String boosters;
        public int maxTerms = 10;
    }

    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class RetrieverConfig {
        public String type;
        public String indexPath;
        public String chunkStorePath;
        public int topK = 10;
    }

    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class RerankerConfig {
        public String type;
        public int window = 15;
    }

    @JsonIgnoreProperties(ignoreUnknown = true)
    public static class AnswerAgentConfig {
        public String type;
        public String templatePath;
    }
}
