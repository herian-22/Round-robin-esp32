#ifndef QUANTUM_PREDICTOR_H
#define QUANTUM_PREDICTOR_H

// ============================================
// TinyML Quantum Predictor — Interface
//
// Memprediksi quantum optimal berdasarkan fitur state scheduler.
// Input: float[4] = {n_active, median_remaining, mean_remaining, max_remaining}
// Output: quantum (integer, belum di-constrain)
// ============================================

class QuantumPredictor {
public:
  // Inisialisasi model TFLite Micro. Panggil sekali di setup().
  static void init();

  // Prediksi quantum dari 4 fitur input.
  // Return: quantum integer (caller harus constrain ke [MIN, MAX]).
  static int predict(float features[4]);

  // Cek apakah predictor sudah diinisialisasi.
  static bool isReady();
};

#endif // QUANTUM_PREDICTOR_H
