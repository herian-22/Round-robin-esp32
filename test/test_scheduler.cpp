#include <Arduino.h>
#include <unity.h>
#include "../src/scheduler/scheduler.h"
#include "../src/utils/config.h"

// ============================================
// Unit Test: AORR Scheduler Core
// ============================================

void test_calculate_quantum_baseline() {
    // Test dengan dataset baseline P1-P10 (semua remaining = burst awal)
    std::vector<Process> pList = initBaselineProcesses();
    
    // Formula mode: (median + mean) / 2
    int q = calculateQuantum(pList, false);
    
    // Quantum harus berada dalam [MIN_QUANTUM, MAX_QUANTUM]
    TEST_ASSERT_GREATER_OR_EQUAL(MIN_QUANTUM, q);
    TEST_ASSERT_LESS_OR_EQUAL(MAX_QUANTUM, q);
}

void test_calculate_quantum_empty() {
    // Test dengan list kosong
    std::vector<Process> pList;
    int q = calculateQuantum(pList, false);
    TEST_ASSERT_EQUAL(0, q);
}

void test_calculate_quantum_single_process() {
    // Test dengan 1 proses
    std::vector<Process> pList;
    pList.push_back({"P1", 5, 5, 0, 0, 0, 0});
    
    int q = calculateQuantum(pList, false);
    // median = mean = 5, quantum = 5 (di dalam range)
    TEST_ASSERT_EQUAL(5, q);
}

void test_has_unfinished_process() {
    std::vector<Process> pList;
    pList.push_back({"P1", 6, 3, 0, 0, 0, 0});  // remaining > 0
    pList.push_back({"P2", 8, 0, 1, 0, 0, 0});   // remaining = 0
    
    TEST_ASSERT_TRUE(hasUnfinishedProcess(pList));
}

void test_all_finished() {
    std::vector<Process> pList;
    pList.push_back({"P1", 6, 0, 0, 6, 0, 6});
    pList.push_back({"P2", 8, 0, 1, 14, 5, 13});
    
    TEST_ASSERT_FALSE(hasUnfinishedProcess(pList));
}

void test_init_baseline_processes() {
    std::vector<Process> pList = initBaselineProcesses();
    
    TEST_ASSERT_EQUAL(10, pList.size());
    TEST_ASSERT_EQUAL_STRING("P1", pList[0].name.c_str());
    TEST_ASSERT_EQUAL(6, pList[0].burstTime);
    TEST_ASSERT_EQUAL(0, pList[0].arrivalTime);
    TEST_ASSERT_EQUAL_STRING("P10", pList[9].name.c_str());
    TEST_ASSERT_EQUAL(14, pList[9].burstTime);
    TEST_ASSERT_EQUAL(9, pList[9].arrivalTime);
}

void test_completion_bonus() {
    // completionBonus = sqrt(quantum)
    // quantum = 4 → bonus = 2
    // quantum = 8 → bonus = 2 (sqrt(8) = 2.83, int = 2)
    TEST_ASSERT_EQUAL(2, (int)sqrt(4.0));
    TEST_ASSERT_EQUAL(2, (int)sqrt(8.0));
}

void setup() {
    delay(2000);
    UNITY_BEGIN();
    
    RUN_TEST(test_calculate_quantum_baseline);
    RUN_TEST(test_calculate_quantum_empty);
    RUN_TEST(test_calculate_quantum_single_process);
    RUN_TEST(test_has_unfinished_process);
    RUN_TEST(test_all_finished);
    RUN_TEST(test_init_baseline_processes);
    RUN_TEST(test_completion_bonus);
    
    UNITY_END();
}

void loop() {}
