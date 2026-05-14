# PRD — AORR-IoT Discord Webhook Telemetry

## 1. Ringkasan

AORR-IoT menggunakan ESP32 untuk menjalankan simulasi scheduler Adaptive Optimized Round Robin (AORR), menghitung metrik performa, lalu mengirim hasil proses dan ringkasan ke Discord melalui HTTP POST webhook.

Discord webhook dipakai sebagai endpoint cloud sederhana pengganti MQTT broker. Pendekatan ini tetap masuk kategori IoT karena ESP32 sebagai edge device mengirim telemetri ke layanan cloud melalui Wi-Fi.

---

## 2. Tujuan

1. Mengurangi kompleksitas konfigurasi IoT dibanding MQTT.
2. Mengirim telemetri scheduler ke Discord secara real-time atau semi-real-time.
3. Mempertahankan logika scheduler AORR yang sudah ada.
4. Memudahkan demo di Wokwi tanpa broker MQTT.
5. Menyediakan bukti visual hasil scheduling di channel Discord.

---

## 3. Ruang Lingkup

### 3.1 Termasuk

- Koneksi Wi-Fi ESP32 memakai `Wokwi-GUEST`.
- HTTP POST ke Discord webhook.
- Pengiriman event proses selesai.
- Pengiriman ringkasan akhir scheduling.
- Payload JSON kompatibel Discord webhook.
- Serial JSON tetap dipertahankan untuk debug lokal.

### 3.2 Tidak Termasuk

- MQTT broker.
- Subscribe command dari server.
- Dashboard web custom.
- Database permanen.
- Autentikasi selain URL webhook Discord.
- Pembuatan FreeRTOS task baru.

---

## 4. Definisi IoT

Sistem ini dikategorikan IoT karena memenuhi pola:

```text
Embedded device → Network connectivity → Cloud endpoint → Remote monitoring
```

Pada proyek ini:

```text
ESP32 → Wi-Fi Wokwi-GUEST → HTTP POST → Discord Webhook → Discord Channel
```

ESP32 berperan sebagai perangkat edge. Discord berperan sebagai cloud notification endpoint.

---

## 5. Aktor

| Aktor | Peran |
|---|---|
| ESP32 | Menjalankan scheduler dan mengirim telemetri |
| Wokwi | Simulator ESP32 dan Wi-Fi |
| Discord Webhook | Endpoint cloud penerima data |
| User | Melihat hasil scheduling di Discord |
| Serial Monitor | Debug lokal dan fallback observasi |

---

## 6. Kebutuhan Fungsional

### FR-01 — Koneksi Wi-Fi

ESP32 harus terhubung ke Wi-Fi Wokwi.

Konfigurasi:

```cpp
#define WIFI_SSID     "Wokwi-GUEST"
#define WIFI_PASSWORD ""
```

Kriteria sukses:

- ESP32 mendapat IP address.
- Jika gagal, sistem tetap bisa menjalankan scheduler lokal via Serial.

---

### FR-02 — Kirim Event Proses Selesai

Setiap proses selesai, ESP32 mengirim pesan ke Discord.

Data minimal:

- nama proses
- completion time (`ct`)
- turnaround time (`tat`)
- waiting time (`wt`)
- quantum terakhir
- timestamp `millis()`

Contoh isi pesan:

```text
✅ P1 DONE
CT: 6 ms
TAT: 6 ms
WT: 0 ms
Quantum: 5 ms
```

---

### FR-03 — Kirim Ringkasan Akhir

Setelah semua proses selesai, ESP32 mengirim summary ke Discord.

Data minimal:

- mode scheduler: `TinyML` atau `Formula`
- AWT
- ATT
- total time
- context switches
- jumlah round

Contoh isi pesan:

```text
📊 AORR Scheduler Summary
Mode: TinyML
AWT: 28.00 ms
ATT: 36.20 ms
Total Time: 82 ms
Context Switches: 12
Rounds: 2
```

---

### FR-04 — Serial JSON Tetap Ada

Sistem tetap mengeluarkan event JSON ke Serial Monitor.

Format:

```text
@JSON:{"event":"DONE","name":"P1","ct":6,"tat":6,"wt":0}
@JSON:{"event":"SUMMARY","awt":28.00,"att":36.20,"total_time":82}
```

Tujuan:

- debug
- dashboard lokal
- fallback jika Discord gagal

---

### FR-05 — Tidak Mengubah Logika Scheduler Inti

Fitur wajib dipertahankan:

- `calculateQuantum()` formula baseline
- mode TinyML/fallback
- input TinyML: `{n_active, median, mean, max_remaining}`
- `completionBonus = sqrt(quantum)`
- dataset baseline P1–P10

---

## 7. Kebutuhan Non-Fungsional

### NFR-01 — Sederhana

Implementasi harus lebih sederhana dari MQTT.

Tidak boleh membutuhkan:

