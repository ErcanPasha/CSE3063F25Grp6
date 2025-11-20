package com.marmara.rag.main;

import java.util.Scanner;

public class CliDriver {
    public static void main(String[] args) {
        System.out.println("=== CSE3063 F25 Group 6 - RAG CLI ===");
        System.out.println("JDK version: " + System.getProperty("java.version"));

        if (args.length > 0) {
            String question = String.join(" ", args);
            handleSingleQuestion(question);
            return;
        }

        try (Scanner scanner = new Scanner(System.in)) {
            while (true) {
                System.out.print("Soru: ");
                String question = scanner.nextLine();

                if (question == null) {
                    break;
                }

                question = question.trim();
                if (question.isEmpty()) {
                    continue;
                }

                if ("exit".equalsIgnoreCase(question)) {
                    System.out.println("Cikiliyor...");
                    break;
                }

                handleSingleQuestion(question);
            }
        }
    }


    private static void handleSingleQuestion(String question) {
        System.out.println("[DEBUG] Alinan soru: " + question);

        // TODO: Burada ileride RagOrchestrator'i cagrilacak.
        // RagOrchestrator orchestrator = ...;
        // Answer answer = orchestrator.run(question);
        // System.out.println("Cevap: " + answer.getText());

        // Placeholder:
        System.out.println("Simdilik sadece soru aliyorum, pipeline henuz baglanmadi.");
        System.out.println();
    }
}
