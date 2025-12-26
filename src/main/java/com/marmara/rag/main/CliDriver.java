package com.marmara.rag.main;

import com.marmara.rag.model.Answer;
import com.marmara.rag.orchestrator.RagOrchestrator;

import java.util.Arrays;
import java.util.Scanner;

public class CliDriver {

    public static void main(String[] args) {

        // Argüman kontrolü
        if (args.length < 2 || !args[0].equals("--config")) {
            System.out.println("Usage:");
            System.out.println("  java -jar CSE3063F25Grp6-1.0.0-jar-with-dependencies.jar --config config.yaml \"your question\"");
            System.out.println();
            System.out.println("Or without question:");
            System.out.println("  java -jar CSE3063F25Grp6-1.0.0-jar-with-dependencies.jar --config config.yaml");
            return;
        }

        String configPath = args[1];

        // Orchestrator'ı config path ile oluştur
        RagOrchestrator orchestrator = new RagOrchestrator(configPath);

        // Eğer komut satırında soru da varsa tek seferlik çalıştır
        String question = null;
        if (args.length > 2) {
            question = String.join(" ", Arrays.copyOfRange(args, 2, args.length));
        }

        System.out.println("=== CSE3063 F25 Group 6 - RAG CLI ===");
        System.out.println("Config: " + configPath);
        System.out.println("Cikmak icin 'exit' yaz.\n");

        if (question != null) {
            handleSingleQuestion(orchestrator, question);
            return;
        }

        // Interaktif mod
        try (Scanner scanner = new Scanner(System.in)) {
            while (true) {
                System.out.print("Soru: ");
                String q = scanner.nextLine();

                if (q == null) break;
                q = q.trim();

                if (q.isEmpty()) continue;
                if ("exit".equalsIgnoreCase(q)) {
                    System.out.println("Cikiliyor...");
                    break;
                }

                handleSingleQuestion(orchestrator, q);
            }
        }
    }

    private static void handleSingleQuestion(RagOrchestrator orchestrator, String question) {
        System.out.println("[DEBUG] Alinan soru: " + question);

        Answer answer = orchestrator.run(question);

        if (answer == null) {
            System.out.println("(Pipeline calisti ama henuz Answer uretilmiyor ya da AnswerStage bagli degil.)");
        } else {
            System.out.println("Cevap: " + answer.toString());
        }

        System.out.println();
    }
}