- broker
- topic
- subscribe
- QoS
- port forwarding MQTT

---

### NFR-02 — Aman Secara Praktis

Discord webhook URL tidak boleh di-hardcode untuk repository publik.

Untuk proyek lokal/simulasi, URL boleh disimpan di:

```cpp
#define DISCORD_WEBHOOK_URL "https://discord.com/api/webhooks/..."
```

Catatan: jika repo dipublikasi, webhook harus dicabut/rotate.

---

### NFR-03 — Hemat Memori

Tidak boleh menaikkan:

```cpp
#define TFLITE_ARENA_SIZE (8 * 1024)
```

Batas maksimal tetap 16 KB.

---

### NFR-04 — Kompatibel Wokwi

Wajib memakai:

```cpp
#define WIFI_SSID "Wokwi-GUEST"
```

`wokwi.toml` tidak perlu MQTT forward.

---

## 8. Arsitektur Target

```text
src/
├── main.cpp
├── scheduler/
│   ├── scheduler.h
│   ├── scheduler.cpp
│   └── metrics.h
├── tinyml/
│   ├── quantum_predictor.h
│   ├── quantum_predictor.cpp
│   └── quantum_model.h
├── telemetry/
│   ├── discord_webhook.h
│   └── discord_webhook.cpp
├── display/
│   ├── lcd_display.h
│   └── lcd_display.cpp
└── utils/
    ├── config.h
    └── logger.h
```

Folder `src/mqtt/` menjadi deprecated dan tidak dipakai.

---

## 9. Flow Sistem

### 9.1 Flow Utama

```text
Start
  ↓
setup()
  ↓
Init Serial
  ↓
Init LCD
  ↓
Init TinyML Predictor
  ↓
Connect Wi-Fi
  ↓
Send Discord BOOT message
  ↓
Init baseline processes P1–P10
  ↓
Run AORR Scheduler
  ↓
For each process execution:
  ├─ calculate quantum
  ├─ apply completion bonus sqrt(quantum)
  ├─ execute process slice
  ├─ update remaining time
  └─ emit Serial JSON EXEC
  ↓
If process done:
  ├─ calculate CT, TAT, WT
  ├─ update LCD
  ├─ emit Serial JSON DONE
  └─ send Discord DONE message
  ↓
All processes finished?
  ├─ No → continue scheduler loop
  └─ Yes
       ↓
Calculate AWT, ATT, total time, context switches
       ↓
Emit Serial JSON SUMMARY
       ↓
Send Discord SUMMARY message
       ↓
Show LCD metrics
       ↓
loop() idle
```

---

### 9.2 Flow Koneksi Discord

```text
connectWiFi()
  ↓
WiFi.begin("Wokwi-GUEST", "")
  ↓
Wait connected with timeout/retry
  ↓
Connected?
  ├─ Yes → telemetry enabled
  └─ No  → telemetry disabled, scheduler still runs
```

---

### 9.3 Flow HTTP POST Discord

```text
sendMessage(content)
  ↓
Check Wi-Fi connected
  ↓
If disconnected → return false
  ↓
HTTPClient.begin(DISCORD_WEBHOOK_URL)
  ↓
Header: Content-Type: application/json
  ↓
Body: {"content":"..."}
  ↓
POST
  ↓
HTTP code 200/204?
  ├─ Yes → success
  └─ No  → log error, continue scheduler
  ↓
HTTPClient.end()
```

---

## 10. Payload Discord

### 10.1 Payload Sederhana

Discord webhook menerima JSON:

```json
{
  "content": "✅ P1 DONE\nCT: 6 ms\nTAT: 6 ms\nWT: 0 ms\nQuantum: 5 ms"
}
```

### 10.2 Payload Summary

```json
{
  "content": "📊 AORR Scheduler Summary\nMode: TinyML\nAWT: 28.00 ms\nATT: 36.20 ms\nTotal Time: 82 ms\nContext Switches: 12\nRounds: 2"
}
```

### 10.3 Payload Embed Opsional

Tahap awal pakai `content` saja. Embed bisa ditambahkan nanti jika perlu tampilan lebih rapi.

---

## 11. Konfigurasi

### 11.1 `src/utils/config.h`

Tambah:

```cpp
#define DISCORD_WEBHOOK_URL "https://discord.com/api/webhooks/WEBHOOK_ID/WEBHOOK_TOKEN"
#define ENABLE_DISCORD_WEBHOOK true
#define HTTP_TIMEOUT_MS 5000
```

Pertahankan:

```cpp
#define WIFI_SSID     "Wokwi-GUEST"
#define WIFI_PASSWORD ""
```

Hapus/deprecated MQTT config:

```cpp
#define MQTT_BROKER
#define MQTT_PORT
#define MQTT_CLIENT_ID
#define TOPIC_METRICS
#define TOPIC_SUMMARY
#define TOPIC_QUANTUM
#define TOPIC_CMD
```

