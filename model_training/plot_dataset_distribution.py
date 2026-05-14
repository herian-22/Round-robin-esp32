#!/usr/bin/env python3
"""
plot_dataset_distribution.py — Plot distribusi label quantum dan fitur dataset.

Usage:
  python plot_dataset_distribution.py --input training_data.csv --output-dir outputs_dataset
"""

import argparse
import os
import pandas as pd
import matplotlib.pyplot as plt

FEATURE_COLS = ["n_active", "median_rem", "mean_rem", "max_rem"]
LABEL_COL = "optimal_quantum"


def main():
    parser = argparse.ArgumentParser(description="Plot dataset distribution")
    parser.add_argument("--input", required=True, help="Path CSV dataset")
    parser.add_argument("--output-dir", default="outputs_dataset", help="Output folder")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)
    df = pd.read_csv(args.input)

    # Label distribution
    plt.figure(figsize=(7, 4))
    counts = df[LABEL_COL].value_counts().sort_index()
    plt.bar(counts.index.astype(str), counts.values, color="steelblue")
    plt.title("Quantum Label Distribution")
    plt.xlabel("Quantum Class")
    plt.ylabel("Count")
    plt.tight_layout()
    path1 = os.path.join(args.output_dir, "label_distribution.png")
    plt.savefig(path1, dpi=150)
    plt.close()

    # Feature histograms
    plt.figure(figsize=(10, 8))
    for i, col in enumerate(FEATURE_COLS, start=1):
        plt.subplot(2, 2, i)
        plt.hist(df[col], bins=20, color="seagreen", edgecolor="black")
        plt.title(col)
        plt.xlabel(col)
        plt.ylabel("Count")
    plt.tight_layout()
    path2 = os.path.join(args.output_dir, "feature_histograms.png")
    plt.savefig(path2, dpi=150)
    plt.close()

    # Correlation heatmap simple
    corr = df[FEATURE_COLS + [LABEL_COL]].corr()
    plt.figure(figsize=(6, 5))
    plt.imshow(corr, cmap="coolwarm", vmin=-1, vmax=1)
    plt.colorbar()
    labels = FEATURE_COLS + [LABEL_COL]
    plt.xticks(range(len(labels)), labels, rotation=45, ha="right")
    plt.yticks(range(len(labels)), labels)
    for i in range(len(labels)):
        for j in range(len(labels)):
            plt.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", color="black")
    plt.title("Feature Correlation Heatmap")
    plt.tight_layout()
    path3 = os.path.join(args.output_dir, "correlation_heatmap.png")
    plt.savefig(path3, dpi=150)
    plt.close()

    print(f"Saved: {path1}")
    print(f"Saved: {path2}")
    print(f"Saved: {path3}")


if __name__ == "__main__":
    main()
