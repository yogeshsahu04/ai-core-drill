package com.example;

import org.junit.jupiter.api.Test;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class MessageValidatorTest {
    private final MessageValidator validator = new MessageValidator();

    @Test
    void acceptsNonBlankFields() {
        assertTrue(validator.isValid("m-1", "hello"));
    }

    @Test
    void rejectsBlankMessageText() {
        assertFalse(validator.isValid("m-1", "   "));
    }
}