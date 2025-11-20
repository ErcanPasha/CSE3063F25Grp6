public interface IIntentDetector {
    /**
     * Detect the intent of the given question.
     *
     * @param question The user input question.
     * @return The detected Intent.
     */
    Intent detect(String question);
}
