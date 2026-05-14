#ifndef DISCORD_WEBHOOK_H
#define DISCORD_WEBHOOK_H

// ============================================
// Discord Webhook Telemetry — HTTP POST wrapper
// ============================================

class DiscordWebhook {
public:
  // Connect ESP32 to Wi-Fi. Return true if connected.
  static bool connectWiFi();

  // Send plain text message to Discord webhook. Return true if HTTP success.
  static bool sendMessage(const char* content);

  // Send boot/start telemetry. Return true if HTTP success.
  static bool sendBoot(const char* mode, int processCount);

  // Send process completion telemetry. Return true if HTTP success.
  static bool sendProcessDone(const char* processName, int ct, int tat, int wt, int quantum);

  // Send final scheduler summary. Return true if HTTP success.
  static bool sendSummary(float awt, float att, int totalTime, int contextSwitches, int rounds, const char* mode);

  // Check Wi-Fi connection status.
  static bool isConnected();
};

#endif // DISCORD_WEBHOOK_H
