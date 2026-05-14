#include <Arduino.h>
#include <unity.h>
#include "../src/tinyml/quantum_predictor.h"
#include "../src/utils/config.h"

// ============================================
// Unit Test: TinyML Quantum Predictor
// ============================================

void test_predictor_init() {
    QuantumPredictor::init();
    TEST_ASSERT_TRUE(QuantumPredictor::isReady());
}

void test_predictor_returns_valid_range() {
    QuantumPredictor::init();
    
    // Input khas: 5 proses aktif, median=7, mean=8, max=14
    float features[4] = {5.0f, 7.0f, 8.0f, 14.0f};
    int predicted = QuantumPredictor::predict(features);
    
    // Prediksi harus reasonable (> 0)
    TEST_ASSERT_GREATER_THAN(0, predicted);
}

void test_predictor_placeholder_matches_formula() {
    // Placeholder model seharusnya mengembalikan (median + mean) / 2
    QuantumPredictor::init();
    
    float features[4] = {3.0f, 6.0f, 8.0f, 12.0f};
    int predicted = QuantumPredictor::predict(features);
    
    // (6 + 8) / 2 = 7
    TEST_ASSERT_EQUAL(7, predicted);
}

void test_predictor_edge_case_single_process() {
    QuantumPredictor::init();
    
    // 1 proses, median=mean=max=5
    float features[4] = {1.0f, 5.0f, 5.0f, 5.0f};
    int predicted = QuantumPredictor::predict(features);
    
    // (5 + 5) / 2 = 5
    TEST_ASSERT_EQUAL(5, predicted);
}

void setup() {
    delay(2000);
    UNITY_BEGIN();
    
    RUN_TEST(test_predictor_init);
    RUN_TEST(test_predictor_returns_valid_range);
    RUN_TEST(test_predictor_placeholder_matches_formula);
    RUN_TEST(test_predictor_edge_case_single_process);
    
    UNITY_END();
}

void loop() {}
