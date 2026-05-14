#!/usr/bin/env python3
"""
plot_gantt_aorr.py — Visualisasi Gantt Chart AORR Scheduler

Mensimulasikan algoritma Adaptive Optimized Round Robin (AORR)
dengan quantum dinamis: (median + mean) / 2, completion bonus sqrt(quantum).

Output:
  1. Gantt chart (PNG)
  2. Tabel hasil (terminal)
  3. Perbandingan dengan Round Robin klasik (fixed quantum)

Usage:
  python plot_gantt_aorr.py
"""

import matplotlib
matplotlib.use('Agg')  # Non-interactive backend (no GUI needed)
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
import math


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


# ============================================
# AORR Scheduler Simulation
# ============================================
def calculate_quantum_aorr(remaining_times):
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


def simulate_aorr(processes):
    """Simulasi AORR scheduler. Return: (gantt_blocks, results, metrics)"""
    procs = [dict(p, remaining=p["burst"], ct=0, tat=0, wt=0) for p in processes]
    current_time = 0
    gantt_blocks = []  # (process_name, start, duration)
    context_switches = 0
    quantum_log = []

    while any(p["remaining"] > 0 for p in procs):
        active_remaining = [p["remaining"] for p in procs
                           if p["remaining"] > 0 and p["arrival"] <= current_time]

        if not active_remaining:
            # Fast-forward ke arrival berikutnya
            future = [p for p in procs if p["remaining"] > 0]
            if not future:
                break
            current_time = min(p["arrival"] for p in future)
            continue

        quantum = calculate_quantum_aorr(active_remaining)
        bonus = int(math.sqrt(quantum))
        quantum_log.append({"time": current_time, "quantum": quantum, "bonus": bonus})

        for p in procs:
            if p["remaining"] <= 0 or p["arrival"] > current_time:
                continue

            exec_time = min(quantum + bonus, p["remaining"])
            gantt_blocks.append((p["name"], current_time, exec_time))

            p["remaining"] -= exec_time
            current_time += exec_time
            context_switches += 1

            if p["remaining"] <= 0:
                p["ct"] = current_time
                p["tat"] = p["ct"] - p["arrival"]
                p["wt"] = p["tat"] - p["burst"]

    results = [(p["name"], p["arrival"], p["burst"], p["ct"], p["tat"], p["wt"])
               for p in procs]

    awt = sum(p["wt"] for p in procs) / len(procs)
    att = sum(p["tat"] for p in procs) / len(procs)
    metrics = {
        "awt": awt, "att": att,
        "total_time": current_time,
        "context_switches": context_switches,
        "quantum_log": quantum_log
    }

    return gantt_blocks, results, metrics


def simulate_classic_rr(processes, fixed_quantum=4):
    """Simulasi Round Robin klasik dengan quantum tetap."""
    procs = [dict(p, remaining=p["burst"], ct=0, tat=0, wt=0) for p in processes]
    current_time = 0
    gantt_blocks = []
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
            gantt_blocks.append((p["name"], current_time, exec_time))
            p["remaining"] -= exec_time
            current_time += exec_time
            context_switches += 1

            if p["remaining"] <= 0:
                p["ct"] = current_time
                p["tat"] = p["ct"] - p["arrival"]
                p["wt"] = p["tat"] - p["burst"]

    results = [(p["name"], p["arrival"], p["burst"], p["ct"], p["tat"], p["wt"])
               for p in procs]

    awt = sum(p["wt"] for p in procs) / len(procs)
    att = sum(p["tat"] for p in procs) / len(procs)
    metrics = {"awt": awt, "att": att, "total_time": current_time,
               "context_switches": context_switches}

    return gantt_blocks, results, metrics


# ============================================
# Plotting
# ============================================
COLORS = {
    "P1": "#FF6B6B", "P2": "#4ECDC4", "P3": "#45B7D1", "P4": "#96CEB4",
    "P5": "#FFEAA7", "P6": "#DDA0DD", "P7": "#98D8C8", "P8": "#F7DC6F",
    "P9": "#BB8FCE", "P10": "#85C1E9"
}


