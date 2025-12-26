package com.marmara.rag.pipeline.impl;

import com.marmara.rag.core.RagContext;
import com.marmara.rag.model.Hit;
import com.marmara.rag.pipeline.interfaces.IReranker;

import java.util.*;

public class SimpleReranker implements IReranker {

    // Recommended default iteration-1 parameters
    private int proximityRange = 15;
    private double proximityBonus = 5.0;
    private double titleBonus = 3.0;

    public SimpleReranker(int proximityRange, double proximityBonus, double titleBonus) {
        this.proximityRange = proximityRange;
        this.proximityBonus = proximityBonus;
        this.titleBonus = titleBonus;
    }

    @Override
    public void rerank(RagContext context) {

        List<Hit> hits = context.getRetrievedHits();
        if (hits == null || hits.isEmpty()) {
            System.out.println("[RERANK] No retrieved hits.");
            context.setRankedHits(Collections.emptyList());
            return;
        }

        List<String> terms = context.getQueryTerms();
        List<Hit> reranked = new ArrayList<>(hits);

        // -----------------------
        // Apply bonuses
        // -----------------------
        for (Hit h : reranked) {
            double score = h.getScore();

            if (hasProximity(h, terms)) {
                score += proximityBonus;
            }

            if (isTitleChunk(h, terms)) {
                score += titleBonus;
            }

            h.setScore(score);
        }

        // -----------------------
        // Deterministic Sorting
        // -----------------------
        reranked.sort((h1, h2) -> {
            int scoreCompare = Double.compare(h2.getScore(), h1.getScore());
            if (scoreCompare != 0)
                return scoreCompare;

            int docCompare = h1.getChunk().getDocId().compareTo(h2.getChunk().getDocId());
            if (docCompare != 0)
                return docCompare;

            return Integer.compare(h1.getChunk().getChunkId(), h2.getChunk().getChunkId());
        });

        context.setRankedHits(reranked);

        // -----------------------
        // Minimal output (Iteration-1)
        // -----------------------
        System.out.println("[RERANK] Completed. Hits before = " +
                hits.size() + ", after rerank = " + reranked.size());
    }

    // -------------------------------------------------
    // BONUS HELPERS
    // -------------------------------------------------

    private boolean hasProximity(Hit hit, List<String> terms) {
        // Need at least 2 terms for proximity
        if (terms.size() < 2)
            return false;

        String text = hit.getChunk().getText().toLowerCase();

        for (int i = 0; i < terms.size(); i++) {
            for (int j = i + 1; j < terms.size(); j++) {

                String t1 = terms.get(i).toLowerCase();
                String t2 = terms.get(j).toLowerCase();

                int p1 = text.indexOf(t1);
                int p2 = text.indexOf(t2);

                if (p1 == -1 || p2 == -1)
                    continue;

                if (Math.abs(p1 - p2) <= proximityRange)
                    return true;
            }
        }
        return false;
    }

    private boolean isTitleChunk(Hit hit, List<String> terms) {
        // Heuristic: chunkId = 0 → document header
        if (hit.getChunk().getChunkId() != 0)
            return false;

        String txt = hit.getChunk().getText().toLowerCase();
        for (String t : terms) {
            if (txt.contains(t.toLowerCase()))
                return true;
        }
        return false;
    }
}
