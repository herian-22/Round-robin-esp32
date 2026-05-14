#ifndef LOGGER_H
#define LOGGER_H

#include <Arduino.h>

// ============================================
// Logging Macros
// Gunakan macro ini, JANGAN Serial.println() langsung.
// Format: [LEVEL] [timestamp_ms] message
// ============================================

#define LOG_I(fmt, ...) \
  Serial.printf("[INFO]  [%lu] " fmt "\n", millis(), ##__VA_ARGS__)

#define LOG_D(fmt, ...) \
  Serial.printf("[DEBUG] [%lu] " fmt "\n", millis(), ##__VA_ARGS__)

#define LOG_E(fmt, ...) \
  Serial.printf("[ERROR] [%lu] " fmt "\n", millis(), ##__VA_ARGS__)

#define LOG_W(fmt, ...) \
  Serial.printf("[WARN]  [%lu] " fmt "\n", millis(), ##__VA_ARGS__)

#endif // LOGGER_H
