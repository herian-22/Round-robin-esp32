# CLAUDE.md — ESP32 AORR-IoT Project

> Baca file ini sebelum melakukan Read/Grep apapun.
> Semua informasi arsitektur, konvensi, dan konteks proyek ada di sini.

---

## Identitas Proyek

**Nama:** AORR-IoT — Adaptive Optimized Round Robin dengan TinyML Quantum Predictor  
**Platform:** ESP32 DevKit V1 · Framework: Arduino via PlatformIO · Simulator: Wokwi  
**Bahasa utama:** C++17 (firmware) · Python 3.10+ (model training & plotting)  
**RTOS:** FreeRTOS (bawaan ESP32 Arduino framework)  
**Tujuan riset:** Scheduler CPU adaptif berbasis dynamic quantum dengan TinyML predictor,
telemetri performa via MQTT, divalidasi di Wokwi sebelum hardware nyata.

---

## Struktur Direktori (Ringkasan Cepat)

```
esp32/
├── src/
│   ├── main.cpp                  ← Entry point. Hanya setup() + loop() + FreeRTOS task launch.
│   ├── scheduler/
│   │   ├── scheduler.h / .cpp    ← INTI UTAMA. calculateQuantum(), runScheduler(), struct Process.
│   │   └── metrics.h             ← Struct SchedulerMetrics: AWT, ATT, context_switch_count.
│   ├── tinyml/
│   │   ├── quantum_predictor.h/.cpp  ← TFLite Micro inference. Input: float[4], Output: int quantum.
│   │   └── quantum_model.h       ← Model .tflite di-embed sebagai: const uint8_t g_model[].
│   ├── mqtt/
│   │   ├── mqtt_client.h/.cpp    ← PubSubClient wrapper. publishMetrics(), connect().
│   ├── display/
│   │   ├── lcd_display.h/.cpp    ← LiquidCrystal_I2C wrapper. showProcess(), showFinished().
│   └── utils/
│       ├── config.h              ← SEMUA konstanta global. Edit di sini, bukan di .cpp lain.
│       └── logger.h              ← Macro LOG_D(), LOG_I(), LOG_E() wrapping Serial.printf().
│
├── model_training/
│   ├── generate_training_data.py ← Hasilkan training_data.csv dari simulasi Python.
│   ├── train_quantum_model.py    ← Latih model, export ke quantum_model.tflite.
│   ├── convert_to_tflite.py      ← Konversi .tflite → quantum_model.h (C array).
│   └── plot_rr.py                ← Visualisasi Gantt chart (existing, jangan diubah tanpa izin).
│
├── test/
│   ├── test_scheduler.cpp        ← Unit test: calculateQuantum(), bonus logic.
│   ├── test_predictor.cpp        ← Unit test: akurasi TinyML vs formula baseline.
│   └── test_metrics.cpp          ← Unit test: CT, TAT, WT calculation.
│
├── wokwi.toml                    ← Konfigurasi Wokwi simulator (path firmware).
├── diagram.json                  ← Wiring ESP32 + LCD I2C untuk Wokwi.
├── platformio.ini                ← Build config. Jangan ubah board/framework.
└── docs/
    ├── laporan_round_robin.pdf   ← Laporan baseline (READ ONLY, referensi saja).
    └── PRD_Optimized_RoundRobin_ESP32.md  ← PRD lengkap proyek ini.
```

---

## File yang Paling Sering Diedit

Ketika ada task baru, Claude Code harus fokus membaca file-file ini terlebih dahulu dan **tidak perlu Grep seluruh proyek**:

Untuk task terkait **logika scheduler** → baca `src/scheduler/scheduler.h` dan `scheduler.cpp`.  
Untuk task terkait **TinyML / prediksi quantum** → baca `src/tinyml/quantum_predictor.h` dan `quantum_predictor.cpp`.  
Untuk task terkait **MQTT / komunikasi IoT** → baca `src/mqtt/mqtt_client.h` dan `mqtt_client.cpp`.  
Untuk task terkait **konstanta / konfigurasi** → baca `src/utils/config.h` saja, perubahan konstanta hanya di sini.  
Untuk task terkait **training model** → baca `model_training/train_quantum_model.py`.

---

## Konstanta Penting (dari `src/utils/config.h`)

```cpp
// Quantum scheduler
#define MIN_QUANTUM       2      // ms, batas bawah quantum
#define MAX_QUANTUM       8      // ms, batas atas quantum

// Wi-Fi & MQTT
#define WIFI_SSID         "Wokwi-GUEST"   // SSID khusus Wokwi simulator
#define WIFI_PASSWORD     ""               // Wokwi tidak butuh password
#define MQTT_BROKER       "broker.hivemq.com"
#define MQTT_PORT         1883
#define MQTT_CLIENT_ID    "ESP32-AORR"

// MQTT Topics
#define TOPIC_METRICS     "esp32/scheduler/metrics"
#define TOPIC_SUMMARY     "esp32/scheduler/summary"
#define TOPIC_QUANTUM     "esp32/scheduler/quantum"
#define TOPIC_CMD         "esp32/scheduler/cmd"      // subscribe (incoming)

// TinyML
#define TFLITE_ARENA_SIZE (8 * 1024)   // 8KB tensor arena, jangan naikkan > 16KB
#define USE_TINYML        true          // false = pakai formula baseline saja

// LCD I2C
#define LCD_ADDR          0x27
#define LCD_COLS          16
#define LCD_ROWS          2

// FreeRTOS
#define SCHEDULER_TASK_STACK   4096    // bytes
#define SCHEDULER_TASK_PRIO    2
#define MQTT_TASK_STACK        4096
#define MQTT_TASK_PRIO         1
```

