# PRD — Mini Riset: Adaptive Optimized Round Robin Scheduler pada ESP32 dengan TinyML dan Komunikasi IoT via MQTT

**Versi:** 1.0  
**Tanggal:** 13 Mei 2026  
**Platform Target:** ESP32 (Wokwi Simulator)  
**Penulis:** Tim Peneliti Embedded Systems

---

## 1. Referensi Jurnal (2023–2026)

Bagian ini menyajikan jurnal-jurnal pendukung dari Scopus, IEEE, Elsevier, dan Google Scholar yang relevan dengan topik penelitian ini.

### 1.1 Jurnal Utama — Dynamic Round Robin & Task Scheduling

**[J1]** Iqbal, M., Ullah, Z., Khan, I. A., Aslam, S., Shaheer, H., Humayon, M., Salahuddin, M. A., & Mehmood, A. (2023). *Optimizing Task Execution: The Impact of Dynamic Time Quantum and Priorities on Round Robin Scheduling.* **Future Internet**, 15(3), 104. https://doi.org/10.3390/fi15030104 *(MDPI — terindeks Scopus & Google Scholar)*

> **Relevansi:** Makalah ini mengusulkan varian Round Robin dengan quantum dinamis berbasis prioritas dan waktu eksekusi, sangat selaras dengan mekanisme `calculateQuantum()` pada `main.cpp` yang menggunakan median + rata-rata remaining time.

**[J2]** Zohora, M. F., Farhin, F., & Kaiser, M. S. (2024). *An Enhanced Round Robin Using Dynamic Time Quantum for Real-Time Asymmetric Burst Length Processes in Cloud Computing Environment.* **PLOS ONE**, 19(8), e0304517. https://doi.org/10.1371/journal.pone.0304517 *(Elsevier/PMC — terindeks Scopus)*

> **Relevansi:** Memperkenalkan mekanisme update quantum time adaptif berbasis jumlah proses aktif dan panjang burst, konsep yang dapat diadaptasi ke lingkungan RTOS pada ESP32.

**[J3]** Biswas, D., Samsuddoha, M., Al Asif, M. R., & Ahmed, M. M. (2023). *Optimized Round Robin Scheduling Algorithm Using Dynamic Time Quantum Approach in Cloud Computing Environment.* **International Journal of Intelligent Systems and Applications (IJISA)**, 15(1), 22–34. https://doi.org/10.5815/ijisa.2023.01.03 *(MECS Press — terindeks Google Scholar)*

> **Relevansi:** Menganalisis perbandingan algoritma RR statis vs dinamis dari sisi AWT, ATT, dan jumlah context switch — metrik yang identik dengan laporan simulasi yang sudah ada.

**[J4]** Abirami, B. et al. (2025). *Temporal Convolutional Network (TCN) Model for Optimizing Round Robin Scheduling in FPGA-Based Systems.* **International Journal of Information Technology**, Springer Nature. https://doi.org/10.1007/s41870-025-02621-x *(Springer — terindeks Scopus)*

> **Relevansi:** Mengintegrasikan neural network (TCN) untuk memprediksi quantum optimal secara real-time — ini adalah jembatan langsung menuju komponen TinyML pada penelitian ini.

**[J5]** Dynamic Time Quantum-Based Task Scheduling for Vehicular Edge Computing. (2025). Dalam *Advances in Intelligent Systems and Computing*, Springer. https://doi.org/10.1007/978-981-95-2680-2_50 *(Springer — terindeks Scopus)*

> **Relevansi:** Membuktikan bahwa DTQ Round Robin mengungguli RR konvensional di edge computing — mendukung argumen penggunaan algoritma ini di ESP32 sebagai edge node IoT.

### 1.2 Jurnal Pendukung — ESP32, FreeRTOS, MQTT, TinyML

**[J6]** Manda, T. D. & Chisale, S. W. (2023). *Evaluating the Energy Consumption of ESP32 Microcontroller for Real-Time MQTT IoT-Based Monitoring System.* **ResearchGate/IEEE ICCE 2025**. DOI: 10.1109/ICCE59016 *(IEEE — terindeks Scopus)*

> **Relevansi:** Mengukur konsumsi energi ESP32 saat menjalankan tugas MQTT real-time — relevan untuk analisis overhead komunikasi IoT dalam skenario multi-proses.

