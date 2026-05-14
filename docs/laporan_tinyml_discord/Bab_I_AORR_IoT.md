**BAB I**

**PENDAHULUAN**

### 1.1 Latar Belakang

Penjadwalan proses merupakan komponen fundamental dalam sistem operasi yang menentukan urutan dan durasi eksekusi setiap proses pada unit pemrosesan sentral (CPU). Kualitas algoritma penjadwalan berdampak langsung terhadap responsivitas sistem, *throughput*, dan efisiensi penggunaan sumber daya komputasi. Di antara berbagai pendekatan yang telah dikembangkan, *Round Robin* (RR) klasik menjadi salah satu yang paling banyak digunakan karena sifatnya yang adil dan deterministik: setiap proses mendapat jatah eksekusi sebesar nilai *quantum* tetap, kemudian dikembalikan ke antrian apabila belum selesai. Meskipun sederhana, pemilihan nilai *quantum* yang tidak tepat menimbulkan masalah serius — *quantum* terlalu kecil memperbanyak *context switch* dan meningkatkan *overhead*, sedangkan *quantum* terlalu besar mendegradasi sistem menjadi menyerupai *First-Come First-Served* (FCFS) yang menurunkan responsivitas terhadap proses-proses pendek.

Sejumlah penelitian telah mengusulkan varian *Round Robin* dengan *quantum* dinamis untuk mengatasi keterbatasan tersebut. Penelitian-penelitian terdahulu menunjukkan bahwa penyesuaian *quantum* berdasarkan karakteristik proses aktif dapat menurunkan *Average Waiting Time* (AWT) dan *Average Turnaround Time* (ATT) dibandingkan RR klasik. Namun, sebagian besar pendekatan masih menggunakan statistik tunggal seperti *mean* saja atau *median* saja, sehingga rentan terhadap distribusi *burst time* yang heterogen. Selain itu, mayoritas eksperimen masih dilakukan dalam lingkungan simulasi komputer konvensional atau *cloud computing*, belum banyak yang divalidasi secara langsung pada perangkat *embedded system* dengan sumber daya terbatas.

Untuk mengatasi keterbatasan tersebut, penelitian ini mengembangkan *Adaptive Optimized Round Robin* (AORR) yang menggunakan *quantum* dinamis hasil kombinasi *median* dan *mean* sisa waktu eksekusi seluruh proses aktif dalam antrian. Secara matematis, nilai *quantum* AORR dinyatakan sebagai Q = constrain(floor((median + mean) / 2), 2, 8), dengan waktu eksekusi setiap proses diperluas oleh *completion bonus* sebesar floor(sqrt(Q)) sehingga proses-proses berukuran kecil dapat diselesaikan lebih cepat dan fragmentasi eksekusi dapat ditekan. Pendekatan ini lebih robust terhadap distribusi *burst time* yang beragam karena menggabungkan ketahanan statistik *median* terhadap *outlier* dengan sensitivitas *mean* terhadap beban total sistem.

Seiring berkembangnya paradigma *Internet of Things* (IoT), implementasi algoritma penjadwalan pada perangkat mikrokontroler bertenaga rendah menjadi semakin relevan. ESP32 merupakan *System-on-Chip* (SoC) produksi Espressif Systems yang dilengkapi prosesor dual-core Xtensa LX6, Wi-Fi, dan Bluetooth terintegrasi, sehingga cocok untuk eksperimen komputasi *edge*. Dengan dukungan Arduino dan FreeRTOS, ESP32 dapat menjalankan logika penjadwalan, komunikasi jaringan, dan antarmuka lokal secara bersamaan. Hal ini menjadikan ESP32 sebagai platform yang layak untuk menguji kelayakan algoritma AORR dalam kondisi sumber daya memori dan flash yang lebih ketat dibandingkan komputer umum.

