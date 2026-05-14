#include "quantum_predictor.h"
#include "quantum_model.h"
#include "config.h"
#include "logger.h"
#include <cmath>

#if !MODEL_IS_PLACEHOLDER
#include <Chirale_TensorFlowLite.h>
#include "tensorflow/lite/micro/all_ops_resolver.h"
#include "tensorflow/lite/micro/micro_interpreter.h"
#include "tensorflow/lite/schema/schema_generated.h"

static const tflite::Model* model = nullptr;
static tflite::MicroInterpreter* interpreter = nullptr;
static uint8_t tensor_arena[TFLITE_ARENA_SIZE];
static tflite::AllOpsResolver resolver;
#endif

static bool predictor_ready = false;

// ============================================
// QuantumPredictor::init() — Inisialisasi model TFLite Micro
// ============================================
void QuantumPredictor::init() {
#if MODEL_IS_PLACEHOLDER
  LOG_W("TinyML: Menggunakan PLACEHOLDER model (formula fallback)");
  predictor_ready = true;
#else
  model = tflite::GetModel(g_model);
  if (model->version() != TFLITE_SCHEMA_VERSION) {
    LOG_E("TinyML: Model schema version mismatch! Expected %d, got %d",
          TFLITE_SCHEMA_VERSION, model->version());
    predictor_ready = false;
    return;
  }

  static tflite::MicroInterpreter static_interpreter(
      model, resolver, tensor_arena, TFLITE_ARENA_SIZE);
  interpreter = &static_interpreter;

  TfLiteStatus status = interpreter->AllocateTensors();
  if (status != kTfLiteOk) {
    LOG_E("TinyML: AllocateTensors() failed!");
    predictor_ready = false;
    return;
  }

  LOG_I("TinyML: Model loaded. Arena=%d bytes, Input=%d, Output=%d",
        TFLITE_ARENA_SIZE,
        interpreter->input(0)->bytes,
        interpreter->output(0)->bytes);
  predictor_ready = true;
#endif
}

// ============================================
// QuantumPredictor::predict() — Inferensi quantum dari 4 fitur
//
// Input: features[4] = {n_active, median_rem, mean_rem, max_rem}
// Output: quantum class (2-8)
// ============================================
int QuantumPredictor::predict(float features[4]) {
  if (!predictor_ready) return 5;  // Default quantum jika belum siap

#if MODEL_IS_PLACEHOLDER
  // Placeholder: gunakan formula (median + mean) / 2
  int median = (int)features[1];
  int mean   = (int)features[2];
  int predicted = (median + mean) / 2;
  LOG_D("TinyML Placeholder: predict(%d, %d, %d, %d) = %d",
        (int)features[0], median, mean, (int)features[3], predicted);
  return predicted;
#else
  // Set input tensor
  TfLiteTensor* input = interpreter->input(0);
  for (int i = 0; i < 4; i++) {
    input->data.f[i] = features[i];
  }

  // Invoke inference
  TfLiteStatus status = interpreter->Invoke();
  if (status != kTfLiteOk) {
    LOG_E("TinyML: Invoke() failed!");
    return 5;
  }

  // Get output — classification: 7 outputs (softmax), pick argmax
  TfLiteTensor* output = interpreter->output(0);
  int num_classes = output->dims->data[1];  // should be 7
  int best_class = 0;
  float best_score = output->data.f[0];

  for (int i = 1; i < num_classes; i++) {
    if (output->data.f[i] > best_score) {
      best_score = output->data.f[i];
      best_class = i;
    }
  }

  // Map class index back to quantum value: class 0 = Q2, class 6 = Q8
  int predicted = best_class + 2;

  LOG_D("TinyML: predict(%d, %d, %d, %d) = Q%d (conf=%.2f)",
        (int)features[0], (int)features[1], (int)features[2], (int)features[3],
        predicted, best_score);

  return predicted;
#endif
}

bool QuantumPredictor::isReady() {
  return predictor_ready;
}
