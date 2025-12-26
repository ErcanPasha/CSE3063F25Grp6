package com.marmara.rag.core;

import com.marmara.rag.model.Answer;
import com.marmara.rag.model.Hit;
import com.marmara.rag.model.Intent;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * RAG pipeline boyunca veriyi taşıyan data bus sınıfı,
 * her pipeline adımı bu nesneyi okur ve/veya günceller.
 */
public class RagContext {

    // 1. Başlangıç verisi
    private final String question;

    // 2. IntentDetector tarafından doldurulur
    private Intent intent;

    // 3. QueryWriter tarafından doldurulur
    private List<String> queryTerms;

    // 4. Retriever tarafından doldurulur
    private List<Hit> retrievedHits;

    // 5. Reranker tarafından doldurulur
    private List<Hit> rankedHits;

    // 6. AnswerAgent tarafından doldurulur
    private Answer answer;

    /**
     * Pipeline'ı başlatmak için kullanılır.
     * @param question Kullanıcının orijinal sorusu.
     */
    public RagContext(String question) {

        this.question = question;
    }

    // --- Tüm alanlar için Getters ve Setters ---
    // (question hariç, o final)

    public String getQuestion() {
        return question;
    }

    public Intent getIntent() {
        return intent;
    }
    public void setIntent(Intent intent) {
        this.intent = intent;
    }

    public List<String> getQueryTerms() {
        return queryTerms;
    }
    public void setQueryTerms(List<String> queryTerms) {
        this.queryTerms = queryTerms;
    }

    public List<Hit> getRetrievedHits() {
        return retrievedHits;
    }
    public void setRetrievedHits(List<Hit> retrievedHits) {
        this.retrievedHits = retrievedHits;
    }

    public List<Hit> getRankedHits() {
        return rankedHits;
    }
    public void setRankedHits(List<Hit> rankedHits) {
        this.rankedHits = rankedHits;
    }

    public Answer getAnswer() {return answer;}
    public void setAnswer(Answer answer) {
        this.answer = answer;
    }

    public Map<String, Object> snapshot() {
        Map<String, Object> map = new LinkedHashMap<>();
        map.put("question", question);
        map.put("intent", intent);
        map.put("queryTerms", queryTerms);
        map.put("termCount", queryTerms != null ? queryTerms.size() : 0);
        map.put("retrievedHits", retrievedHits);
        map.put("retrievedHitCount", retrievedHits != null ? retrievedHits.size() : 0);
        map.put("rankedHits", rankedHits);
        map.put("rankedHitCount", rankedHits != null ? rankedHits.size() : 0);
        return map;
    }
}