**[J7]** Advancing TinyML in IoT: A Holistic System-Level Perspective for Resource-Constrained AI. (2025). **Preprints.org** (Under Review for IEEE/Elsevier). https://doi.org/10.20944/preprints202504.0344.v1 *(Google Scholar)*

> **Relevansi:** Memberikan gambaran menyeluruh tentang deployment TinyML (TensorFlow Lite Micro) pada ESP32-S3, termasuk batasan memori dan strategi inferensi efisien.

**[J8]** Design and Implementation of ESP32-Based Edge Computing for Object Detection. (2025). **PMC/IEEE Access**. https://pmc.ncbi.nlm.nih.gov/articles/PMC11945263/ *(IEEE Access — terindeks Scopus)*

> **Relevansi:** Menunjukkan pola desain edge computing pada ESP32 dengan pipeline sensor → inferensi ML → aksi, yang dapat diadaptasi sebagai pipeline Sensor → TinyML Predictor → Scheduler pada penelitian ini.

---

## 2. Gap Penelitian

### 2.1 Apa yang Sudah Ada

Penelitian sebelumnya telah berhasil membuktikan bahwa quantum dinamis (berbasis median, mean, atau fungsi statistik lain) secara konsisten menghasilkan AWT dan ATT lebih rendah dibanding Round Robin statis. Beberapa karya juga telah mengeksplorasi integrasi ML (TCN, LSTM) untuk prediksi quantum di sistem FPGA dan cloud.

### 2.2 Celah yang Belum Dijawab (Research Gap)

Berdasarkan tinjauan literatur di atas, terdapat tiga celah utama yang belum diteliti:

**Gap 1 — Implementasi Nyata pada Mikrokontroler Kelas IoT.** Seluruh penelitian dynamic quantum Round Robin yang ada dilakukan secara simulasi (Python, Java) atau di platform server/cloud/FPGA. Belum ada yang mengimplementasikan dan memvalidasi algoritma ini secara *hardware-in-the-loop* pada mikrokontroler resource-constrained seperti ESP32 dengan FreeRTOS sebagai RTOS nyata.

**Gap 2 — Penggunaan TinyML sebagai Predictor Quantum.** Penelitian [J4] menggunakan TCN untuk prediksi quantum, tetapi pada sistem FPGA yang memiliki sumber daya berlimpah. Belum ada studi yang mengeksplorasi apakah model ML ringan (TensorFlow Lite Micro, Decision Tree, atau Linear Regression) dapat dijalankan *on-device* di ESP32 (240 MHz, 520 KB SRAM) untuk memprediksi quantum secara adaptif tanpa overhead yang merugikan performa scheduler.

**Gap 3 — Integrasi Telemetri Real-Time via MQTT.** Tidak ada penelitian yang menghubungkan performa algoritma scheduling (AWT, ATT, context switch, quantum dinamis) sebagai data telemetri IoT yang dikirim via MQTT ke dashboard, sehingga operator sistem dapat memantau dan men-tune parameter scheduler secara remote.

### 2.3 Posisi Penelitian Ini

Penelitian ini mengisi ketiga gap tersebut dengan mengusulkan sistem **AORR-IoT (Adaptive Optimized Round Robin for IoT)**: implementasi scheduler dengan quantum dinamis berbasis TinyML pada ESP32 + FreeRTOS, dilengkapi komunikasi MQTT untuk telemetri performa, yang divalidasi melalui Wokwi Simulator sebelum deployment hardware nyata.

---

## 3. Product Requirements Document (PRD)

### 3.1 Ringkasan Produk

**Nama Sistem:** AORR-IoT — Adaptive Optimized Round Robin dengan TinyML Quantum Predictor pada ESP32  
**Platform:** ESP32 DevKit V1, FreeRTOS, Wokwi Simulator  
**Bahasa:** C++ (Arduino Framework via PlatformIO)  
**Protokol IoT:** MQTT over Wi-Fi  
**ML Framework:** TensorFlow Lite Micro (TFLite Micro)