def plot_gantt(gantt_blocks, title, ax, processes):
    """Plot Gantt chart pada axes yang diberikan."""
    process_names = [p["name"] for p in processes]
    y_map = {name: i for i, name in enumerate(reversed(process_names))}

    for name, start, duration in gantt_blocks:
        y = y_map[name]
        color = COLORS.get(name, "#CCCCCC")
        ax.barh(y, duration, left=start, height=0.6, color=color,
                edgecolor="black", linewidth=0.5, alpha=0.85)
        # Label di dalam bar jika cukup lebar
        if duration >= 2:
            ax.text(start + duration / 2, y, f"{duration}",
                    ha="center", va="center", fontsize=7, fontweight="bold")

    ax.set_yticks(range(len(process_names)))
    ax.set_yticklabels(reversed(process_names), fontsize=9, fontweight="bold")
    ax.set_xlabel("Waktu (ms)", fontsize=10)
    ax.set_title(title, fontsize=12, fontweight="bold", pad=10)
    ax.grid(axis="x", alpha=0.3, linestyle="--")
    ax.set_axisbelow(True)

    # Arrival time markers
    for p in processes:
        y = y_map[p["name"]]
        ax.plot(p["arrival"], y, marker="v", color="red", markersize=6, zorder=5)


def plot_comparison_bar(metrics_aorr, metrics_rr, ax):
    """Plot bar chart perbandingan AWT dan ATT."""
    labels = ["AWT (ms)", "ATT (ms)", "Total Time (ms)", "Context Switches"]
    aorr_vals = [metrics_aorr["awt"], metrics_aorr["att"],
                 metrics_aorr["total_time"], metrics_aorr["context_switches"]]
    rr_vals = [metrics_rr["awt"], metrics_rr["att"],
               metrics_rr["total_time"], metrics_rr["context_switches"]]

    x = np.arange(len(labels))
    width = 0.35

    bars1 = ax.bar(x - width/2, aorr_vals, width, label="AORR (Dinamis)",
                   color="#4ECDC4", edgecolor="black", linewidth=0.5)
    bars2 = ax.bar(x + width/2, rr_vals, width, label="RR Klasik (Q=4)",
                   color="#FF6B6B", edgecolor="black", linewidth=0.5)

    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_title("Perbandingan AORR vs Round Robin Klasik", fontsize=12, fontweight="bold")
    ax.legend(fontsize=9)
    ax.grid(axis="y", alpha=0.3, linestyle="--")
    ax.set_axisbelow(True)

    # Value labels
    for bar in bars1:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h + 0.5,
                f"{h:.1f}", ha="center", va="bottom", fontsize=8, fontweight="bold")
    for bar in bars2:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2, h + 0.5,
                f"{h:.1f}", ha="center", va="bottom", fontsize=8, fontweight="bold")


def plot_quantum_timeline(quantum_log, ax):
    """Plot perubahan quantum dari waktu ke waktu."""
    times = [q["time"] for q in quantum_log]
    quanta = [q["quantum"] for q in quantum_log]
    bonuses = [q["bonus"] for q in quantum_log]

    ax.step(times, quanta, where="post", color="#4ECDC4", linewidth=2,
            label="Quantum", marker="o", markersize=4)
    ax.step(times, [q + b for q, b in zip(quanta, bonuses)], where="post",
            color="#FF6B6B", linewidth=1.5, linestyle="--",
            label="Quantum + Bonus", marker="s", markersize=3)

    ax.axhline(y=MIN_QUANTUM, color="gray", linestyle=":", alpha=0.5, label=f"MIN={MIN_QUANTUM}")
    ax.axhline(y=MAX_QUANTUM, color="gray", linestyle=":", alpha=0.5, label=f"MAX={MAX_QUANTUM}")

    ax.set_xlabel("Waktu (ms)", fontsize=10)
    ax.set_ylabel("Quantum (ms)", fontsize=10)
    ax.set_title("Perubahan Quantum Dinamis Sepanjang Waktu", fontsize=12, fontweight="bold")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3, linestyle="--")
    ax.set_axisbelow(True)