---

### 11.2 `platformio.ini`

Hapus:

```ini
knolleary/PubSubClient @ ^2.8
```

Tidak perlu library tambahan untuk HTTP karena ESP32 Arduino sudah menyediakan:

```cpp
#include <WiFi.h>
#include <HTTPClient.h>
```

---

### 11.3 `wokwi.toml`

Hapus blok MQTT forward:

```toml
[[net.forward]]
from = "localhost:1883"
to = "broker.hivemq.com:1883"
```

Final:

```toml
[wokwi]
version = 1
firmware = ".pio/build/esp32dev/firmware.bin"
elf = ".pio/build/esp32dev/firmware.elf"
```

---

## 12. API Internal Target

### 12.1 `discord_webhook.h`

```cpp
#ifndef DISCORD_WEBHOOK_H
#define DISCORD_WEBHOOK_H

class DiscordWebhook {
public:
  // Connect ESP32 to Wi-Fi. Return true if connected.
  static bool connectWiFi();

  // Send plain text message to Discord webhook. Return true if HTTP success.
  static bool sendMessage(const char* content);

  // Send process completion telemetry. Return true if HTTP success.
  static bool sendProcessDone(const char* processName, int ct, int tat, int wt, int quantum);

  // Send final scheduler summary. Return true if HTTP success.
  static bool sendSummary(float awt, float att, int totalTime, int contextSwitches, int rounds, const char* mode);

  // Check Wi-Fi connection status.
  static bool isConnected();
};

#endif
```

---

## 13. Error Handling

| Kondisi | Aksi |
|---|---|
| Wi-Fi gagal | Log error, scheduler tetap jalan |
| Webhook URL kosong | Disable Discord telemetry |
| HTTP 200/204 | Sukses |
| HTTP 4xx | Log error, lanjut |
| HTTP 5xx | Log error, lanjut |
| Timeout | Log error, lanjut |

Scheduler tidak boleh berhenti hanya karena Discord gagal.

---

## 14. Acceptance Criteria

### AC-01

Saat simulasi Wokwi mulai, ESP32 terhubung ke `Wokwi-GUEST`.

### AC-02

Discord menerima pesan boot/start dari ESP32.

### AC-03

Discord menerima pesan saat tiap proses selesai, minimal P1–P10.

### AC-04

Discord menerima summary akhir berisi AWT, ATT, total time, context switches, rounds.

### AC-05

Jika Discord gagal, Serial Monitor tetap menampilkan seluruh output scheduler.

### AC-06

Logika scheduler tetap menghasilkan baseline sesuai laporan saat mode formula/fallback dipakai:

```text
AWT = 28.00 ms
ATT = 36.20 ms
Total Time = 82 ms
```

---

## 15. Risiko

| Risiko | Dampak | Mitigasi |
|---|---|---|
| Webhook URL bocor | Orang lain bisa spam channel | Rotate webhook, jangan push public |
| Rate limit Discord | Pesan tidak terkirim semua | Kirim summary saja atau delay antar pesan |
| Wi-Fi Wokwi gagal | Tidak ada Discord telemetry | Serial JSON fallback |
| HTTP blocking | Scheduler lambat | Kirim hanya saat DONE dan SUMMARY |
| Payload terlalu panjang | Discord reject | Batasi pesan < 2000 karakter |

---

## 16. Strategi Pengiriman Pesan

Tahap 1:

- kirim BOOT
- kirim DONE untuk tiap proses
- kirim SUMMARY

Jika terkena rate limit, tahap 2:

- kirim BOOT
- simpan hasil P1–P10 lokal
- kirim satu pesan SUMMARY lengkap berisi tabel ringkas

Rekomendasi awal: tahap 1, karena hanya 12 pesan dan masih wajar.

---

## 17. Rencana Implementasi

1. Buat folder `src/telemetry/`.
2. Buat `discord_webhook.h`.
3. Buat `discord_webhook.cpp`.
4. Update `config.h`.
5. Update `platformio.ini`.
6. Update `wokwi.toml`.
7. Update `main.cpp` untuk panggil Discord telemetry.
8. Build dengan `pio run`.
9. Jalankan Wokwi.
10. Verifikasi pesan masuk ke Discord.

---

## 18. Catatan Akademis

Penggunaan Discord webhook dapat dijelaskan sebagai REST-based IoT telemetry endpoint. MQTT bukan satu-satunya protokol IoT. HTTP/REST lazim dipakai pada IoT gateway, cloud telemetry, webhook notification, dan serverless integration.

Kalimat laporan:

> Sistem telemetri IoT pada penelitian ini menggunakan protokol HTTP POST berbasis webhook. ESP32 mengirimkan metrik penjadwalan ke Discord sebagai cloud notification endpoint, sehingga hasil eksekusi scheduler dapat dipantau secara real-time tanpa membutuhkan MQTT broker.
