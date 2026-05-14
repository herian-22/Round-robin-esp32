#ifndef METRICS_H
#define METRICS_H

// ============================================
// Scheduler Metrics — Statistik performa per batch
// ============================================

struct SchedulerMetrics {
  float avgWaitingTime;       // Rata-rata Waiting Time (AWT)
  float avgTurnaroundTime;    // Rata-rata Turnaround Time (ATT)
  int totalTime;              // Total waktu simulasi (ms)
  int contextSwitchCount;     // Jumlah context switch
  int batchId;                // ID batch (untuk multi-batch experiment)
};

#endif // METRICS_H
