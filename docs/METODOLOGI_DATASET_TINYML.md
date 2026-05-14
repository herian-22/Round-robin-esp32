# Metodologi Dataset TinyML Quantum Predictor

## 1. Sumber Data TinyML

Dataset TinyML pada proyek ini **tidak berasal dari datasheet sensor publik**. Dataset dibangkitkan sendiri (*self-generated synthetic dataset*) melalui simulasi scheduler AORR karena masalah yang dipelajari adalah **prediksi quantum scheduler**, bukan akuisisi sinyal sensor fisik.

Masalah prediksi:

```text
State scheduler aktif -> prediksi quantum optimal
```

Fitur input yang dipakai model:

1. `n_active` — jumlah proses aktif
2. `median_rem` — median remaining time
3. `mean_rem` — mean remaining time
4. `max_rem` — remaining time maksimum

Label target:

5. `optimal_quantum` — quantum target pada rentang 2–8 ms

Label target dibangkitkan dari formula baseline AORR:

```text
optimal_quantum = constrain((median_rem + mean_rem) / 2, 2, 8)
```

Dengan demikian, model TinyML dilatih untuk meniru kebijakan quantum baseline yang sudah tervalidasi.

---

## 2. Referensi Publik yang Digunakan

Karena tidak ada public dataset standar untuk prediksi dynamic quantum pada Adaptive Round Robin di ESP32, referensi publik yang dipakai adalah dokumentasi platform dan framework berikut:

### 2.1 ESP32 Datasheet
- ESP32 Series Datasheet  
  https://www.espressif.com/sites/default/files/documentation/esp32_datasheet_en.pdf

### 2.2 TensorFlow Lite for Microcontrollers
- TensorFlow Lite for Microcontrollers  
  https://www.tensorflow.org/lite/microcontrollers

### 2.3 Wokwi ESP32 DevKit V1
- Wokwi ESP32 DevKit V1  
  https://docs.wokwi.com/parts/wokwi-esp32-devkit-v1

### 2.4 Discord Webhook API
- Discord Developer Docs — Webhook Resource  
  https://discord.com/developers/docs/resources/webhook

### 2.5 Library Dokumentasi Pengolahan Data dan Training
- Scikit-learn Documentation  
  https://scikit-learn.org/stable/
- TensorFlow Keras Documentation  
  https://www.tensorflow.org/api_docs/python/tf/keras

---

## 3. Cara Olah Data

### 3.1 Pembangkitan Dataset

Dataset dibangkitkan dengan skrip:

```text
model_training/generate_training_data.py
```

Alur pembangkitan:

1. Tentukan jumlah proses acak per simulasi.
2. Generate burst time acak untuk tiap proses.
3. Tetapkan arrival time berurutan.
4. Simulasikan scheduler AORR.
5. Pada setiap giliran scheduler, ambil snapshot state aktif.
6. Hitung fitur `n_active`, `median_rem`, `mean_rem`, `max_rem`.
7. Hitung `optimal_quantum` sebagai label target.
8. Simpan seluruh snapshot ke file CSV.

Format output CSV:

```csv
n_active,median_rem,mean_rem,max_rem,optimal_quantum
10,8,9,14,8
2,3,4,4,3
5,6,7,10,6
```

---

### 3.2 Validasi Data

Setelah CSV dibangkitkan, data divalidasi dengan langkah berikut:

1. Cek nilai hilang (*missing values*)
2. Cek rentang fitur
3. Cek distribusi label `optimal_quantum`
4. Cek duplikasi baris bila perlu
5. Pastikan seluruh label berada pada rentang 2–8

Pemeriksaan minimum:

```python
import pandas as pd

df = pd.read_csv("training_data.csv")
print(df.isnull().sum())
print(df.describe())
print(df["optimal_quantum"].value_counts().sort_index())
```

---

### 3.3 Pemisahan Data

Dataset dipisah menjadi tiga subset:

- 70% training
- 15% validation
- 15% testing

Tujuan:

- **training** untuk melatih model
- **validation** untuk memantau generalisasi saat training
- **testing** untuk evaluasi final

Distribusi kelas dijaga dengan `stratify` agar label quantum tetap seimbang.

---

### 3.4 Normalisasi Fitur

Normalisasi dapat dilakukan agar skala fitur lebih seragam, terutama jika model yang dipakai adalah neural network.

Contoh:

```python
from sklearn.preprocessing import StandardScaler

scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_val_scaled = scaler.transform(X_val)
X_test_scaled = scaler.transform(X_test)
```

Jika ingin inferensi firmware lebih sederhana, model juga dapat dilatih tanpa normalisasi selama akurasinya masih memadai.

---

### 3.5 Training Model

Model TinyML dirancang ringan agar cocok untuk ESP32.

Input model:

```text
[n_active, median_rem, mean_rem, max_rem]
```

Output model:

```text
optimal_quantum
```

Terdapat dua pendekatan yang bisa dipakai:

1. **Regresi** — memprediksi nilai quantum langsung, lalu dibulatkan dan di-*constrain*
2. **Klasifikasi** — memprediksi kelas quantum 2–8

Untuk kebutuhan evaluasi akademik seperti confusion matrix, pendekatan **klasifikasi** lebih dianjurkan.

---

### 3.6 Evaluasi Model

Evaluasi minimum yang perlu dilaporkan:

1. Akurasi training
2. Akurasi validation
3. Akurasi testing
4. Precision
5. Recall
6. F1-score
7. Confusion matrix

Jika pendekatan regresi dipakai, evaluasi tambahan:

1. MAE
2. RMSE

---

### 3.7 Konversi ke TFLite

Setelah model memenuhi target evaluasi:

1. Simpan model hasil training
2. Konversi ke `.tflite`
3. Konversi `.tflite` ke C header
4. Embed ke firmware ESP32

Skrip terkait:

```text
model_training/train_quantum_model.py
model_training/convert_to_tflite.py
```

---

## 4. Jawaban Formal untuk Pertanyaan Dosen

### Q1. Jika menggunakan TinyML, datasheet-nya dari mana?

Jawaban:

> TinyML pada proyek ini tidak menggunakan datasheet sensor sebagai sumber data, karena model dipakai untuk memprediksi quantum scheduler, bukan membaca sinyal sensor fisik. Data model berasal dari dataset sintetis yang dibangkitkan sendiri melalui simulasi scheduler AORR.

### Q2. Jika public datasheet, sertakan linknya.

Jawaban:

> Tidak ada public dataset standar yang secara langsung merepresentasikan relasi state scheduler terhadap quantum optimal untuk kasus AORR di ESP32. Referensi publik yang digunakan adalah datasheet ESP32, dokumentasi TensorFlow Lite for Microcontrollers, dokumentasi Wokwi, dan dokumentasi Discord Webhook.

### Q3. Berikan cara olah datanya.

Jawaban:

> Data dibangkitkan melalui simulasi scheduler, disimpan ke CSV, divalidasi rentangnya, dibagi ke subset training/validation/testing, dinormalisasi bila perlu, dilatih menggunakan model ringan, dievaluasi menggunakan akurasi dan confusion matrix, lalu dikonversi ke TensorFlow Lite Micro untuk dijalankan di ESP32.