**Pernyataan Masalah:** Scheduler Round Robin pada embedded system sering menggunakan quantum tetap yang tidak optimal. Quantum terlalu kecil menyebabkan terlalu banyak context switch; quantum terlalu besar mendekati FCFS. Penelitian ini membangun scheduler adaptif yang belajar dari pola burst time historis menggunakan TinyML untuk memprediksi quantum terbaik, sekaligus melaporkan metrik performa via MQTT ke broker cloud.

### 3.2 Tujuan dan Metrik Keberhasilan

Tujuan pertama adalah membuktikan bahwa TinyML Quantum Predictor menghasilkan prediksi quantum yang tidak lebih buruk dari formula median+mean pada baseline, dengan toleransi error prediksi ≤ 15%. Tujuan kedua adalah menunjukkan bahwa integrasi MQTT tidak menambah rata-rata waiting time lebih dari 5%. Tujuan ketiga adalah seluruh simulasi dapat direproduksi di Wokwi Simulator tanpa hardware fisik.

### 3.3 Arsitektur Sistem

```
┌─────────────────────────────────────────────────────────┐
│                    ESP32 (FreeRTOS)                      │
│                                                          │
│  ┌──────────────┐    ┌──────────────────────────────┐   │
│  │ Sensor/Task  │    │   AORR Scheduler Core        │   │
│  │ Generator    │───▶│  - Ready Queue (circular)    │   │
│  │ (Simulated)  │    │  - hasUnfinishedProcess()    │   │
│  └──────────────┘    │  - execTime + bonus logic    │   │
│                      └──────────┬───────────────────┘   │
│                                 │                        │
│                      ┌──────────▼───────────────────┐   │
│                      │  TinyML Quantum Predictor     │   │
│                      │  (TFLite Micro / Decision Tree│   │
│                      │   model .tflite on-device)   │   │
│                      └──────────┬───────────────────┘   │
│                                 │                        │
│  ┌──────────────┐    ┌──────────▼───────────────────┐   │
│  │ LCD I2C 16x2 │◀───│  Metrics Collector           │   │
│  │ (Display)    │    │  CT, TAT, WT, CS Count       │   │
│  └──────────────┘    └──────────┬───────────────────┘   │
│                                 │                        │
│                      ┌──────────▼───────────────────┐   │
│                      │  MQTT Publisher (Wi-Fi)       │   │
│                      │  Topic: esp32/scheduler/metrics│  │
│                      └──────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
           │ MQTT
           ▼
┌─────────────────────┐        ┌──────────────────────┐
│  MQTT Broker        │        │  Dashboard           │
│  (Mosquitto /       │───────▶│  (Node-RED /         │
│   HiveMQ Cloud)     │        │   Grafana)           │
└─────────────────────┘        └──────────────────────┘
```

### 3.4 Fitur yang Dikembangkan

**F1 — AORR Scheduler Core (Iterasi dari main.cpp):** Mempertahankan logika inti dari kode yang ada (`calculateQuantum`, `completionBonus`, `hasUnfinishedProcess`), namun direfaktor menjadi FreeRTOS Task agar non-blocking.

**F2 — TinyML Quantum Predictor:** Model regresi ringan (Linear Regression atau Decision Tree depth-2) yang dilatih offline menggunakan data simulasi dari `plot_rr.py`, lalu dikonversi ke format `.tflite` dan di-embed sebagai array C di dalam firmware. Input model adalah `[n_active_processes, median_remaining, mean_remaining, max_remaining]`, outputnya adalah `quantum_predicted` yang kemudian di-constrain ke [MIN_QUANTUM, MAX_QUANTUM].

**F3 — MQTT Telemetry Publisher:** Setiap kali sebuah proses selesai, ESP32 mempublikasikan payload JSON berisi `{process, ct, tat, wt, quantum_used, predictor_error}` ke MQTT broker. Ini memungkinkan analisis performa scheduler secara real-time dari luar device.

**F4 — LCD Display (Existing + Enhanced):** Menampilkan nama proses aktif, quantum, exec time, dan remaining time seperti pada kode sebelumnya, ditambahkan indikator apakah quantum berasal dari formula atau TinyML predictor.

**F5 — Wokwi Simulation Config:** File `wokwi.toml` dan `diagram.json` yang mendefinisikan ESP32 DevKit, LCD I2C, dan koneksi virtual ke broker MQTT via Wokwi's built-in Wi-Fi simulation.

---

## 4. Struktur Kode (Code Tree)

