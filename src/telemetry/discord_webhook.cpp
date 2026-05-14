#include "discord_webhook.h"
#include "config.h"
#include "logger.h"
#include <WiFi.h>
#include <HTTPClient.h>

// ============================================
// Discord Webhook Telemetry — Implementasi
//
// Mengirim data scheduler ke Discord via HTTP POST.
// Jika Wi-Fi atau webhook gagal, scheduler tetap jalan.
// ============================================

bool DiscordWebhook::connectWiFi() {
  LOG_I("WiFi: Connecting to %s ...", WIFI_SSID);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  int retries = 0;
  while (WiFi.status() != WL_CONNECTED) {
    delay(500);
    retries++;
    if (retries % 10 == 0) {
      LOG_W("WiFi: Still connecting... (%d attempts)", retries);
    }
    if (retries > 40) {  // 20 detik timeout
      LOG_E("WiFi: Failed to connect after 20s. Telemetry disabled.");
      return false;
    }
  }

  LOG_I("WiFi: Connected! IP=%s", WiFi.localIP().toString().c_str());
  return true;
}

bool DiscordWebhook::isConnected() {
  return WiFi.status() == WL_CONNECTED;
}

bool DiscordWebhook::sendMessage(const char* content) {
  if (!isConnected()) {
    LOG_W("Discord: WiFi disconnected, skip send.");
    return false;
  }

#if !ENABLE_DISCORD_WEBHOOK
  LOG_D("Discord: Webhook disabled in config.");
  return false;
#endif

  HTTPClient http;
  http.begin(DISCORD_WEBHOOK_URL);
  http.addHeader("Content-Type", "application/json");
  http.setTimeout(HTTP_TIMEOUT_MS);

  // Build JSON payload: {"content":"..."}
  String payload = "{\"content\":\"";
  payload += content;
  payload += "\"}";

  int httpCode = http.POST(payload);
  http.end();

  if (httpCode == 200 || httpCode == 204) {
    LOG_D("Discord: Message sent (HTTP %d)", httpCode);
    return true;
  } else {
    LOG_E("Discord: Failed (HTTP %d)", httpCode);
    return false;
  }
}

bool DiscordWebhook::sendBoot(const char* mode, int processCount) {
  char buf[256];
  snprintf(buf, sizeof(buf),
    "🚀 **AORR Scheduler Started**\\n"
    "Mode: %s\\n"
    "Processes: %d (P1-P10 baseline)\\n"
    "Platform: ESP32 Wokwi",
    mode, processCount);
  return sendMessage(buf);
}

bool DiscordWebhook::sendProcessDone(const char* processName, int ct, int tat, int wt, int quantum) {
  char buf[256];
  snprintf(buf, sizeof(buf),
    "✅ **%s DONE**\\n"
    "CT: %d ms | TAT: %d ms | WT: %d ms\\n"
    "Quantum: %d ms",
    processName, ct, tat, wt, quantum);
  return sendMessage(buf);
}

bool DiscordWebhook::sendSummary(float awt, float att, int totalTime, int contextSwitches, int rounds, const char* mode) {
  // Format float manual untuk ESP32 snprintf compatibility
  int awtInt = (int)(awt * 100);
  int attInt = (int)(att * 100);

  char buf[512];
  snprintf(buf, sizeof(buf),
    "📊 **AORR Scheduler Summary**\\n"
    "━━━━━━━━━━━━━━━━━━━━━\\n"
    "Mode: %s\\n"
    "AWT: %d.%02d ms\\n"
    "ATT: %d.%02d ms\\n"
    "Total Time: %d ms\\n"
    "Context Switches: %d\\n"
    "Rounds: %d",
    mode,
    awtInt / 100, awtInt % 100,
    attInt / 100, attInt % 100,
    totalTime, contextSwitches, rounds);
  return sendMessage(buf);
}
