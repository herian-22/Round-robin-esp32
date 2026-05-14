#ifndef SCHEDULER_H
#define SCHEDULER_H

#include <Arduino.h>
#include <vector>

// ============================================
// AORR Scheduler — Struct & Function Declarations
// ============================================

// Representasi satu proses dalam antrian scheduler
struct Process {
  String name;           // Nama proses (e.g., "P1", "P2")
  int burstTime;         // Waktu burst asli (ms)
  int remainingTime;     // Sisa waktu eksekusi (ms)
  int arrivalTime;       // Waktu kedatangan (ms)
  int completionTime;    // Waktu penyelesaian (CT) — diisi saat selesai
  int waitingTime;       // Waiting time (WT) = TAT - BT
  int turnaroundTime;    // Turnaround time (TAT) = CT - AT
};

// Menghitung quantum dinamis dari daftar proses aktif.
// useTinyML=true → gunakan TinyML predictor, false → formula baseline.
// Return: quantum integer di-constrain ke [MIN_QUANTUM, MAX_QUANTUM].
int calculateQuantum(const std::vector<Process>& pList, bool useTinyML);

// Mengecek apakah masih ada proses yang belum selesai.
// Return: true jika ada proses dengan remainingTime > 0.
bool hasUnfinishedProcess(const std::vector<Process>& pList);

// Inisialisasi dataset proses baseline P1–P10 sesuai laporan.
// Return: vector berisi 10 proses dengan burst dan arrival time tetap.
std::vector<Process> initBaselineProcesses();

// Menjalankan scheduler AORR secara lengkap pada daftar proses.
// Mengisi completionTime, waitingTime, turnaroundTime setiap proses.
// currentTime: referensi waktu simulasi saat ini (di-update in-place).
void runScheduler(std::vector<Process>& pList, int& currentTime, bool useTinyML);

#endif // SCHEDULER_H
