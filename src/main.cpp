#include <Arduino.h>
#include "config.h"
#include "logger.h"
#include "scheduler.h"
#include "metrics.h"
#include "quantum_predictor.h"
#include "lcd_display.h"
#include "discord_webhook.h"

// ============================================
// AORR — Adaptive Optimized Round Robin
// Telemetry: Serial JSON + Discord Webhook
// ============================================

// --- Helper: Emit JSON event ke serial ---
// Format: @JSON:{...}\n
static void emitJSON(const char* json) {
  Serial.print("@JSON:");
  Serial.println(json);
}

void setup() {
  Serial.begin(115200);
  delay(1000);

  LOG_I("========================================");
  LOG_I("  AORR v1.0 - Adaptive Optimized");
  LOG_I("  Round Robin Scheduler (ESP32)");
  LOG_I("========================================");

  // --- Init LCD ---
  LCDDisplay::init();
  LCDDisplay::showBooting();
  delay(1000);

  // --- Init TinyML Predictor ---
  LOG_I("Init TinyML Quantum Predictor...");
  QuantumPredictor::init();
  delay(500);

  // --- Connect Wi-Fi & Discord ---
  bool telemetryEnabled = DiscordWebhook::connectWiFi();
  if (telemetryEnabled) {
    LOG_I("Discord telemetry: ENABLED");
  } else {
    LOG_W("Discord telemetry: DISABLED (WiFi failed)");
  }

  // --- Inisialisasi proses baseline P1-P10 ---
  std::vector<Process> pList = initBaselineProcesses();
  int currentTime = 0;
  int contextSwitchCount = 0;
  bool useTinyML = USE_TINYML;
  const char* modeStr = useTinyML ? "TinyML" : "Formula";

  LOG_I("Mode: %s", modeStr);
  LOG_I("Proses: %d (P1-P10 baseline)", pList.size());

  // --- Discord: BOOT message ---
  if (telemetryEnabled) {
    DiscordWebhook::sendBoot(modeStr, pList.size());
    delay(1000);  // Rate limit buffer
  }

  // --- JSON: INIT event ---
  {
    char buf[512];
    int pos = snprintf(buf, sizeof(buf), "{\"event\":\"INIT\",\"mode\":\"%s\",\"processes\":[", modeStr);
    for (size_t i = 0; i < pList.size(); i++) {
      pos += snprintf(buf + pos, sizeof(buf) - pos,
                      "%s{\"name\":\"%s\",\"burst\":%d,\"arrival\":%d}",
                      i > 0 ? "," : "", pList[i].name.c_str(),
                      pList[i].burstTime, pList[i].arrivalTime);
    }
    snprintf(buf + pos, sizeof(buf) - pos, "]}");
    emitJSON(buf);
  }

  // --- Print header tabel proses ---
  LOG_I("=== Daftar Proses ===");
  LOG_I("%-6s %-8s %-8s", "Proses", "Arrival", "Burst");
  for (const auto& p : pList) {
    LOG_I("%-6s %-8d %-8d", p.name.c_str(), p.arrivalTime, p.burstTime);
  }

  // --- Jalankan AORR Scheduler ---
  LOG_I("=== AORR Scheduler Running ===");

  int roundNumber = 0;
  int lastQuantum = 0;

  while (hasUnfinishedProcess(pList)) {
    int quantum = calculateQuantum(pList, useTinyML);
    if (quantum == 0) break;

    int completionBonus = (int)sqrt((double)quantum);
    roundNumber++;
    lastQuantum = quantum;

    LOG_D("[Round %d] Q=%d, Bonus=%d, Time=%d", roundNumber, quantum, completionBonus, currentTime);

    // --- JSON: ROUND event ---
    {
      char buf[200];
      snprintf(buf, sizeof(buf),
               "{\"event\":\"ROUND\",\"round\":%d,\"quantum\":%d,\"bonus\":%d,\"time\":%d}",
               roundNumber, quantum, completionBonus, currentTime);
      emitJSON(buf);
    }

    for (size_t i = 0; i < pList.size(); i++) {
      Process& p = pList[i];
      if (p.remainingTime <= 0 || p.arrivalTime > currentTime) continue;

      int execTime = quantum + completionBonus;
      if (execTime > p.remainingTime) execTime = p.remainingTime;

      // LCD update
      LCDDisplay::showProcess(p.name.c_str(), quantum, p.remainingTime,
                               p.burstTime, useTinyML);

      // Eksekusi
      int startExec = currentTime;
      p.remainingTime -= execTime;
      currentTime += execTime;
      contextSwitchCount++;

      LOG_D("  %s: exec=%d (t=%d->%d), rem=%d",
            p.name.c_str(), execTime, startExec, currentTime, p.remainingTime);

      // --- JSON: EXEC event ---
      {
        char buf[256];
        snprintf(buf, sizeof(buf),
                 "{\"event\":\"EXEC\",\"name\":\"%s\",\"exec\":%d,\"start\":%d,\"end\":%d,\"remaining\":%d,\"burst\":%d,\"round\":%d}",
                 p.name.c_str(), execTime, startExec, currentTime, p.remainingTime, p.burstTime, roundNumber);
        emitJSON(buf);
      }

      // Proses selesai?
      if (p.remainingTime <= 0) {
        p.completionTime = currentTime;
        p.turnaroundTime = p.completionTime - p.arrivalTime;
        p.waitingTime = p.turnaroundTime - p.burstTime;

        LOG_I(">> %s DONE: CT=%d, TAT=%d, WT=%d",
              p.name.c_str(), p.completionTime, p.turnaroundTime, p.waitingTime);

        // --- JSON: DONE event ---
        {
          char buf[256];
          snprintf(buf, sizeof(buf),
                   "{\"event\":\"DONE\",\"name\":\"%s\",\"ct\":%d,\"tat\":%d,\"wt\":%d}",
                   p.name.c_str(), p.completionTime, p.turnaroundTime, p.waitingTime);
          emitJSON(buf);
        }

        // --- Discord: Process DONE ---
        if (telemetryEnabled) {
          DiscordWebhook::sendProcessDone(p.name.c_str(), p.completionTime,
                                           p.turnaroundTime, p.waitingTime, quantum);
          delay(1100);  // Discord rate limit: ~1 msg/sec
        }

        LCDDisplay::showFinished(p.name.c_str(), p.completionTime,
                                  p.turnaroundTime, p.waitingTime);
        delay(300);
      }
      delay(50);
    }
  }

  // --- Hasil Akhir ---
  LOG_I("=========================================");
  LOG_I("           HASIL AKHIR SCHEDULING");
  LOG_I("=========================================");
  LOG_I("%-6s %-4s %-4s %-5s %-5s %-5s", "Proses", "AT", "BT", "CT", "TAT", "WT");

  float totalWT = 0, totalTAT = 0;
  int n = pList.size();

  for (const auto& p : pList) {
    totalWT += p.waitingTime;
    totalTAT += p.turnaroundTime;
    LOG_I("%-6s %-4d %-4d %-5d %-5d %-5d",
          p.name.c_str(), p.arrivalTime, p.burstTime,
          p.completionTime, p.turnaroundTime, p.waitingTime);
  }

  float awt = totalWT / n;
  float att = totalTAT / n;

  LOG_I("-----------------------------------------");
  LOG_I("AWT  = %.2f ms", awt);
  LOG_I("ATT  = %.2f ms", att);
  LOG_I("Total Time      = %d ms", currentTime);
  LOG_I("Context Switches = %d", contextSwitchCount);
  LOG_I("=========================================");

  // --- JSON: SUMMARY event ---
  {
    char buf[256];
    int awtInt = (int)(awt * 100);
    int attInt = (int)(att * 100);
    snprintf(buf, sizeof(buf),
             "{\"event\":\"SUMMARY\",\"awt\":%d.%02d,\"att\":%d.%02d,\"total_time\":%d,\"context_switches\":%d,\"rounds\":%d}",
             awtInt / 100, awtInt % 100, attInt / 100, attInt % 100,
             currentTime, contextSwitchCount, roundNumber);
    emitJSON(buf);
  }

  // --- Discord: Summary ---
  if (telemetryEnabled) {
    delay(1100);
    DiscordWebhook::sendSummary(awt, att, currentTime, contextSwitchCount, roundNumber, modeStr);
  }

  // LCD summary
  LCDDisplay::showMetrics(awt, att);

  LOG_I("Scheduler selesai. Idle.");
}

void loop() {
  delay(10000);
}