Struktur proyek mengikuti konvensi PlatformIO agar kompatibel dengan Wokwi dan build system yang sudah ada.

```
aorr_iot_esp32/
│
├── platformio.ini                  # Konfigurasi build: board, framework, library deps
├── wokwi.toml                      # Wokwi project config (board, firmware path)
├── diagram.json                    # Wiring diagram Wokwi (ESP32 + LCD I2C)
│
├── src/
│   ├── main.cpp                    # Entry point: setup() + loop() FreeRTOS
│   │
│   ├── scheduler/
│   │   ├── scheduler.h             # Deklarasi struct Process, fungsi scheduler
│   │   ├── scheduler.cpp           # Implementasi AORR: calculateQuantum, runScheduler
│   │   └── metrics.h               # Struct SchedulerMetrics (AWT, ATT, CS count)
│   │
│   ├── tinyml/
│   │   ├── quantum_predictor.h     # Interface TinyML predictor
│   │   ├── quantum_predictor.cpp   # Implementasi TFLite Micro inference
│   │   └── quantum_model.h         # Model .tflite di-embed sebagai uint8_t array[]
│   │
│   ├── mqtt/
│   │   ├── mqtt_client.h           # Interface MQTT publisher
│   │   └── mqtt_client.cpp         # Implementasi PubSubClient + WiFi connect
│   │
│   ├── display/
│   │   ├── lcd_display.h           # Interface LCD
│   │   └── lcd_display.cpp         # Implementasi LiquidCrystal_I2C wrapper
│   │
│   └── utils/
│       ├── logger.h                # Serial logging helpers (printf wrapper)
│       └── config.h                # Konstanta global: MIN/MAX_QUANTUM, MQTT broker URL
│
├── model_training/
│   ├── generate_training_data.py   # Jalankan simulasi N iterasi, simpan CSV
│   ├── train_quantum_model.py      # Latih Linear Regression / Decision Tree
│   ├── convert_to_tflite.py        # Konversi model ke .tflite + generate C header
│   ├── plot_rr.py                  # (existing) Visualisasi Gantt chart
│   └── training_data.csv           # Dataset hasil simulasi (auto-generated)
│
├── test/
│   ├── test_scheduler.cpp          # Unit test: calculateQuantum, bonus logic
│   ├── test_predictor.cpp          # Unit test: TinyML inference accuracy
│   └── test_metrics.cpp            # Unit test: CT, TAT, WT calculation
│
└── docs/
    ├── laporan_round_robin.pdf     # (existing) Laporan simulasi baseline
    ├── PRD_Optimized_RoundRobin.md # Dokumen ini
    └── wiring_diagram.png          # Gambar skematik koneksi hardware
```

---

## 5. Rencana Simulasi Pengujian di Wokwi

### 5.1 Konfigurasi Wokwi

File `wokwi.toml` dikonfigurasi sebagai berikut:

```toml
[wokwi]
version = 1
firmware = ".pio/build/esp32dev/firmware.bin"
elf = ".pio/build/esp32dev/firmware.elf"

[[net.forward]]
from = "localhost:1883"
to = "broker.hivemq.com:1883"
```

File `diagram.json` mendefinisikan komponen:

```json
{
  "version": 1,
  "author": "Tim AORR-IoT",
  "editor": "wokwi",
  "parts": [
    { "type": "board-esp32-devkit-v1", "id": "esp32", "top": 0, "left": 0, "attrs": {} },
    { "type": "wokwi-lcd1602", "id": "lcd1", "top": 80, "left": 200,
      "attrs": { "pins": "i2c", "address": "39" } }
  ],
  "connections": [
    ["esp32:GND.1", "lcd1:GND", "black", []],
    ["esp32:VIN",   "lcd1:VCC", "red",   []],
    ["esp32:21",    "lcd1:SDA", "blue",  []],
    ["esp32:22",    "lcd1:SCL", "green", []]
  ]
}
```

### 5.2 Skenario Uji

**Skenario A — Baseline Validation:** Menjalankan 10 proses yang identik dengan laporan yang ada (P1–P10, burst 6–14 ms, arrival 0–9 ms) dan memverifikasi bahwa hasil CT, TAT, WT dari firmware cocok dengan data di `plot_rr.py`. Kriteria lulus: semua nilai identik 100%.

