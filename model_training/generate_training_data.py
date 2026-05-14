#!/usr/bin/env python3
"""
generate_training_data.py — Generate Training Data untuk TinyML Quantum Predictor

Dataset dibangkitkan dari simulasi AORR scheduler.

Kolom output:
  n_active, median_rem, mean_rem, max_rem, optimal_quantum

Usage:
  python generate_training_data.py --iterations 1000 --output training_data.csv
"""

import argparse
import csv
import math
import random
from collections import Counter
from typing import Dict, List

MIN_QUANTUM = 2
MAX_QUANTUM = 8


def constrain(value: int, low: int, high: int) -> int:
    return max(low, min(high, value))


def feature_stats(remaining_times: List[int]):
    """Return median, mean ceil, max remaining."""
    rt = sorted(remaining_times)
    n = len(rt)
    if n % 2 == 0:
        median = (rt[n // 2 - 1] + rt[n // 2]) // 2
    else:
        median = rt[n // 2]
    mean = (sum(rt) + n - 1) // n  # ceil division, sama seperti firmware
    max_rem = rt[-1]
    return median, mean, max_rem


def calculate_quantum_formula(remaining_times: List[int]) -> int:
    """Label quantum baseline: constrain((median + mean) / 2, 2, 8)."""
    if not remaining_times:
        return 0
    median, mean, _ = feature_stats(remaining_times)
    return constrain((median + mean) // 2, MIN_QUANTUM, MAX_QUANTUM)


def calculate_quantum_bruteforce(remaining_times: List[int]) -> int:
    """Label quantum optimal via greedy 1-step lookahead.

    Untuk setiap kandidat quantum q, simulasikan eksekusi 1 round dari seluruh
    proses aktif dengan exec_time = min(q + floor(sqrt(q)), remaining).
    Pilih q yang memaksimalkan reward:
        reward = finished_in_round * 10 + reduction_ratio

    Tujuannya: label mencerminkan quantum yang paling banyak menuntaskan
    proses di round ini, lalu paling banyak mengurangi sisa beban.
    Label ini tidak selalu sama dengan formula baseline, sehingga model
    dipaksa belajar relasi fitur yang lebih kaya.
    """
    if not remaining_times:
        return 0

    best_q = MIN_QUANTUM
    best_score = float("-inf")

    for q in range(MIN_QUANTUM, MAX_QUANTUM + 1):
        bonus = int(math.sqrt(q))
        total_before = sum(remaining_times)
        finished = 0
        total_after = 0
        elapsed = 0
        for r in remaining_times:
            exec_time = min(q + bonus, r)
            new_rem = r - exec_time
            elapsed += exec_time
            total_after += new_rem
            if new_rem <= 0:
                finished += 1

        # Hindari divide by zero
        reduction_ratio = (total_before - total_after) / max(elapsed, 1)
        score = finished * 10.0 + reduction_ratio

        if score > best_score:
            best_score = score
            best_q = q

    return best_q


def simulate_scheduler(processes: List[Dict], label_mode: str = "formula") -> List[Dict]:
    """Jalankan simulasi AORR dan kumpulkan snapshot fitur per giliran."""
    snapshots = []
    current_time = 0
    procs = [dict(p) for p in processes]

    while any(p["remaining"] > 0 for p in procs):
        active = [p for p in procs if p["remaining"] > 0 and p["arrival"] <= current_time]
        if not active:
            future = [p for p in procs if p["remaining"] > 0]
            if not future:
                break
            current_time = min(p["arrival"] for p in future)
            continue

        remaining_times = [p["remaining"] for p in active]
        median, mean, max_rem = feature_stats(remaining_times)
        if label_mode == "bruteforce":
            quantum = calculate_quantum_bruteforce(remaining_times)
        else:
            quantum = calculate_quantum_formula(remaining_times)
        bonus = int(math.sqrt(quantum))

        snapshots.append({
            "n_active": len(active),
            "median_rem": median,
            "mean_rem": mean,
            "max_rem": max_rem,
            "optimal_quantum": quantum,
        })

        # Eksekusi seperti firmware: quantum + completion bonus
        for p in active:
            if p["remaining"] <= 0:
                continue
            exec_time = min(quantum + bonus, p["remaining"])
            p["remaining"] -= exec_time
            current_time += exec_time

    return snapshots


def generate_random_processes(n_procs: int, burst_min: int, burst_max: int,
                              arrival_mode: str) -> List[Dict]:
    """Generate daftar proses acak untuk simulasi."""
    processes = []
    current_arrival = 0

    for i in range(n_procs):
        burst = random.randint(burst_min, burst_max)
        if arrival_mode == "sequential":
            arrival = i
        elif arrival_mode == "random":
            current_arrival += random.randint(0, 3)
            arrival = current_arrival
        else:
            arrival = 0

        processes.append({
            "name": f"P{i + 1}",
            "burst": burst,
            "remaining": burst,
            "arrival": arrival,
        })

    return processes


def main():
    parser = argparse.ArgumentParser(description="Generate training data for AORR TinyML")
    parser.add_argument("--iterations", type=int, default=1000,
                        help="Jumlah simulasi (default: 1000)")
    parser.add_argument("--output", type=str, default="training_data.csv",
                        help="Path output CSV")
    parser.add_argument("--min-procs", type=int, default=5,
                        help="Jumlah proses minimum")
    parser.add_argument("--max-procs", type=int, default=20,
                        help="Jumlah proses maksimum")
    parser.add_argument("--burst-min", type=int, default=2,
                        help="Burst time minimum")
    parser.add_argument("--burst-max", type=int, default=20,
                        help="Burst time maksimum")
    parser.add_argument("--arrival-mode", choices=["sequential", "random", "zero"],
                        default="sequential",
                        help="Pola arrival time")
    parser.add_argument("--seed", type=int, default=42,
                        help="Random seed")
    parser.add_argument("--label-mode", choices=["formula", "bruteforce"],
                        default="formula",
                        help="Cara menghitung label quantum")
    args = parser.parse_args()

    random.seed(args.seed)
    all_snapshots = []

    for _ in range(args.iterations):
        n_procs = random.randint(args.min_procs, args.max_procs)
        processes = generate_random_processes(
            n_procs=n_procs,
            burst_min=args.burst_min,
            burst_max=args.burst_max,
            arrival_mode=args.arrival_mode,
        )
        all_snapshots.extend(simulate_scheduler(processes, args.label_mode))

    with open(args.output, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=[
            "n_active", "median_rem", "mean_rem", "max_rem", "optimal_quantum"
        ])
        writer.writeheader()
        writer.writerows(all_snapshots)

    label_counts = Counter(row["optimal_quantum"] for row in all_snapshots)
    print(f"Generated {len(all_snapshots)} training samples from {args.iterations} simulations")
    print(f"Output: {args.output}")
    print("Label distribution:")
    for q in range(MIN_QUANTUM, MAX_QUANTUM + 1):
        print(f"  quantum={q}: {label_counts.get(q, 0)}")


if __name__ == "__main__":
    main()
