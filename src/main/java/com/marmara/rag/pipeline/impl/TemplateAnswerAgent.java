package com.marmara.rag.pipeline.impl;

import com.marmara.rag.core.RagContext;
import com.marmara.rag.model.Answer;
import com.marmara.rag.model.Hit;
import com.marmara.rag.pipeline.interfaces.IAnswerAgent;

import java.util.ArrayList;
import java.util.List;

public class TemplateAnswerAgent implements IAnswerAgent {

    @Override
    public void answer(RagContext context) {

        List<Hit> reranked = context.getRankedHits();
        if (reranked == null || reranked.isEmpty()) {
            context.setAnswer(new Answer("No relevant information found.", List.of()));
            System.out.println("[ANSWER] No hits → fallback answer returned.");
            return;
        }

        // Top-1 hit:
        Hit top = reranked.get(0);

        String chunkText = top.getChunk().getText();
        List<String> queryTerms = context.getQueryTerms();

        // Select the best sentence deterministically
        String bestSentence = pickBestSentence(chunkText, queryTerms);

        // Build citation
        String citation = top.getChunk().getDocId()
                + ":" + top.getChunk().getChunkId()
                + ":" + top.getChunk().getStartOffset()
                + "-" + top.getChunk().getEndOffset();

        // Construct final answer text
        String finalText = "Your answer: " + bestSentence + "\n"
                + "See: " + citation;

        // Set answer to context
        context.setAnswer(new Answer(finalText, List.of(citation)));

        System.out.println("[ANSWER] Completed. Final answer generated.");
    }

    // ------------------------------------------------------------
    // HELPER — BEST SENTENCE SELECTION
    // ------------------------------------------------------------
    private String pickBestSentence(String text, List<String> terms) {

        // Basic sentence split
        String[] sentences = text.split("[.!?]");

        String best = sentences[0].trim();
        int bestScore = 0;

        for (String s : sentences) {
            String sentence = s.trim();
            int score = 0;

            for (String term : terms) {
                if (sentence.toLowerCase().contains(term.toLowerCase())) {
                    score++;
                }
            }

            if (score > bestScore) {
                bestScore = score;
                best = sentence;
            }
        }

        return best;
    }
}