---

## Struct Utama

```cpp
// Di scheduler.h
struct Process {
  String name;
  int burstTime;
  int remainingTime;
  int arrivalTime;
  int completionTime;
  int waitingTime;
  int turnaroundTime;
};

// Di metrics.h
struct SchedulerMetrics {
  float avgWaitingTime;
  float avgTurnaroundTime;
  int totalTime;
  int contextSwitchCount;
  int batchId;
};
```

---

## Logika Inti Scheduler (Jangan Ubah Tanpa Diskusi)

Fungsi `calculateQuantum()` menggunakan dua mode:

Mode **formula** (default/fallback): `quantum = constrain((median + mean) / 2, MIN, MAX)` — ini adalah baseline yang sudah tervalidasi sesuai laporan simulasi.

Mode **TinyML**: memanggil `QuantumPredictor::predict(features)` dengan input `float[4] = {n_active, median, mean, max_remaining}`. Output di-constrain ke `[MIN_QUANTUM, MAX_QUANTUM]`.

Mekanisme `completionBonus = sqrt(quantum)` dipertahankan dari implementasi awal — ini yang menyebabkan P1–P8 selesai dalam satu giliran. **Jangan hapus logika ini.**

---

## Data Proses Baseline (P1–P10)

Ini adalah dataset referensi yang harus menghasilkan output identik dengan laporan:

| Proses | Arrival | Burst | CT  | TAT | WT  |
|--------|---------|-------|-----|-----|-----|
| P1     | 0       | 6     | 6   | 6   | 0   |
| P2     | 1       | 8     | 14  | 13  | 5   |
| P3     | 2       | 7     | 21  | 19  | 12  |
| P4     | 3       | 3     | 24  | 21  | 18  |
| P5     | 4       | 10    | 34  | 30  | 20  |
| P6     | 5       | 9     | 43  | 38  | 29  |
| P7     | 6       | 9     | 52  | 46  | 37  |
| P8     | 7       | 3     | 55  | 48  | 45  |
| P9     | 8       | 13    | 76  | 68  | 55  |
| P10    | 9       | 14    | 82  | 73  | 59  |

**Metrik target baseline:** AWT = 28.00 ms · ATT = 36.20 ms · Total Time = 82 ms

---

## Dependency Library (platformio.ini)

```ini
[env:esp32dev]
platform  = espressif32
board     = esp32dev
framework = arduino

lib_deps =
  marcoschwartz/LiquidCrystal_I2C @ ^1.1.4
  knolleary/PubSubClient @ ^2.8
  tanakamasayuki/TensorFlowLite_ESP32 @ ^0.0.1
  ; Atau: https://github.com/tensorflow/tflite-micro-arduino-examples
```

---

## Wokwi — Hal-hal yang Perlu Diingat

Wokwi menggunakan SSID `"Wokwi-GUEST"` tanpa password untuk simulasi Wi-Fi — jangan gunakan SSID lain karena tidak akan terkoneksi. LCD I2C di Wokwi menggunakan alamat `0x27` (desimal 39) yang sudah dikonfigurasi di `diagram.json`. Firmware path di `wokwi.toml` harus menunjuk ke `.pio/build/esp32dev/firmware.bin` — path ini otomatis setelah `pio run`.

---

## Konvensi Kode

Semua file C++ menggunakan snake_case untuk variabel dan fungsi, PascalCase untuk nama class dan struct. Setiap fungsi publik harus memiliki komentar satu baris di header file yang menjelaskan input dan output-nya. Logging menggunakan macro `LOG_I()` (info), `LOG_D()` (debug), `LOG_E()` (error) dari `utils/logger.h` — **jangan gunakan `Serial.println()` langsung** di luar `logger.h`. Payload MQTT selalu dalam format JSON dengan field: `process`, `ct`, `tat`, `wt`, `quantum`, `timestamp`.

---

## Hal yang TIDAK Boleh Dilakukan Claude Code

Jangan mengubah `plot_rr.py` karena file ini adalah referensi visualisasi baseline yang sudah tervalidasi. Jangan menaikkan `TFLITE_ARENA_SIZE` di atas 16 KB karena ESP32 hanya punya 520 KB SRAM dan heap lainnya juga butuh ruang. Jangan mengubah SSID Wi-Fi dari `"Wokwi-GUEST"` karena simulator tidak mengenal SSID lain. Jangan menghapus `completionBonus = sqrt(quantum)` dari scheduler karena ini adalah fitur kunci yang membedakan AORR dari RR biasa. Jangan membuat FreeRTOS task baru tanpa mendiskusikannya terlebih dahulu karena alokasi stack ESP32 terbatas.

---

## Referensi Jurnal Kunci (untuk konteks akademis)

[J1] Iqbal et al. (2023) — Dynamic Time Quantum + Priority RR. *Future Internet* 15(3):104. Scopus.  
[J2] Zohora et al. (2024) — Enhanced RR dynamic quantum real-time. *PLOS ONE*. Scopus.  
[J4] Abirami et al. (2025) — TCN untuk optimasi RR scheduling. *IJIT Springer*. Scopus.  
[J6] Manda & Chisale (2023) — Evaluasi ESP32 MQTT energy consumption. *IEEE ICCE*.

---

*Diperbarui: 13 Mei 2026 · Versi PRD: 1.0*
