#!/usr/bin/env python3
"""
simulator.py — AORR Scheduler Simulator (Python)

Menjalankan algoritma AORR yang identik dengan firmware ESP32
dan menghasilkan event JSON dengan delay antar event untuk
mensimulasikan output real-time dari serial monitor.

Output: JSON events ke stdout (sama format dengan firmware)
"""

import json
import math
import time
import sys

# ============================================
# Dataset Baseline P1-P10
# ============================================
PROCESSES = [
    {"name": "P1",  "burst": 6,  "arrival": 0},
    {"name": "P2",  "burst": 8,  "arrival": 1},
    {"name": "P3",  "burst": 7,  "arrival": 2},
    {"name": "P4",  "burst": 3,  "arrival": 3},
    {"name": "P5",  "burst": 10, "arrival": 4},
    {"name": "P6",  "burst": 9,  "arrival": 5},
    {"name": "P7",  "burst": 9,  "arrival": 6},
    {"name": "P8",  "burst": 3,  "arrival": 7},
    {"name": "P9",  "burst": 13, "arrival": 8},
    {"name": "P10", "burst": 14, "arrival": 9},
]

MIN_QUANTUM = 2
MAX_QUANTUM = 8


def calculate_quantum(remaining_times):
    """Hitung quantum dinamis: constrain((median + mean) / 2, MIN, MAX)"""
    if not remaining_times:
        return 0
    rt = sorted(remaining_times)
    n = len(rt)

    # Median
    if n % 2 == 0:
        median = (rt[n // 2 - 1] + rt[n // 2]) // 2
    else:
        median = rt[n // 2]

    # Mean (ceil division, sama seperti di C++)
    mean = (sum(rt) + n - 1) // n

    quantum = max(MIN_QUANTUM, min(MAX_QUANTUM, (median + mean) // 2))
    return quantum


def simulate_classic_rr(processes, fixed_quantum=4):
    """Simulasi Round Robin klasik untuk perbandingan."""
    procs = [dict(p, remaining=p["burst"], ct=0, tat=0, wt=0) for p in processes]
    current_time = 0
    context_switches = 0

    while any(p["remaining"] > 0 for p in procs):
        active = [p for p in procs if p["remaining"] > 0 and p["arrival"] <= current_time]

        if not active:
            future = [p for p in procs if p["remaining"] > 0]
            if not future:
                break
            current_time = min(p["arrival"] for p in future)
            continue

        for p in active:
            if p["remaining"] <= 0:
                continue
            exec_time = min(fixed_quantum, p["remaining"])
            p["remaining"] -= exec_time
            current_time += exec_time
            context_switches += 1

            if p["remaining"] <= 0:
                p["ct"] = current_time
                p["tat"] = p["ct"] - p["arrival"]
                p["wt"] = p["tat"] - p["burst"]

    results = {p["name"]: {"ct": p["ct"], "tat": p["tat"], "wt": p["wt"]} for p in procs}
    awt = sum(p["wt"] for p in procs) / len(procs)
    att = sum(p["tat"] for p in procs) / len(procs)

    return {
        "results": results,
        "awt": round(awt, 2),
        "att": round(att, 2),
        "total_time": current_time,
        "context_switches": context_switches,
    }


def run_simulation(delay_ms=200, callback=None):
    """
    Jalankan simulasi AORR dan emit JSON events.

    Args:
        delay_ms: Delay antar event dalam milidetik
        callback: Fungsi yang dipanggil dengan setiap event JSON string.
                  Jika None, print ke stdout.
    """
    def emit(event_dict):
        json_str = json.dumps(event_dict)
        if callback:
            callback(json_str)
        else:
            print(f"@JSON:{json_str}", flush=True)
        time.sleep(delay_ms / 1000.0)

    procs = [dict(p, remaining=p["burst"], ct=0, tat=0, wt=0) for p in PROCESSES]
    current_time = 0
    context_switches = 0
    round_number = 0

    # --- INIT event ---
    emit({
        "event": "INIT",
        "mode": "Formula",
        "processes": [{"name": p["name"], "burst": p["burst"], "arrival": p["arrival"]}
                      for p in procs]
    })

    # --- Simulasi Round Robin Klasik (untuk perbandingan) ---
    rr_classic = simulate_classic_rr(PROCESSES, fixed_quantum=4)
    emit({
        "event": "RR_CLASSIC",
        **rr_classic
    })

    # --- Jalankan AORR ---
    while any(p["remaining"] > 0 for p in procs):
        active_remaining = [p["remaining"] for p in procs
                           if p["remaining"] > 0 and p["arrival"] <= current_time]

        if not active_remaining:
            future = [p for p in procs if p["remaining"] > 0]
            if not future:
                break
            current_time = min(p["arrival"] for p in future)
            continue

        quantum = calculate_quantum(active_remaining)
        bonus = int(math.sqrt(quantum))
        round_number += 1

        # --- ROUND event ---
        emit({
            "event": "ROUND",
            "round": round_number,
            "quantum": quantum,
            "bonus": bonus,
            "time": current_time,
        })

        for p in procs:
            if p["remaining"] <= 0 or p["arrival"] > current_time:
                continue

            exec_time = min(quantum + bonus, p["remaining"])
            start_exec = current_time

            p["remaining"] -= exec_time
            current_time += exec_time
            context_switches += 1

            # --- EXEC event ---
            emit({
                "event": "EXEC",
                "name": p["name"],
                "exec": exec_time,
                "start": start_exec,
                "end": current_time,
                "remaining": p["remaining"],
                "burst": p["burst"],
                "round": round_number,
            })

            # Proses selesai?
            if p["remaining"] <= 0:
                p["ct"] = current_time
                p["tat"] = p["ct"] - p["arrival"]
                p["wt"] = p["tat"] - p["burst"]

                # --- DONE event ---
                emit({
                    "event": "DONE",
                    "name": p["name"],
                    "ct": p["ct"],
                    "tat": p["tat"],
                    "wt": p["wt"],
                })

    # --- SUMMARY event ---
    n = len(procs)
    awt = sum(p["wt"] for p in procs) / n
    att = sum(p["tat"] for p in procs) / n

    emit({
        "event": "SUMMARY",
        "awt": round(awt, 2),
        "att": round(att, 2),
        "total_time": current_time,
        "context_switches": context_switches,
        "rounds": round_number,
    })

    return {
        "awt": round(awt, 2),
        "att": round(att, 2),
        "total_time": current_time,
        "context_switches": context_switches,
    }


if __name__ == "__main__":
    delay = 200
    if len(sys.argv) > 1:
        try:
            delay = int(sys.argv[1])
        except ValueError:
            pass

    print(f"[Simulator] Running AORR simulation (delay={delay}ms)...", file=sys.stderr)
    result = run_simulation(delay_ms=delay)
    print(f"\n[Simulator] Done. AWT={result['awt']}, ATT={result['att']}", file=sys.stderr)