Perkembangan *TinyML* membuka peluang baru dalam integrasi kecerdasan buatan pada perangkat *edge*. TinyML memungkinkan model *machine learning* berukuran kecil dieksekusi langsung pada mikrokontroler dengan konsumsi daya rendah, tanpa ketergantungan pada server eksternal saat inferensi. Dalam penelitian ini, TinyML dimanfaatkan untuk memprediksi nilai *quantum* optimal berdasarkan *state scheduler* aktif, yaitu jumlah proses aktif, median *remaining time*, mean *remaining time*, dan nilai maksimum *remaining time*. Dengan demikian, sistem tidak hanya menjalankan formula baseline, tetapi juga menyiapkan jalur menuju *scheduler* adaptif berbasis pembelajaran mesin yang dapat dieksekusi langsung di perangkat.

Dari sisi telemetri, pengiriman metrik hasil eksekusi *scheduler* ke layanan eksternal merupakan komponen penting dalam ekosistem IoT. Pada banyak penelitian IoT, protokol MQTT dipakai sebagai standar karena sifatnya yang ringan dan berbasis *publish-subscribe*. Namun, pada lingkungan simulasi seperti Wokwi, konfigurasi broker MQTT membutuhkan infrastruktur tambahan seperti *broker*, *topic*, dan *port forwarding*. Untuk menyederhanakan implementasi tanpa menghilangkan karakteristik IoT, penelitian ini menggunakan Discord Webhook berbasis HTTP POST sebagai kanal telemetri. Pendekatan ini tetap memenuhi pola IoT karena perangkat ESP32 sebagai *edge device* mengirim data hasil eksekusi ke endpoint cloud melalui jaringan Wi-Fi, lalu hasil dapat dipantau secara jarak jauh pada kanal Discord.

Berdasarkan kajian literatur dan kebutuhan sistem, terdapat dua celah metodologis utama. Pertama, belum banyak penelitian yang mengimplementasikan dan memvalidasi AORR dengan *quantum* dinamis secara langsung pada mikrokontroler ESP32. Kedua, integrasi prediksi *quantum* berbasis TinyML, telemetri IoT berbasis webhook, dan eksekusi *scheduler* pada satu perangkat yang sama masih jarang dibahas secara terpadu. Oleh karena itu, *novelty* penelitian ini terletak pada integrasi tiga komponen sekaligus — AORR dengan *dynamic quantum*, TinyML *quantum predictor* berbasis TensorFlow Lite Micro, dan telemetri IoT berbasis Discord Webhook — dalam satu sistem terpadu yang diimplementasikan dan divalidasi pada ESP32 DevKit V1 menggunakan simulator Wokwi.

### 1.2 Rumusan Masalah

Berdasarkan latar belakang yang telah dipaparkan, penelitian ini merumuskan permasalahan sebagai berikut:

1. Bagaimana mengimplementasikan algoritma *Adaptive Optimized Round Robin* (AORR) dengan *quantum* dinamis pada mikrokontroler ESP32 DevKit V1 menggunakan *framework* Arduino via PlatformIO dan memvalidasinya pada simulator Wokwi?
2. Bagaimana membangun *pipeline* TinyML *quantum predictor* berbasis TensorFlow Lite Micro yang mampu memprediksi nilai *quantum* optimal berdasarkan *state scheduler* aktif secara *real-time* pada perangkat ESP32?
3. Bagaimana mengintegrasikan telemetri IoT berbasis Discord Webhook sebagai mekanisme pengiriman metrik hasil eksekusi *scheduler* dari ESP32 ke layanan eksternal dalam lingkungan simulasi Wokwi?
4. Bagaimana performa sistem AORR-IoT yang telah dibangun, ditinjau dari metrik AWT, ATT, jumlah *context switch*, serta akurasi model TinyML pada dua skenario dataset yang berbeda?

### 1.3 Batasan Masalah

Untuk menjaga fokus penelitian, ruang lingkup dibatasi pada hal-hal berikut:

