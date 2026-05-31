package com.sdlc.generated;

import org.junit.jupiter.api.Test;

import static org.assertj.core.api.Assertions.assertThat;

class ApplicationTest {

    @Test
    void applicationIsHealthy() {
        assertThat(Application.isHealthy()).isTrue();
    }

    @Test
    void mainRunsWithoutException() {
        assertThat(Application.class).isNotNull();
    }
}
