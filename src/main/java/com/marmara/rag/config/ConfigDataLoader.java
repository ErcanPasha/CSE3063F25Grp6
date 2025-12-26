package com.marmara.rag.config;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.marmara.rag.model.Intent;

import java.io.File;
import java.util.*;

public class ConfigDataLoader {

    // Tek bir ObjectMapper tüm JSON işlerimiz için yeterli
    private static final ObjectMapper mapper = new ObjectMapper();

    /**
     * intent_keywords.JSON -> Map<Intent, Set<String>>
     * {
     *   "intent_keywords": {
     *     "Registration": ["registration", "enrollment", ...],
     *     "StaffLookup": ["staff", "advisor", ...],
     *     ...
     *   }
     * }
     */
    public static Map<Intent, Set<String>> loadIntentRules(String path) {
        Map<Intent, Set<String>> result = new EnumMap<>(Intent.class);

        if (path == null || path.isEmpty()) {
            return result;
        }

        try {
            JsonNode root = mapper.readTree(new File(path));
            JsonNode intentsNode = root.get("intent_keywords");
            if (intentsNode != null && intentsNode.isObject()) {
                Iterator<Map.Entry<String, JsonNode>> fields = intentsNode.fields();
                while (fields.hasNext()) {
                    Map.Entry<String, JsonNode> field = fields.next();
                    String intentName = field.getKey();
                    Intent intent;
                    try {
                        intent = Intent.valueOf(intentName);
                    } catch (IllegalArgumentException ex) {
                        // Config'te Intent enum'da olmayan bir key varsa, sessizce skip edelim
                        continue;
                    }

                    Set<String> keywords = new LinkedHashSet<>();
                    JsonNode keywordsArray = field.getValue();
                    if (keywordsArray != null && keywordsArray.isArray()) {
                        for (JsonNode kwNode : keywordsArray) {
                            if (kwNode.isTextual()) {
                                keywords.add(kwNode.asText().toLowerCase(Locale.ROOT));
                            }
                        }
                    }
                    result.put(intent, keywords);
                }
            }
            return result;
        } catch (Exception e) {
            throw new RuntimeException("Intent rules JSON okunamadı: " + path, e);
        }
    }

    /**
     * stopwords.JSON -> Set<String>
     * {
     *   "stopwords": ["the", "is", "are", ...]
     * }
     */
    public static Set<String> loadStopwords(String path) {
        Set<String> result = new LinkedHashSet<>();

        if (path == null || path.isEmpty()) {
            return result;
        }

        try {
            JsonNode root = mapper.readTree(new File(path));
            JsonNode arr = root.get("stopwords");
            if (arr != null && arr.isArray()) {
                for (JsonNode node : arr) {
                    if (node.isTextual()) {
                        result.add(node.asText().toLowerCase(Locale.ROOT));
                    }
                }
            }
            return result;
        } catch (Exception e) {
            throw new RuntimeException("Stopwords JSON okunamadı: " + path, e);
        }
    }

    /**
     * boosters.JSON -> Map<Intent, Set<String>>
     * {
     *   "boosters": {
     *     "Registration": ["course", "enroll", ...],
     *     "StaffLookup": ["staff", "advisor", ...],
     *     ...
     *   }
     * }
     */
    public static Map<Intent, Set<String>> loadBoosters(String path) {
        Map<Intent, Set<String>> result = new EnumMap<>(Intent.class);

        if (path == null || path.isEmpty()) {
            return result;
        }

        try {
            JsonNode root = mapper.readTree(new File(path));
            JsonNode boostersNode = root.get("boosters");
            if (boostersNode != null && boostersNode.isObject()) {
                Iterator<Map.Entry<String, JsonNode>> fields = boostersNode.fields();
                while (fields.hasNext()) {
                    Map.Entry<String, JsonNode> field = fields.next();
                    String intentName = field.getKey();
                    Intent intent;
                    try {
                        intent = Intent.valueOf(intentName);
                    } catch (IllegalArgumentException ex) {
                        // Enum'da olmayan key'leri yok say
                        continue;
                    }

                    Set<String> boosters = new LinkedHashSet<>();
                    JsonNode boostersArray = field.getValue();
                    if (boostersArray != null && boostersArray.isArray()) {
                        for (JsonNode termNode : boostersArray) {
                            if (termNode.isTextual()) {
                                boosters.add(termNode.asText().toLowerCase(Locale.ROOT));
                            }
                        }
                    }
                    result.put(intent, boosters);
                }
            }
            return result;
        } catch (Exception e) {
            throw new RuntimeException("Boosters JSON okunamadı: " + path, e);
        }
    }
}
