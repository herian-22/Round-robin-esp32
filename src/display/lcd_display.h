#ifndef LCD_DISPLAY_H
#define LCD_DISPLAY_H

#include <Arduino.h>

// ============================================
// LCD Display — Interface wrapper untuk LiquidCrystal_I2C
//
// Menampilkan informasi scheduler pada LCD 16x2 I2C.
// Line 1: Info proses/status
// Line 2: Detail quantum/remaining/mode
// ============================================

class LCDDisplay {
public:
  // Inisialisasi LCD I2C (address dari config.h).
  static void init();

  // Tampilkan pesan booting.
  static void showBooting();

  // Tampilkan proses yang sedang dieksekusi.
  // Line 1: "[P_name] Q=X"
  // Line 2: "Rem=Y/Z [ML|FRM]"
  static void showProcess(const char* name, int quantum, int remaining,
                           int burst, bool isTinyML);

  // Tampilkan proses yang baru selesai.
  // Line 1: "Done: [P_name]"
  // Line 2: "CT=X TAT=Y WT=Z"
  static void showFinished(const char* name, int ct, int tat, int wt);

  // Tampilkan ringkasan metrik batch.
  // Line 1: "AWT=X.XX ms"
  // Line 2: "ATT=Y.YY ms"
  static void showMetrics(float awt, float att);

  // Tampilkan status koneksi WiFi/MQTT.
  static void showConnecting(const char* status);

  // Clear display.
  static void clear();
};

#endif // LCD_DISPLAY_H
