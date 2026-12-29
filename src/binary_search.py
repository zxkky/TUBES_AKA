"""Implementasi Binary Search Iteratif dan Rekursif (lower_bound & upper_bound).

Mendukung pencarian tenure tunggal, rentang tenure, serta pencarian first-match
untuk analisis Best Case dan Worst Case.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence

from data_loader import CustomerRecord


@dataclass(frozen=True, slots=True)
class SearchResult:
    """Menyimpan hasil pencarian beserta indeks batas dan jumlah langkah."""

    method: str
    lower_index: int
    upper_index: int
    steps: int
    records: list[CustomerRecord]

    @property
    def count(self) -> int:
        return len(self.records)

    @property
    def churn_count(self) -> int:
        return sum(1 for r in self.records if r.churn == "Yes")

    @property
    def churn_rate(self) -> float:
        if not self.records:
            return 0.0
        return round((self.churn_count / len(self.records)) * 100, 2)


# ---------------------------------------------------------------------------
# Binary Search Iteratif
# ---------------------------------------------------------------------------

def lower_bound_iterative(tenures: Sequence[int], target: int) -> tuple[int, int]:
    """Kembalikan (indeks pertama dengan tenures[i] >= target, jumlah langkah)."""
    low = 0
    high = len(tenures)
    steps = 0

    # Persempit rentang [low, high) dengan perulangan while hingga bertemu di batas kiri
    while low < high:
        steps += 1
        mid = low + (high - low) // 2
        if tenures[mid] < target:
            low = mid + 1
        else:
            high = mid

    return low, steps


def upper_bound_iterative(tenures: Sequence[int], target: int) -> tuple[int, int]:
    """Kembalikan (indeks pertama dengan tenures[i] > target, jumlah langkah)."""
    low = 0
    high = len(tenures)
    steps = 0

    # Sama seperti lower_bound, tetapi memakai <= agar berhenti tepat setelah elemen target
    while low < high:
        steps += 1
        mid = low + (high - low) // 2
        if tenures[mid] <= target:
            low = mid + 1
        else:
            high = mid

    return low, steps


def binary_search_first_match_iterative(
    tenures: Sequence[int], target: int
) -> tuple[int, int]:
    """Binary search iteratif standar yang langsung berhenti jika target ketemu."""
    low = 0
    high = len(tenures) - 1
    steps = 0

    while low <= high:
        steps += 1
        mid = low + (high - low) // 2
        if tenures[mid] == target:
            return mid, steps
        if tenures[mid] < target:
            low = mid + 1
        else:
            high = mid - 1

    return -1, steps


def search_tenure_range_iterative(
    records: Sequence[CustomerRecord],
    tenures: Sequence[int],
    min_tenure: int,
    max_tenure: int,
) -> SearchResult:
    """Cari semua pelanggan pada rentang min_tenure <= tenure <= max_tenure secara iteratif."""
    if min_tenure > max_tenure:
        return SearchResult("iterative", 0, 0, 0, [])

    # Irisan [lower_idx : upper_idx) mencakup seluruh pelanggan dalam rentang inklusif
    lower_idx, steps_low = lower_bound_iterative(tenures, min_tenure)
    upper_idx, steps_high = upper_bound_iterative(tenures, max_tenure)
    return SearchResult(
        method="iterative",
        lower_index=lower_idx,
        upper_index=upper_idx,
        steps=steps_low + steps_high,
        records=list(records[lower_idx:upper_idx]),
    )


def search_tenure_exact_iterative(
    records: Sequence[CustomerRecord],
    tenures: Sequence[int],
    target_tenure: int,
) -> SearchResult:
    """Cari semua pelanggan dengan tenure tepat sama dengan target secara iteratif."""
    return search_tenure_range_iterative(records, tenures, target_tenure, target_tenure)


# ---------------------------------------------------------------------------
# Binary Search Rekursif
# ---------------------------------------------------------------------------

def lower_bound_recursive(
    tenures: Sequence[int],
    target: int,
    low: int = 0,
    high: int | None = None,
    steps: int = 0,
) -> tuple[int, int]:
    """Cari indeks pertama dengan tenures[i] >= target secara rekursif."""
    if high is None:
        high = len(tenures)

    # Base case rekursi: rentang sudah menyempit ke satu titik batas
    if low >= high:
        return low, steps

    steps += 1
    mid = low + (high - low) // 2
    if tenures[mid] < target:
        return lower_bound_recursive(tenures, target, mid + 1, high, steps)
    return lower_bound_recursive(tenures, target, low, mid, steps)


def upper_bound_recursive(
    tenures: Sequence[int],
    target: int,
    low: int = 0,
    high: int | None = None,
    steps: int = 0,
) -> tuple[int, int]:
    """Cari indeks pertama dengan tenures[i] > target secara rekursif."""
    if high is None:
        high = len(tenures)

    # Base case rekursi: rentang habis, kembalikan indeks batas kanan
    if low >= high:
        return low, steps

    steps += 1
    mid = low + (high - low) // 2
    if tenures[mid] <= target:
        return upper_bound_recursive(tenures, target, mid + 1, high, steps)
    return upper_bound_recursive(tenures, target, low, mid, steps)


def binary_search_first_match_recursive(
    tenures: Sequence[int],
    target: int,
    low: int = 0,
    high: int | None = None,
    steps: int = 0,
) -> tuple[int, int]:
    """Binary search rekursif standar yang langsung berhenti jika target ketemu."""
    if high is None:
        high = len(tenures) - 1

    if low > high:
        return -1, steps

    steps += 1
    mid = low + (high - low) // 2
    if tenures[mid] == target:
        return mid, steps
    if tenures[mid] < target:
        return binary_search_first_match_recursive(tenures, target, mid + 1, high, steps)
    return binary_search_first_match_recursive(tenures, target, low, mid - 1, steps)


def search_tenure_range_recursive(
    records: Sequence[CustomerRecord],
    tenures: Sequence[int],
    min_tenure: int,
    max_tenure: int,
) -> SearchResult:
    """Cari semua pelanggan pada rentang min_tenure <= tenure <= max_tenure secara rekursif."""
    if min_tenure > max_tenure:
        return SearchResult("recursive", 0, 0, 0, [])

    lower_idx, steps_low = lower_bound_recursive(tenures, min_tenure)
    upper_idx, steps_high = upper_bound_recursive(tenures, max_tenure)
    return SearchResult(
        method="recursive",
        lower_index=lower_idx,
        upper_index=upper_idx,
        steps=steps_low + steps_high,
        records=list(records[lower_idx:upper_idx]),
    )


def search_tenure_exact_recursive(
    records: Sequence[CustomerRecord],
    tenures: Sequence[int],
    target_tenure: int,
) -> SearchResult:
    """Cari semua pelanggan dengan tenure tepat sama dengan target secara rekursif."""
    return search_tenure_range_recursive(records, tenures, target_tenure, target_tenure)