def main():
    print("=" * 60)
    print("  AORR Scheduler — Gantt Chart Generator")
    print("=" * 60)

    # --- Simulasi AORR ---
    gantt_aorr, results_aorr, metrics_aorr = simulate_aorr(PROCESSES)

    print("\n=== HASIL AORR (Dynamic Quantum) ===")
    print(f"{'Proses':<8} {'AT':<5} {'BT':<5} {'CT':<6} {'TAT':<6} {'WT':<6}")
    print("-" * 36)
    for name, at, bt, ct, tat, wt in results_aorr:
        print(f"{name:<8} {at:<5} {bt:<5} {ct:<6} {tat:<6} {wt:<6}")
    print("-" * 36)
    print(f"AWT = {metrics_aorr['awt']:.2f} ms")
    print(f"ATT = {metrics_aorr['att']:.2f} ms")
    print(f"Total = {metrics_aorr['total_time']} ms")
    print(f"CS  = {metrics_aorr['context_switches']}")

    # --- Simulasi RR Klasik ---
    gantt_rr, results_rr, metrics_rr = simulate_classic_rr(PROCESSES, fixed_quantum=4)

    print("\n=== HASIL RR KLASIK (Fixed Quantum=4) ===")
    print(f"{'Proses':<8} {'AT':<5} {'BT':<5} {'CT':<6} {'TAT':<6} {'WT':<6}")
    print("-" * 36)
    for name, at, bt, ct, tat, wt in results_rr:
        print(f"{name:<8} {at:<5} {bt:<5} {ct:<6} {tat:<6} {wt:<6}")
    print("-" * 36)
    print(f"AWT = {metrics_rr['awt']:.2f} ms")
    print(f"ATT = {metrics_rr['att']:.2f} ms")
    print(f"Total = {metrics_rr['total_time']} ms")
    print(f"CS  = {metrics_rr['context_switches']}")

    # --- Perbandingan ---
    print("\n=== PERBANDINGAN ===")
    awt_diff = ((metrics_rr["awt"] - metrics_aorr["awt"]) / metrics_rr["awt"]) * 100
    att_diff = ((metrics_rr["att"] - metrics_aorr["att"]) / metrics_rr["att"]) * 100
    cs_diff = metrics_rr["context_switches"] - metrics_aorr["context_switches"]
    print(f"AWT: AORR lebih {'baik' if awt_diff > 0 else 'buruk'} {abs(awt_diff):.1f}%")
    print(f"ATT: AORR lebih {'baik' if att_diff > 0 else 'buruk'} {abs(att_diff):.1f}%")
    print(f"Context Switch: AORR {'lebih sedikit' if cs_diff > 0 else 'lebih banyak'} {abs(cs_diff)}")

    # --- Plot ---
    fig = plt.figure(figsize=(16, 14))
    fig.suptitle("Adaptive Optimized Round Robin (AORR) Scheduler\nAnalisis dan Perbandingan",
                 fontsize=14, fontweight="bold", y=0.98)

    gs = fig.add_gridspec(3, 2, hspace=0.45, wspace=0.3,
                          left=0.08, right=0.95, top=0.92, bottom=0.05)

    # Gantt AORR (full width)
    ax1 = fig.add_subplot(gs[0, :])
    plot_gantt(gantt_aorr, "Gantt Chart — AORR (Dynamic Quantum + Completion Bonus)",
              ax1, PROCESSES)

    # Gantt RR klasik (full width)
    ax2 = fig.add_subplot(gs[1, :])
    plot_gantt(gantt_rr, "Gantt Chart — Round Robin Klasik (Fixed Quantum = 4)",
              ax2, PROCESSES)

    # Perbandingan bar chart
    ax3 = fig.add_subplot(gs[2, 0])
    plot_comparison_bar(metrics_aorr, metrics_rr, ax3)

    # Quantum timeline
    ax4 = fig.add_subplot(gs[2, 1])
    plot_quantum_timeline(metrics_aorr["quantum_log"], ax4)

    # Legend untuk arrival markers
    arrival_legend = mpatches.Patch(color="red", label="▼ = Arrival Time")
    fig.legend(handles=[arrival_legend], loc="lower center", fontsize=9)

    # Save
    output_path = "gantt_aorr_report.png"
    plt.savefig(output_path, dpi=200, bbox_inches="tight")
    print(f"\n[OK] Gantt chart saved: {output_path}")


if __name__ == "__main__":
    main()
