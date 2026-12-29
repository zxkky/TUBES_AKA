"""Benchmark Iterative vs Recursive Binary Search across input sizes.

Measures Range Search (lower_bound + upper_bound) and Best/Worst Case
scenarios, exporting CSV/JSON results and high-resolution PNG charts.
"""

from __future__ import annotations

import csv
import json
import sys
import time
from pathlib import Path

import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from data_loader import load_and_sort_telco_data  # noqa: E402
from binary_search import (  # noqa: E402
    binary_search_first_match_iterative,
    binary_search_first_match_recursive,
    lower_bound_iterative,
    lower_bound_recursive,
    upper_bound_iterative,
    upper_bound_recursive,
)

INPUT_SIZES = [1, 10, 20, 50, 100, 500, 1000, 2000, 4543, 10000]
REPEATS = 3000


def build_sorted_slice(base_tenures: list[int], n: int) -> list[int]:
    """Return a sorted list of length n derived from real tenure values."""
    if n <= len(base_tenures):
        # Uniformly sample or take prefix; sorting preserves real distribution
        step = len(base_tenures) / n
        sampled = [base_tenures[int(i * step)] for i in range(n)]
        sampled.sort()
        return sampled

    # Extend beyond 4543 by repeating and sorting so tenure distribution stays realistic
    multiplier = (n // len(base_tenures)) + 1
    extended = (base_tenures * multiplier)[:n]
    extended.sort()
    return extended


def measure_avg_us(fn, repeats: int = REPEATS) -> float:
    """Measure average execution time in microseconds over `repeats` runs."""
    # Pemanasan 50 kali agar cache CPU dan interpreter Python stabil
    for _ in range(50):
        fn()

    # Hitung rata-rata waktu eksekusi dari `repeats` kali pemanggilan
    start = time.perf_counter_ns()
    for _ in range(repeats):
        fn()
    elapsed_ns = time.perf_counter_ns() - start
    return (elapsed_ns / repeats) / 1000.0


def run_benchmarks() -> list[dict[str, float | int]]:
    csv_path = ROOT / "data" / "telco_data.csv"
    _, base_tenures, _ = load_and_sort_telco_data(csv_path)

    results: list[dict[str, float | int]] = []

    for n in INPUT_SIZES:
        arr = build_sorted_slice(base_tenures, n)
        mid_target = arr[len(arr) // 2]
        missing_target = 999

        # Range search [12, 24] using lower_bound + upper_bound
        def range_iter():
            lower_bound_iterative(arr, 12)
            upper_bound_iterative(arr, 24)

        def range_rec():
            lower_bound_recursive(arr, 12)
            upper_bound_recursive(arr, 24)

        iter_range_us = measure_avg_us(range_iter)
        rec_range_us = measure_avg_us(range_rec)

        _, iter_steps_low = lower_bound_iterative(arr, 12)
        _, iter_steps_high = upper_bound_iterative(arr, 24)

        # Best Case (middle element -> 1 comparison) & Worst Case (not found)
        iter_best_us = measure_avg_us(
            lambda: binary_search_first_match_iterative(arr, mid_target)
        )
        rec_best_us = measure_avg_us(
            lambda: binary_search_first_match_recursive(arr, mid_target)
        )
        iter_worst_us = measure_avg_us(
            lambda: binary_search_first_match_iterative(arr, missing_target)
        )
        rec_worst_us = measure_avg_us(
            lambda: binary_search_first_match_recursive(arr, missing_target)
        )

        _, worst_steps = binary_search_first_match_iterative(arr, missing_target)

        results.append(
            {
                "n": n,
                "iter_range_us": round(iter_range_us, 4),
                "rec_range_us": round(rec_range_us, 4),
                "range_steps": iter_steps_low + iter_steps_high,
                "iter_best_us": round(iter_best_us, 4),
                "rec_best_us": round(rec_best_us, 4),
                "iter_worst_us": round(iter_worst_us, 4),
                "rec_worst_us": round(rec_worst_us, 4),
                "worst_steps": worst_steps,
            }
        )

    return results


def save_results(results: list[dict[str, float | int]]) -> None:
    out_dir = ROOT / "results"
    out_dir.mkdir(parents=True, exist_ok=True)

    csv_file = out_dir / "benchmark_results.csv"
    with open(csv_file, mode="w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0].keys()))
        writer.writeheader()
        writer.writerows(results)

    json_file = out_dir / "benchmark_results.json"
    with open(json_file, mode="w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)


def generate_charts(results: list[dict[str, float | int]]) -> None:
    out_dir = ROOT / "results"
    ns = [r["n"] for r in results]
    iter_range = [r["iter_range_us"] for r in results]
    rec_range = [r["rec_range_us"] for r in results]

    # Chart 1: Iterative vs Recursive Range Search (lower_bound + upper_bound)
    plt.figure(figsize=(10, 5.5), dpi=150)
    plt.plot(ns, iter_range, marker="o", linewidth=2.2, label="Binary Search Iteratif (lower/upper bound)")
    plt.plot(ns, rec_range, marker="s", linewidth=2.2, label="Binary Search Rekursif (lower/upper bound)")
    plt.title("Perbandingan Running Time: Binary Search Iteratif vs Rekursif\n(Pencarian Rentang Tenure 12–24 Bulan)", fontsize=12, fontweight="bold")
    plt.xlabel("Ukuran Input (n)", fontsize=11)
    plt.ylabel("Rata-rata Running Time (µs)", fontsize=11)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "running_time_comparison.png")
    plt.close()

    # Chart 2: Best Case vs Worst Case
    plt.figure(figsize=(10, 5.5), dpi=150)
    plt.plot(ns, [r["iter_best_us"] for r in results], marker="o", linestyle="--", label="Iteratif - Best Case O(1)")
    plt.plot(ns, [r["rec_best_us"] for r in results], marker="s", linestyle="--", label="Rekursif - Best Case O(1)")
    plt.plot(ns, [r["iter_worst_us"] for r in results], marker="o", linewidth=2.2, label="Iteratif - Worst Case O(log n)")
    plt.plot(ns, [r["rec_worst_us"] for r in results], marker="s", linewidth=2.2, label="Rekursif - Worst Case O(log n)")
    plt.title("Perbandingan Best Case vs Worst Case\nBinary Search Iteratif & Rekursif", fontsize=12, fontweight="bold")
    plt.xlabel("Ukuran Input (n)", fontsize=11)
    plt.ylabel("Rata-rata Running Time (µs)", fontsize=11)
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.legend()
    plt.tight_layout()
    plt.savefig(out_dir / "best_worst_case.png")
    plt.close()


if __name__ == "__main__":
    print("Running benchmarks across n =", INPUT_SIZES)
    data = run_benchmarks()
    save_results(data)
    generate_charts(data)
    print("\nBenchmark Summary (time in microseconds):")
    print(f"{'n':>6} | {'Iter Range':>10} | {'Rec Range':>10} | {'Iter Best':>9} | {'Rec Best':>9} | {'Iter Worst':>10} | {'Rec Worst':>10}")
    print("-" * 80)
    for r in data:
        print(
            f"{r['n']:>6} | {r['iter_range_us']:>10.4f} | {r['rec_range_us']:>10.4f} | "
            f"{r['iter_best_us']:>9.4f} | {r['rec_best_us']:>9.4f} | "
            f"{r['iter_worst_us']:>10.4f} | {r['rec_worst_us']:>10.4f}"
        )
    print("\nSaved results and PNG charts to results/")
