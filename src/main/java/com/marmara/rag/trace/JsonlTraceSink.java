package com.marmara.rag.trace;

import com.fasterxml.jackson.databind.ObjectMapper;

import java.io.BufferedWriter;
import java.io.FileWriter;

public class JsonlTraceSink implements ITraceSink {

    private final BufferedWriter writer;
    private static final ObjectMapper mapper = new ObjectMapper();

    public JsonlTraceSink(String path) {
        try {
            this.writer = new BufferedWriter(new FileWriter(path, true));
        } catch (Exception e) {
            throw new RuntimeException("Could not open trace file: " + path, e);
        }
    }

    @Override
    public void publish(TraceEvent event) {
        try {
            String json = mapper.writeValueAsString(event);
            writer.write(json);
            writer.newLine();
            writer.flush();
        } catch (Exception e) {
            // Trace hatası yüzünden pipeline çökmesin.
        }
    }
}
