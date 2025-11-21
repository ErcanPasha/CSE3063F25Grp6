package com.marmara.rag.pipeline.interfaces;
import com.marmara.rag.model.Intent;
import java.util.*;

public interface IQueryWriter {

    /**
     * Converts a user question into a list of query terms for retrieval.
     *
     * @param question The user input question.
     * @param intent   The detected intent of the question (can be used to apply
     *                 intent-specific term boosters or rules).
     * @return A list of search terms, typically filtered, normalized, and optionally
     *         stemmed.
     */
    List<String> write(String question, Intent intent);
}
