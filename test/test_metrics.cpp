#include <Arduino.h>
#include <unity.h>
#include "../src/scheduler/scheduler.h"
#include "../src/scheduler/metrics.h"
#include "../src/utils/config.h"

// ============================================
// Unit Test: Metrics Calculation (CT, TAT, WT)
// ============================================

void test_metrics_struct_init() {
    SchedulerMetrics m = {0};
    TEST_ASSERT_EQUAL_FLOAT(0.0f, m.avgWaitingTime);
    TEST_ASSERT_EQUAL_FLOAT(0.0f, m.avgTurnaroundTime);
    TEST_ASSERT_EQUAL(0, m.totalTime);
    TEST_ASSERT_EQUAL(0, m.contextSwitchCount);
    TEST_ASSERT_EQUAL(0, m.batchId);
}

void test_scheduler_baseline_results() {
    // Jalankan scheduler pada dataset baseline dan verifikasi metrik
    std::vector<Process> pList = initBaselineProcesses();
    int currentTime = 0;
    
    // Jalankan scheduler dalam mode formula
    runScheduler(pList, currentTime, false);
    
    // Semua proses harus selesai
    TEST_ASSERT_FALSE(hasUnfinishedProcess(pList));
    
    // Hitung AWT dan ATT
    float totalWT = 0, totalTAT = 0;
    for (const auto& p : pList) {
        totalWT += p.waitingTime;
        totalTAT += p.turnaroundTime;
        
        // CT harus > 0 untuk semua proses
        TEST_ASSERT_GREATER_THAN(0, p.completionTime);
        
        // TAT = CT - AT, harus > 0
        TEST_ASSERT_EQUAL(p.completionTime - p.arrivalTime, p.turnaroundTime);
        
        // WT = TAT - BT, harus >= 0
        TEST_ASSERT_EQUAL(p.turnaroundTime - p.burstTime, p.waitingTime);
        TEST_ASSERT_GREATER_OR_EQUAL(0, p.waitingTime);
    }
    
    float awt = totalWT / pList.size();
    float att = totalTAT / pList.size();
    
    // Total time harus > 0
    TEST_ASSERT_GREATER_THAN(0, currentTime);
    
    // Log hasil untuk verifikasi manual
    Serial.printf("AWT = %.2f, ATT = %.2f, Total = %d\n", awt, att, currentTime);
}

void test_tat_equals_ct_minus_at() {
    // Properti fundamental: TAT = CT - AT
    Process p = {"TestP", 10, 0, 3, 15, 0, 0};
    p.turnaroundTime = p.completionTime - p.arrivalTime;
    p.waitingTime = p.turnaroundTime - p.burstTime;
    
    TEST_ASSERT_EQUAL(12, p.turnaroundTime);  // 15 - 3
    TEST_ASSERT_EQUAL(2, p.waitingTime);      // 12 - 10
}

void test_wt_equals_tat_minus_bt() {
    // Properti fundamental: WT = TAT - BT
    Process p = {"TestP", 5, 0, 0, 10, 0, 0};
    p.turnaroundTime = p.completionTime - p.arrivalTime;  // 10 - 0 = 10
    p.waitingTime = p.turnaroundTime - p.burstTime;        // 10 - 5 = 5
    
    TEST_ASSERT_EQUAL(10, p.turnaroundTime);
    TEST_ASSERT_EQUAL(5, p.waitingTime);
}

void setup() {
    delay(2000);
    Serial.begin(115200);
    
    UNITY_BEGIN();
    
    RUN_TEST(test_metrics_struct_init);
    RUN_TEST(test_scheduler_baseline_results);
    RUN_TEST(test_tat_equals_ct_minus_at);
    RUN_TEST(test_wt_equals_tat_minus_bt);
    
    UNITY_END();
}

void loop() {}
