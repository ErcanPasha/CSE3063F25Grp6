package com.marmara.rag.config;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.fasterxml.jackson.dataformat.yaml.YAMLFactory;

import java.io.File;

public class ConfigLoader {

    private static final ObjectMapper mapper = new ObjectMapper(new YAMLFactory());

    public static RagConfig load(String path) {
        try {
            return mapper.readValue(new File(path), RagConfig.class);
        } catch (Exception e) {
            throw new RuntimeException("Config dosyası yüklenemedi: " + path, e);
        }
    }
}
