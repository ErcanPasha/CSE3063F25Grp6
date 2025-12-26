package com.marmara.rag.model;

import java.util.List;

public class Answer {

    private String text; // Final answer text
    private List<String> citations; // List of citation strings

    public Answer(String text, List<String> citations) {
        this.text = text;
        this.citations = citations;
    }

    // ----- Getters -----

    public String getText() {
        return text;
    }

    public List<String> getCitations() {
        return citations;
    }

    // ----- Setters (optional, depending on immutability preference) -----

    public void setText(String text) {
        this.text = text;
    }

    public void setCitations(List<String> citations) {
        this.citations = citations;
    }

    @Override
    public String toString() {
        return "Answer{text='" + text + "', citations=" + citations + "}";
    }
}
