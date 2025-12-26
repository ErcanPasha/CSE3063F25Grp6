package com.marmara.rag.trace;

import java.util.ArrayList;
import java.util.List;

public class TraceBus {

    private final List<ITraceSink> sinks = new ArrayList<>();

    public void addSink(ITraceSink sink) {
        sinks.add(sink);
    }

    public void publish(TraceEvent event) {
        for (ITraceSink sink : sinks) {
            sink.publish(event);
        }
    }
}
