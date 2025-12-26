package com.marmara.rag.trace;

public interface ITraceSink {
    void publish(TraceEvent event);
}