**Skenario B — TinyML vs Formula:** Menjalankan 5 batch proses acak (burst time di-randomize dengan seed tetap untuk reproduksibilitas) dan membandingkan quantum yang diprediksi TinyML dengan quantum dari formula median+mean. Kriteria lulus: Mean Absolute Error (MAE) prediksi ≤ 1.5 ms.

**Skenario C — MQTT Telemetry:** Memverifikasi bahwa setiap event penyelesaian proses menghasilkan publish MQTT dalam waktu < 50 ms tanpa menghentikan scheduler. Kriteria lulus: zero packet loss pada 50 event berturut-turut di Wokwi.

**Skenario D — Stress Test (20 Proses):** Menambah jumlah proses menjadi 20 dengan variasi burst 2–20 ms untuk mengamati perilaku quantum dinamis, distribusi waiting time, dan stabilitas TinyML predictor di luar distribusi training.

### 5.3 Template Kode Kunci

Berikut adalah potongan kode inti dari masing-masing modul untuk memberikan gambaran implementasi yang konkret.

**`src/scheduler/scheduler.cpp` — Inti Scheduler:**

```cpp
#include "scheduler.h"
#include "../tinyml/quantum_predictor.h"
#include "../utils/config.h"
#include <algorithm>
#include <cmath>

// calculateQuantum() kini bisa memilih antara formula atau TinyML
int calculateQuantum(const std::vector<Process>& pList, bool useTinyML) {
  std::vector<int> rt;
  for (const auto& p : pList)
    if (p.remainingTime > 0) rt.push_back(p.remainingTime);

  if (rt.empty()) return 0;
  std::sort(rt.begin(), rt.end());

  int count = rt.size();
  int median = (count % 2 == 0)
    ? (rt[count/2 - 1] + rt[count/2]) / 2
    : rt[count/2];
  int mean = 0;
  for (int r : rt) mean += r;
  mean = (mean + count - 1) / count;

  if (useTinyML) {
    // Gunakan TinyML predictor jika diminta
    float features[4] = {
      (float)count, (float)median, (float)mean, (float)rt.back()
    };
    int predicted = QuantumPredictor::predict(features);
    return constrain(predicted, MIN_QUANTUM, MAX_QUANTUM);
  }

  // Fallback ke formula baseline
  return constrain((median + mean) / 2, MIN_QUANTUM, MAX_QUANTUM);
}
```

**`src/tinyml/quantum_predictor.cpp` — TinyML Inference:**

```cpp
#include "quantum_predictor.h"
#include "quantum_model.h"              // Array uint8_t g_model[] dari konversi
#include "tensorflow/lite/micro/all_ops_resolver.h"
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/schema/schema_generated.h"

// Arena memori statis untuk TFLite Micro (ESP32 memiliki ~520KB SRAM)
constexpr int kTensorArenaSize = 8 * 1024;  // 8KB cukup untuk model kecil
static uint8_t tensor_arena[kTensorArenaSize];

static tflite::MicroInterpreter* interpreter = nullptr;

void QuantumPredictor::init() {
  const tflite::Model* model = tflite::GetModel(g_model);
  static tflite::AllOpsResolver resolver;
  static tflite::MicroInterpreter static_interpreter(
      model, resolver, tensor_arena, kTensorArenaSize);
  interpreter = &static_interpreter;
  interpreter->AllocateTensors();
}

int QuantumPredictor::predict(float features[4]) {
  if (!interpreter) return 5;  // Default jika belum diinisialisasi

  // Isi input tensor dengan fitur
  TfLiteTensor* input = interpreter->input(0);
  for (int i = 0; i < 4; i++)
    input->data.f[i] = features[i];

  interpreter->Invoke();

  // Ambil output dan bulatkan ke integer
  TfLiteTensor* output = interpreter->output(0);
  return (int)roundf(output->data.f[0]);
}
```

**`src/mqtt/mqtt_client.cpp` — MQTT Publisher:**