1. Platform yang digunakan adalah ESP32 DevKit V1 dengan *framework* Arduino melalui PlatformIO, dan validasi dilakukan sepenuhnya pada simulator Wokwi tanpa pengujian pada perangkat keras fisik.
2. Dataset TinyML yang digunakan merupakan dataset sintetis yang dibangkitkan dari hasil simulasi *scheduler* AORR, bukan dataset sensor fisik dari lingkungan nyata, karena permasalahan yang dipelajari adalah prediksi *quantum* penjadwalan, bukan pembacaan sensor.
3. Nilai *quantum* dibatasi dalam rentang 2 hingga 8 ms sesuai formula AORR, dan model TinyML diklasifikasikan ke dalam 7 kelas *quantum* (Q2–Q8) dengan arsitektur jaringan saraf tiruan dangkal: Dense(16, ReLU) – Dense(16, ReLU) – Dense(7, Softmax).
4. Telemetri IoT hanya menggunakan Discord Webhook berbasis HTTP POST dan tidak mencakup implementasi MQTT, CoAP, maupun protokol IoT lainnya.
5. Dataset baseline yang digunakan untuk evaluasi *scheduler* terbatas pada sepuluh proses (P1–P10) dengan *burst time* yang telah ditentukan, karena penelitian ini berfokus pada validasi fungsional sistem, bukan pada skalabilitas penjadwalan skala besar.

### 1.4 Tujuan Penelitian

Tujuan yang ingin dicapai dalam penelitian ini adalah sebagai berikut:

1. Mengimplementasikan algoritma AORR dengan mekanisme *quantum* dinamis pada ESP32 DevKit V1 dan memvalidasi hasil eksekusinya, mencakup AWT, ATT, jumlah *context switch*, dan total waktu menggunakan simulator Wokwi.
2. Membangun *pipeline* TinyML secara menyeluruh — mulai dari pembangkitan dataset sintetis, pelatihan model, konversi ke format TensorFlow Lite Micro, hingga inferensi *real-time* pada ESP32 — untuk memprediksi nilai *quantum* optimal berdasarkan *state scheduler* aktif.
3. Mengimplementasikan modul telemetri IoT berbasis Discord Webhook yang mengirimkan metrik hasil eksekusi *scheduler* secara otomatis ke kanal Discord setiap kali proses selesai dan pada akhir seluruh siklus penjadwalan.
4. Mengevaluasi performa sistem secara komprehensif, mencakup metrik penjadwalan baseline P1–P10, akurasi model TinyML pada skenario dataset formula deterministik maupun dataset *bruteforce 1-step lookahead*, serta penggunaan sumber daya perangkat (RAM dan Flash) pada ESP32.

### 1.5 Manfaat Penelitian

Secara teoritis, penelitian ini berkontribusi pada pengembangan metodologi penjadwalan adaptif berbasis *machine learning* pada perangkat *edge* terkonstrain, khususnya dengan mendemonstrasikan bahwa prediksi *quantum* berbasis TinyML dapat diintegrasikan ke dalam siklus AORR secara teknis terverifikasi pada mikrokontroler ESP32. Penelitian ini juga mengisi gap literatur terkait perbandingan dua paradigma pelabelan dataset — formula deterministik dan *bruteforce 1-step lookahead* — yang memberikan perspektif baru mengenai kompleksitas prediksi *quantum* adaptif sebagai dasar pengembangan pendekatan *multi-step* di masa mendatang.

Secara praktis, *pipeline* TinyML yang dibangun dari nol dalam penelitian ini — mulai dari pembangkitan dataset, pelatihan, konversi, hingga inferensi *on-device* — dapat menjadi *template* yang direplikasi untuk berbagai kasus implementasi *machine learning* pada perangkat *edge* lainnya. Selain itu, penggunaan Discord Webhook sebagai kanal telemetri menyediakan solusi monitoring IoT yang ekonomis dan mudah dikonfigurasi untuk lingkungan pengembangan dan simulasi ketika infrastruktur *broker* belum tersedia.
