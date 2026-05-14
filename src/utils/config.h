#ifndef CONFIG_H
#define CONFIG_H

// ============================================
// AORR-IoT Global Configuration
// Semua konstanta global didefinisikan di sini.
// JANGAN mendefinisikan konstanta di file .cpp lain.
// ============================================

// --- Quantum Scheduler ---
#define MIN_QUANTUM       2      // ms, batas bawah quantum
#define MAX_QUANTUM       8      // ms, batas atas quantum

// --- Wi-Fi ---
#define WIFI_SSID         "Wokwi-GUEST"   // SSID khusus Wokwi simulator
#define WIFI_PASSWORD     ""               // Wokwi tidak butuh password

// --- Discord Webhook Telemetry ---
#ifndef ENABLE_DISCORD_WEBHOOK
#define ENABLE_DISCORD_WEBHOOK 0
#endif

#ifndef DISCORD_WEBHOOK_URL
#define DISCORD_WEBHOOK_URL ""
#endif

#define HTTP_TIMEOUT_MS    5000

// --- TinyML ---
#define TFLITE_ARENA_SIZE (8 * 1024)   // 8KB tensor arena, jangan naikkan > 16KB
#define USE_TINYML        true         // false = pakai formula baseline saja

// --- LCD I2C ---
#define LCD_ADDR          0x27
#define LCD_COLS          16
#define LCD_ROWS          2

// --- FreeRTOS Task Config ---
#define SCHEDULER_TASK_STACK   4096    // bytes
#define SCHEDULER_TASK_PRIO    2
#define MQTT_TASK_STACK        4096
#define MQTT_TASK_PRIO         1

#endif // CONFIG_H
