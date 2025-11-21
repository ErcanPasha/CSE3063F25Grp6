package com.marmara.rag.pipeline.impl;
import com.marmara.rag.model.Intent;
import com.marmara.rag.pipeline.interfaces.IQueryWriter;
import java.util.*;

public class HeuristicQueryWriter implements IQueryWriter {

    private final Set<String> stopwords;
    private final Map<Intent, Set<String>> intentBoosters;
    //maxTerm number
    private int maxTerms; 

    public HeuristicQueryWriter(Set<String> stopwords, Map<Intent, Set<String>> intentBoosters, int maxTerm) {

    	this.stopwords = (stopwords != null) 
    			? new HashSet<>(stopwords) 
    			: new HashSet<>();

        this.intentBoosters = (intentBoosters != null)
                ? intentBoosters
                : new HashMap<>();
        
        this.maxTerms = maxTerm;
    }

    @Override
    public List<String> write(String question, Intent intent) {

        List<String> result = new ArrayList<>();
        Set<String> unique = new LinkedHashSet<>();
        
        // add intent boosters
        if (intent != null && intentBoosters.containsKey(intent)) {
            unique.addAll(intentBoosters.get(intent));
        }
        
        // tokenize
        String[] tokens = question.toLowerCase().split("\\W+");

        for (String token : tokens) {
            token = token.trim();

            if (token.length() <= 1 || stopwords.contains(token))
                continue;

            // optional basic stemming
            token = simpleStem(token);
            unique.add(token);
        }

        // keep top N
        int count = 0;
        for (String term : unique) {
            if (count >= maxTerms) break;
            result.add(term);
            count++;
        }

        return result;
    }
 
    //Simples the word
    private String simpleStem(String token) {
        if (token.endsWith("ing") && token.length() > 4)
            return token.substring(0, token.length() - 3);

        if (token.endsWith("ed") && token.length() > 3)
            return token.substring(0, token.length() - 2);

        if (token.endsWith("s") && token.length() > 2)
            return token.substring(0, token.length() - 1);

        return token;
    }
}
