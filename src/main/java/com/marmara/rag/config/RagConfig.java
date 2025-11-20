package com.marmara.rag.config;

public class RagConfig {
    public String intentDetectorType;
    public String queryWriterType;
    public String retrieverType;
    public String rerankerType;
    public String answerAgentType;

    public String keywordIndexPath;

    public int topK = 10; // retriever default
}
