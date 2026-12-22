package com.example;

public class MessageValidator {
    public boolean isValid(String messageId, String msgText) {
        return messageId != null && !messageId.isBlank()
                && msgText != null && !msgText.isBlank();
    }
}