```cpp
#include "mqtt_client.h"
#include <WiFi.h>
#include <PubSubClient.h>
#include "../utils/config.h"

WiFiClient espClient;
PubSubClient mqttClient(espClient);

void MQTTClient::connect() {
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) delay(500);

  mqttClient.setServer(MQTT_BROKER, MQTT_PORT);
  while (!mqttClient.connected()) {
    mqttClient.connect("ESP32-AORR");
    delay(500);
  }
}

void MQTTClient::publishMetrics(const char* processName, int ct,
                                 int tat, int wt, int quantum) {
  char payload[200];
  snprintf(payload, sizeof(payload),
    "{\"process\":\"%s\",\"ct\":%d,\"tat\":%d,\"wt\":%d,"
    "\"quantum\":%d,\"timestamp\":%lu}",
    processName, ct, tat, wt, quantum, millis());

  mqttClient.publish("esp32/scheduler/metrics", payload);
  mqttClient.loop();  // Proses incoming messages + keepalive
}
```

**`model_training/train_quantum_model.py` — Pelatihan Model TinyML:**

```python
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.tree import DecisionTreeRegressor
import tensorflow as tf

# Muat data simulasi yang dihasilkan oleh generate_training_data.py
df = pd.read_csv('training_data.csv')

# Fitur: n_active, median_remaining, mean_remaining, max_remaining
X = df[['n_active', 'median_rem', 'mean_rem', 'max_rem']].values
y = df['optimal_quantum'].values

# Gunakan Decision Tree ringan (kedalaman 3) agar model kecil saat dikonversi
model = DecisionTreeRegressor(max_depth=3)
model.fit(X, y)

# Konversi ke TensorFlow Keras agar bisa di-export ke .tflite
# (Pendekatan: wrap prediksi DT dalam Keras layer, atau langsung gunakan
#  TFLite converter dari sklearn via tf-nightly)
converter = tf.lite.TFLiteConverter.from_keras_model(keras_model)
converter.optimizations = [tf.lite.Optimize.DEFAULT]  # Quantization INT8
tflite_model = converter.convert()

with open('quantum_model.tflite', 'wb') as f:
    f.write(tflite_model)
print(f"Model size: {len(tflite_model)/1024:.1f} KB")
# Target: < 20 KB agar fit di ESP32 flash
```

---

## 6. Kemungkinan Aplikasi Komunikasi IoT

### 6.1 MQTT (Rekomendasi Utama)

MQTT adalah pilihan paling natural untuk penelitian ini karena protokolnya ringan (overhead header hanya 2 byte), mendukung QoS 0/1/2, dan tersedia library `PubSubClient` yang sudah matang untuk Arduino/ESP32. Penelitian [J6] secara eksplisit memvalidasi MQTT pada ESP32 untuk sistem monitoring real-time. Dalam konteks AORR-IoT, setiap penyelesaian proses atau perubahan quantum dipublikasikan sebagai event ke broker, memungkinkan dashboard Node-RED atau Grafana memvisualisasikan timeline Gantt chart secara live.

**Topic Structure yang Diusulkan:**
```
esp32/scheduler/metrics     → payload JSON per proses selesai
esp32/scheduler/summary     → payload JSON AWT, ATT, total time (end of batch)
esp32/scheduler/quantum     → payload JSON quantum tiap giliran (debug)
esp32/scheduler/cmd         → subscribe: terima perintah dari server (ubah MIN/MAX_QUANTUM)
```

### 6.2 HTTP/REST (Alternatif Sederhana)

Jika broker MQTT tidak tersedia, ESP32 dapat mengirim data via HTTP POST ke endpoint REST sederhana (misalnya server FastAPI di laptop). Cocok untuk prototyping cepat, namun lebih boros energi dan bandwidth dibanding MQTT.

### 6.3 WebSocket (Untuk Dashboard Real-Time)

WebSocket memungkinkan komunikasi dua arah yang lebih interaktif untuk visualisasi Gantt chart langsung di browser. Library `AsyncWebServer` + `AsyncWebSocket` tersedia untuk ESP32. Ini berguna jika penelitian ingin menampilkan animasi Gantt seperti yang dihasilkan `plot_rr.py` tetapi secara live.

### 6.4 BLE (Bluetooth Low Energy) — Skenario Tanpa Wi-Fi

Untuk skenario di mana infrastruktur Wi-Fi tidak ada (misalnya, embedded controller di lapangan), ESP32 dapat menggunakan BLE untuk mengirim metrik scheduler ke smartphone. Library `BLEDevice` bawaan ESP32 mendukung karakteristik GATT custom.

