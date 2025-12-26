package com.marmara.rag.pipeline.impl;
import com.marmara.rag.model.Intent;
import com.marmara.rag.pipeline.interfaces.IIntentDetector;
import java.util.*;

public class RuleIntentDetector implements IIntentDetector{

    private final Map<Intent, Set<String>> keywords;

    
    public RuleIntentDetector(Map<Intent, Set<String>> keywords) {
        this.keywords = keywords;
    }
    
    @Override
    public Intent detect(String question) {
        String[] tokens = question.toLowerCase().split("\\W+");

        Map<Intent, Integer> scores = new HashMap<>();
        for (Intent i : keywords.keySet())
            scores.put(i, 0);

        for (String token : tokens) {
            for (Intent intent : keywords.keySet()) {
                if (keywords.get(intent).contains(token)) {
                    scores.put(intent, scores.get(intent) + 1);
                }
            }
        }


        Intent best = Intent.Unknown;
        int bestScore = 0;

        for (var e : scores.entrySet()) {
            if (e.getValue() > bestScore) {
                bestScore = e.getValue();
                best = e.getKey();
            }
        }

        return best;
    }
}
