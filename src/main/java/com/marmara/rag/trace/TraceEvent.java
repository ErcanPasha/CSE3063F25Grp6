package com.marmara.rag.trace;

import java.util.Map;

public class TraceEvent {
    private final String stage;
    private final long timestamp;
    private final Map<String,Object> inputs;
    private Map<String,Object> outputs;
    private long durationMs;
    private String error;

    public TraceEvent(String stage, Map<String,Object> inputs) {
        this.stage = stage;
        this.inputs = inputs;
        this.timestamp = System.currentTimeMillis();
    }

    public void setOutputs(Map<String, Object> outputs) {
        this.outputs = outputs;
    }

    public void setDurationMs(long durationMs) {
        this.durationMs = durationMs;
    }

    public void setError(String error) {
        this.error = error;
    }

    // Getters – orchestrator/pipeline isterse kullanır
    public String getStage() { return stage; }
    public long getTimestamp() { return timestamp; }
    public Map<String, Object> getInputs() { return inputs; }
    public Map<String, Object> getOutputs() { return outputs; }
    public long getDurationMs() { return durationMs; }
    public String getError() { return error; }
}