### 6.5 Matriks Perbandingan Protokol IoT

| Protokol | Overhead | Latensi | Dua Arah | Cocok untuk |
|----------|----------|---------|----------|-------------|
| MQTT     | Sangat rendah | < 10 ms | Ya (pub/sub) | **Rekomendasi utama penelitian ini** |
| HTTP/REST | Sedang | 50–200 ms | Tidak (request-response) | Prototyping cepat |
| WebSocket | Rendah | < 20 ms | Ya | Dashboard live |
| BLE      | Rendah | < 50 ms | Ya | Tanpa infrastruktur Wi-Fi |
| CoAP     | Sangat rendah | < 5 ms | Parsial | Jaringan IoT terbatas (constrained networks) |

---

## 7. Integrasi TinyML — Detail Teknis

### 7.1 Mengapa TinyML untuk Prediksi Quantum?

Formula baseline `(median + mean) / 2` bekerja baik secara statistik, tetapi bersifat reaktif — ia hanya melihat state saat ini tanpa mempelajari pola burst time dari sesi-sesi sebelumnya. TinyML memungkinkan model belajar dari distribusi historis sehingga dapat mengantisipasi quantum yang lebih baik, terutama untuk workload yang memiliki pola berulang (misalnya, sensor sampling IoT yang periodik).

### 7.2 Pemilihan Model

Berdasarkan constraint ESP32 (520 KB SRAM, 4 MB Flash), model yang direkomendasikan adalah **Decision Tree Regressor dengan kedalaman 3** atau **Linear Regression**. Kedua model ini, setelah dikonversi ke TFLite INT8, menghasilkan ukuran < 5 KB — jauh di bawah batas aman. Model yang lebih kompleks seperti LSTM atau TCN (seperti pada [J4]) tidak direkomendasikan kecuali menggunakan ESP32-S3 dengan PSRAM.

### 7.3 Pipeline Pelatihan

Data pelatihan dihasilkan dengan menjalankan simulator Python dari `plot_rr.py` sebanyak 1000 iterasi dengan variasi burst time, kemudian melabeli setiap snapshot state `[n_active, median, mean, max]` dengan quantum optimal yang dihasilkan formula baseline sebagai ground truth. Model lalu dilatih, divalidasi dengan 80/20 split, dan dikonversi ke `.tflite` INT8. File C header `quantum_model.h` di-generate otomatis dari model binary.

---

## 8. Rencana Pengembangan (Timeline Mini Riset)

**Minggu 1 — Refactoring & Setup:** Merestrukturisasi `main.cpp` menjadi modul terpisah sesuai code tree, menulis `platformio.ini` dengan dependency TFLite Micro dan PubSubClient, serta menyiapkan `diagram.json` Wokwi.

**Minggu 2 — TinyML Pipeline:** Menjalankan `generate_training_data.py` untuk membuat dataset, melatih dan mengkonversi model, lalu memvalidasi inferensi di ESP32 via Wokwi.

**Minggu 3 — MQTT Integration & Testing:** Mengintegrasikan `mqtt_client.cpp`, menjalankan semua skenario uji (A–D), dan mengumpulkan data perbandingan AWT/ATT antara baseline formula vs TinyML predictor.

**Minggu 4 — Analisis & Penulisan:** Membandingkan hasil dengan literatur [J1]–[J8], menyusun laporan final, dan mempersiapkan visualisasi Gantt chart live via Node-RED.

---

## 9. Kesimpulan PRD

Penelitian AORR-IoT ini secara metodologis menjawab tiga gap yang belum dijawab literatur: implementasi hardware-in-the-loop dynamic quantum RR pada ESP32, penggunaan TinyML ringan untuk prediksi quantum on-device, dan integrasi telemetri real-time via MQTT. Penggunaan Wokwi Simulator memastikan reproduksibilitas eksperimen tanpa ketergantungan pada hardware fisik selama fase pengembangan, sekaligus memudahkan kolaborasi dan review. Jika validasi Wokwi berhasil, langkah selanjutnya adalah deployment ke ESP32 fisik untuk mengukur konsumsi energi aktual, memperluas kajian sesuai referensi [J6].

---

*Dokumen ini bersifat living document dan akan diperbarui seiring perkembangan implementasi.*
