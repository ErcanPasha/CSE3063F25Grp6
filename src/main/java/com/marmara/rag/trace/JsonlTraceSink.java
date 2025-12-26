package com.marmara.rag.trace;

import com.fasterxml.jackson.databind.ObjectMapper;

import java.io.BufferedWriter;
import java.io.FileWriter;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

public class JsonlTraceSink implements ITraceSink {

    private final BufferedWriter writer;
    private static final ObjectMapper mapper = new ObjectMapper();

    public JsonlTraceSink(String path) {
        try {
            Path file = Paths.get(path);
            Path parent = file.getParent();

            if (parent != null && !Files.exists(parent)) {
                Files.createDirectories(parent);
            }
            if (!Files.exists(file)) {
                Files.createFile(file);
            }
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
