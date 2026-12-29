"""Program CLI untuk menjalankan dan membandingkan Binary Search di terminal."""

from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from binary_search import (  # noqa: E402
    SearchResult,
    search_tenure_exact_iterative,
    search_tenure_exact_recursive,
    search_tenure_range_iterative,
    search_tenure_range_recursive,
)
from data_loader import DatasetStats, load_and_sort_telco_data  # noqa: E402


def timed_call(fn, repeats: int = 500) -> tuple[SearchResult, float]:
    """Jalankan fungsi sebanyak `repeats` kali dan kembalikan (hasil, rata2_mikrodetik)."""
    result = fn()
    # Ukur total durasi dalam nanodetik lalu bagi jumlah pengulangan agar stabil
    start = time.perf_counter_ns()
    for _ in range(repeats):
        fn()
    elapsed_ns = time.perf_counter_ns() - start
    return result, round((elapsed_ns / repeats) / 1000.0, 4)


def print_dataset_summary(stats: DatasetStats) -> None:
    print("=" * 68)
    print("TELCO CUSTOMER TENURE SEARCH — BINARY SEARCH (ITERATIF vs REKURSIF)")
    print("=" * 68)
    print(
        f"Dataset : {stats.total_rows:,} total baris | "
        f"{stats.valid_rows:,} valid | "
        f"{stats.dropped_rows:,} kosong dibuang"
    )
    print(f"Tenure  : {stats.min_tenure} s.d. {stats.max_tenure} bulan (terurut ascending)")
    print("-" * 68)


def display_comparison(
    res_iter: SearchResult,
    iter_us: float,
    res_rec: SearchResult,
    rec_us: float,
    limit: int = 10,
) -> None:
    print(f"\nJumlah Pelanggan Ditemukan : {res_iter.count:,} orang")
    print(f"Indeks Bound               : [{res_iter.lower_index} .. {res_iter.upper_index})")
    print(f"Tingkat Churn              : {res_iter.churn_rate}% ({res_iter.churn_count:,} pelanggan)")
    print(f"Binary Search Iteratif     : {iter_us:.4f} µs ({res_iter.steps} langkah)")
    print(f"Binary Search Rekursif     : {rec_us:.4f} µs ({res_rec.steps} langkah)")

    if res_iter.count == 0:
        print("\nTidak ada pelanggan yang cocok.")
        return

    print(f"\nPreview {min(limit, res_iter.count)} pelanggan pertama:")
    print(f"{'customerID':<12} | {'tenure':>6} | {'Contract':<15} | {'Monthly':>8} | {'Churn':<5}")
    print("-" * 58)
    for r in res_iter.records[:limit]:
        print(
            f"{r.customer_id:<12} | {r.tenure:>6} | {r.contract:<15} | "
            f"${r.monthly_charges:>7} | {r.churn:<5}"
        )


def run_interactive(records, tenures) -> None:
    while True:
        print("\nPilih Mode:")
        print("  1. Cari Tenure Tunggal (exact)")
        print("  2. Cari Rentang Tenure (min - max)")
        print("  0. Keluar")
        choice = input("Pilihan [1/2/0]: ").strip()

        if choice == "0":
            print("Selesai.")
            break
        if choice == "1":
            target = int(input("Masukkan target tenure (0-72): ").strip())
            res_it, it_us = timed_call(
                lambda: search_tenure_exact_iterative(records, tenures, target)
            )
            res_rec, rec_us = timed_call(
                lambda: search_tenure_exact_recursive(records, tenures, target)
            )
            display_comparison(res_it, it_us, res_rec, rec_us)
        elif choice == "2":
            min_t = int(input("Masukkan tenure minimum (0-72): ").strip())
            max_t = int(input("Masukkan tenure maksimum (0-72): ").strip())
            res_it, it_us = timed_call(
                lambda: search_tenure_range_iterative(records, tenures, min_t, max_t)
            )
            res_rec, rec_us = timed_call(
                lambda: search_tenure_range_recursive(records, tenures, min_t, max_t)
            )
            display_comparison(res_it, it_us, res_rec, rec_us)
        else:
            print("Pilihan tidak valid.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Telco Tenure Binary Search CLI")
    parser.add_argument("--exact", type=int, help="Cari pelanggan dengan tenure tertentu")
    parser.add_argument(
        "--range",
        nargs=2,
        type=int,
        metavar=("MIN", "MAX"),
        help="Cari pelanggan pada rentang tenure [MIN, MAX]",
    )
    args = parser.parse_args()

    # Muat, bersihkan, dan urutkan dataset sekali sebelum memproses perintah CLI
    records, tenures, stats = load_and_sort_telco_data(ROOT / "data" / "telco_data.csv")
    print_dataset_summary(stats)

    if args.exact is not None:
        res_it, it_us = timed_call(
            lambda: search_tenure_exact_iterative(records, tenures, args.exact)
        )
        res_rec, rec_us = timed_call(
            lambda: search_tenure_exact_recursive(records, tenures, args.exact)
        )
        display_comparison(res_it, it_us, res_rec, rec_us)
    elif args.range is not None:
        min_t, max_t = args.range
        res_it, it_us = timed_call(
            lambda: search_tenure_range_iterative(records, tenures, min_t, max_t)
        )
        res_rec, rec_us = timed_call(
            lambda: search_tenure_range_recursive(records, tenures, min_t, max_t)
        )
        display_comparison(res_it, it_us, res_rec, rec_us)
    else:
        run_interactive(records, tenures)


if __name__ == "__main__":
    main()
