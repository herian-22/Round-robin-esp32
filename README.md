# AORR-IoT — Adaptive Optimized Round Robin with TinyML Quantum Predictor

**Platform:** ESP32 DevKit V1 · Framework: Arduino via PlatformIO · Simulator: Wokwi

Sistem scheduler CPU adaptif berbasis dynamic quantum dengan TinyML predictor,
dilengkapi komunikasi MQTT untuk telemetri performa real-time.

## Fitur

- **AORR Scheduler Core** — Round Robin dengan quantum dinamis: `(median + mean) / 2`, dilengkapi completion bonus `sqrt(quantum)`
- **TinyML Quantum Predictor** — Model regresi ringan (Decision Tree / Linear Regression) dijalankan on-device untuk prediksi quantum adaptif
- **MQTT Telemetry** — Publish metrik CT, TAT, WT, quantum per proses ke MQTT broker (HiveMQ)
- **LCD Display** — Menampilkan status proses, quantum, dan metrik pada LCD 16x2 I2C
- **Wokwi Compatible** — Simulasi lengkap tanpa hardware fisik

## Arsitektur

```
ESP32 (FreeRTOS)
├── Scheduler Task (Core 1)
│   ├── AORR Scheduler Core
│   ├── TinyML Quantum Predictor
│   └── Metrics Collector
├── MQTT Publisher (WiFi)
└── LCD Display (I2C)
         │
         ▼ MQTT
    HiveMQ Broker → Dashboard (Node-RED / Grafana)
```

## Struktur Proyek

```
esp32/
├── src/
│   ├── main.cpp                    # Entry point: setup() + FreeRTOS tasks
│   ├── scheduler/
│   │   ├── scheduler.h / .cpp      # AORR core: calculateQuantum, runScheduler
│   │   └── metrics.h               # Struct SchedulerMetrics
│   ├── tinyml/
│   │   ├── quantum_predictor.h/.cpp # TFLite Micro inference
│   │   └── quantum_model.h         # Model .tflite sebagai C array
│   ├── mqtt/
│   │   └── mqtt_client.h / .cpp    # PubSubClient wrapper
│   ├── display/
│   │   └── lcd_display.h / .cpp    # LiquidCrystal_I2C wrapper
│   └── utils/
│       ├── config.h                # Konstanta global
│       └── logger.h                # Logging macros
├── model_training/
│   ├── generate_training_data.py   # Simulasi → CSV
│   ├── train_quantum_model.py      # Latih model → .tflite
│   └── convert_to_tflite.py        # .tflite → quantum_model.h
├── test/
│   ├── test_scheduler.cpp          # Unit test scheduler
│   ├── test_predictor.cpp          # Unit test TinyML
│   └── test_metrics.cpp            # Unit test metrik
├── platformio.ini                  # Build config
├── wokwi.toml                      # Wokwi simulator config
├── diagram.json                    # Wiring ESP32 + LCD I2C
└── PRD_Optimized_RoundRobin_ESP32.md
```

## Quick Start

### Build & Upload
```bash
pio run                    # Build firmware
pio run --target upload    # Upload ke ESP32
```

### Simulasi Wokwi
1. Install Wokwi CLI atau VS Code extension
2. `pio run` untuk build firmware
3. Buka Wokwi dengan `diagram.json`

### Training TinyML Model
```bash
cd model_training
python generate_training_data.py --iterations 1000
python train_quantum_model.py --model-type tree
python convert_to_tflite.py --output ../src/tinyml/quantum_model.h
```

## Dataset Baseline (P1–P10)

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

**Target:** AWT = 28.00 ms · ATT = 36.20 ms · Total Time = 82 ms

## Referensi

Lihat [PRD_Optimized_RoundRobin_ESP32.md](PRD_Optimized_RoundRobin_ESP32.md) untuk jurnal pendukung dan gap penelitian.