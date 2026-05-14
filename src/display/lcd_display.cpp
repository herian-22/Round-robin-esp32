#include "lcd_display.h"
#include "config.h"
#include "logger.h"
#include <LiquidCrystal_I2C.h>

// ============================================
// LCD Display — Implementasi LiquidCrystal_I2C wrapper
// ============================================

static LiquidCrystal_I2C lcd(LCD_ADDR, LCD_COLS, LCD_ROWS);

void LCDDisplay::init() {
  lcd.init();
  lcd.backlight();
  LOG_I("LCD: Initialized (addr=0x%02X, %dx%d)", LCD_ADDR, LCD_COLS, LCD_ROWS);
}

void LCDDisplay::showBooting() {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("AORR-IoT v1.0");
  lcd.setCursor(0, 1);
  lcd.print("Booting...");
}

void LCDDisplay::showProcess(const char* name, int quantum, int remaining,
                              int burst, bool isTinyML) {
  lcd.clear();

  // Line 1: "[name] Q=X"
  char line1[17];
  snprintf(line1, sizeof(line1), "%-4s Q=%d", name, quantum);
  lcd.setCursor(0, 0);
  lcd.print(line1);

  // Line 2: "Rem=Y/Z [ML|FRM]"
  char line2[17];
  snprintf(line2, sizeof(line2), "Rem=%d/%d %s", remaining, burst,
           isTinyML ? "ML" : "FRM");
  lcd.setCursor(0, 1);
  lcd.print(line2);
}

void LCDDisplay::showFinished(const char* name, int ct, int tat, int wt) {
  lcd.clear();

  // Line 1: "Done: [name]"
  char line1[17];
  snprintf(line1, sizeof(line1), "Done: %s", name);
  lcd.setCursor(0, 0);
  lcd.print(line1);

  // Line 2: "CT=X WT=Y"
  char line2[17];
  snprintf(line2, sizeof(line2), "CT=%d WT=%d", ct, wt);
  lcd.setCursor(0, 1);
  lcd.print(line2);
}

void LCDDisplay::showMetrics(float awt, float att) {
  lcd.clear();

  // Line 1: "AWT=XX.XX ms"
  char line1[17];
  snprintf(line1, sizeof(line1), "AWT=%.2f ms", awt);
  lcd.setCursor(0, 0);
  lcd.print(line1);

  // Line 2: "ATT=XX.XX ms"
  char line2[17];
  snprintf(line2, sizeof(line2), "ATT=%.2f ms", att);
  lcd.setCursor(0, 1);
  lcd.print(line2);
}

void LCDDisplay::showConnecting(const char* status) {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("AORR-IoT");
  lcd.setCursor(0, 1);
  lcd.print(status);
}

void LCDDisplay::clear() {
  lcd.clear();
}
