#include "scheduler.h"
#include "quantum_predictor.h"
#include "config.h"
#include "logger.h"
#include <algorithm>
#include <cmath>

// ============================================
// calculateQuantum() — Inti penentuan quantum dinamis
//
// Mode formula (baseline):
//   quantum = constrain((median + mean) / 2, MIN, MAX)
//
// Mode TinyML:
//   Input features[4] = {n_active, median, mean, max_remaining}
//   Output: quantum dari model predictor, di-constrain ke [MIN, MAX]
// ============================================
int calculateQuantum(const std::vector<Process>& pList, bool useTinyML) {
  std::vector<int> rt;
  for (const auto& p : pList) {
    if (p.remainingTime > 0) {
      rt.push_back(p.remainingTime);
    }
  }

  if (rt.empty()) return 0;
  std::sort(rt.begin(), rt.end());

  int count = rt.size();

  // Hitung median
  int median;
  if (count % 2 == 0) {
    median = (rt[count / 2 - 1] + rt[count / 2]) / 2;
  } else {
    median = rt[count / 2];
  }

  // Hitung mean (ceil division)
  int mean = 0;
  for (int r : rt) mean += r;
  mean = (mean + count - 1) / count;

  if (useTinyML) {
    // Gunakan TinyML predictor
    float features[4] = {
      (float)count,
      (float)median,
      (float)mean,
      (float)rt.back()  // max_remaining
    };
    int predicted = QuantumPredictor::predict(features);
    int q = constrain(predicted, MIN_QUANTUM, MAX_QUANTUM);
    LOG_D("TinyML Quantum: predicted=%d, constrained=%d (n=%d, med=%d, mean=%d, max=%d)",
          predicted, q, count, median, mean, rt.back());
    return q;
  }

  // Fallback ke formula baseline
  int q = constrain((median + mean) / 2, MIN_QUANTUM, MAX_QUANTUM);
  LOG_D("Formula Quantum: %d (med=%d, mean=%d)", q, median, mean);
  return q;
}

// ============================================
// hasUnfinishedProcess() — Cek apakah ada proses yang belum selesai
// ============================================
bool hasUnfinishedProcess(const std::vector<Process>& pList) {
  for (const auto& p : pList) {
    if (p.remainingTime > 0) return true;
  }
  return false;
}

// ============================================
// initBaselineProcesses() — Dataset referensi P1–P10
// Harus menghasilkan output identik dengan laporan simulasi.
// ============================================
std::vector<Process> initBaselineProcesses() {
  std::vector<Process> pList;
  //                    name  burst  remaining  arrival  CT  WT  TAT
  pList.push_back({"P1",   6,  6,  0, 0, 0, 0});
  pList.push_back({"P2",   8,  8,  1, 0, 0, 0});
  pList.push_back({"P3",   7,  7,  2, 0, 0, 0});
  pList.push_back({"P4",   3,  3,  3, 0, 0, 0});
  pList.push_back({"P5",  10, 10,  4, 0, 0, 0});
  pList.push_back({"P6",   9,  9,  5, 0, 0, 0});
  pList.push_back({"P7",   9,  9,  6, 0, 0, 0});
  pList.push_back({"P8",   3,  3,  7, 0, 0, 0});
  pList.push_back({"P9",  13, 13,  8, 0, 0, 0});
  pList.push_back({"P10", 14, 14,  9, 0, 0, 0});
  return pList;
}

// ============================================
// runScheduler() — Eksekusi AORR Scheduler
//
// Algoritma:
// 1. Hitung quantum dinamis dari proses yang aktif
// 2. Iterasi circular melalui ready queue
// 3. Eksekusi tiap proses selama min(quantum + bonus, remainingTime)
// 4. Update completionTime, turnaroundTime, waitingTime saat selesai
// ============================================
void runScheduler(std::vector<Process>& pList, int& currentTime, bool useTinyML) {
  LOG_I("=== AORR Scheduler Started (mode: %s) ===", useTinyML ? "TinyML" : "Formula");
  LOG_I("Jumlah proses: %d", pList.size());

  while (hasUnfinishedProcess(pList)) {
    // Hitung quantum untuk giliran ini
    int quantum = calculateQuantum(pList, useTinyML);
    if (quantum == 0) break;

    // Hitung completion bonus: sqrt(quantum) — fitur kunci AORR
    int completionBonus = (int)sqrt((double)quantum);

    LOG_D("--- Giliran baru: quantum=%d, bonus=%d, time=%d ---", quantum, completionBonus, currentTime);

    // Iterasi circular melalui semua proses
    for (size_t i = 0; i < pList.size(); i++) {
      Process& p = pList[i];

      // Skip proses yang belum arrive atau sudah selesai
      if (p.remainingTime <= 0 || p.arrivalTime > currentTime) continue;

      // Tentukan waktu eksekusi: quantum + bonus, tapi tidak melebihi remaining
      int execTime = quantum + completionBonus;
      if (execTime > p.remainingTime) {
        execTime = p.remainingTime;
      }

      // Eksekusi proses
      p.remainingTime -= execTime;
      currentTime += execTime;

      LOG_D("Exec %s: execTime=%d, remaining=%d, currentTime=%d",
            p.name.c_str(), execTime, p.remainingTime, currentTime);

      // Proses selesai?
      if (p.remainingTime <= 0) {
        p.completionTime = currentTime;
        p.turnaroundTime = p.completionTime - p.arrivalTime;
        p.waitingTime = p.turnaroundTime - p.burstTime;

        LOG_I("[OK] %s selesai: CT=%d, TAT=%d, WT=%d",
              p.name.c_str(), p.completionTime, p.turnaroundTime, p.waitingTime);
      }
    }
  }

  LOG_I("=== AORR Scheduler Finished. Total time: %d ms ===", currentTime);
}
