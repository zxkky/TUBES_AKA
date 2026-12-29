"""Unit test untuk memastikan hasil Binary Search Iteratif dan Rekursif konsisten."""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from data_loader import load_and_sort_telco_data  # noqa: E402
from binary_search import (  # noqa: E402
    binary_search_first_match_iterative,
    binary_search_first_match_recursive,
    lower_bound_iterative,
    lower_bound_recursive,
    search_tenure_exact_iterative,
    search_tenure_exact_recursive,
    search_tenure_range_iterative,
    search_tenure_range_recursive,
    upper_bound_iterative,
    upper_bound_recursive,
)


def test_bounds_on_sample_array() -> None:
    arr = [1, 2, 2, 2, 5, 10, 12, 72]
    assert lower_bound_iterative(arr, 2)[0] == 1
    assert upper_bound_iterative(arr, 2)[0] == 4
    assert lower_bound_recursive(arr, 2)[0] == 1
    assert upper_bound_recursive(arr, 2)[0] == 4

    # Target tidak ada di array
    assert lower_bound_iterative(arr, 3)[0] == 4
    assert upper_bound_iterative(arr, 3)[0] == 4
    assert lower_bound_recursive(arr, 3)[0] == 4
    assert upper_bound_recursive(arr, 3)[0] == 4

    # Array kosong
    assert lower_bound_iterative([], 5)[0] == 0
    assert lower_bound_recursive([], 5)[0] == 0


def test_first_match_best_and_worst_case() -> None:
    arr = [10, 20, 30, 40, 50, 60, 70]
    # Elemen tengah di indeks 3 (40) -> selesai dalam 1 langkah
    idx_it, steps_it = binary_search_first_match_iterative(arr, 40)
    idx_rec, steps_rec = binary_search_first_match_recursive(arr, 40)
    assert idx_it == 3 and steps_it == 1
    assert idx_rec == 3 and steps_rec == 1

    # Elemen tidak ditemukan -> kembalikan -1
    assert binary_search_first_match_iterative(arr, 99)[0] == -1
    assert binary_search_first_match_recursive(arr, 99)[0] == -1


def test_telco_dataset_consistency() -> None:
    csv_path = ROOT / "data" / "telco_data.csv"
    records, tenures, stats = load_and_sort_telco_data(csv_path)

    assert stats.total_rows == 7043
    assert stats.valid_rows == 4543
    assert stats.dropped_rows == 2500
    assert tenures == sorted(tenures)

    # Pencarian tenure tunggal: iteratif == rekursif == linear scan
    for target in (0, 1, 12, 24, 72, 999):
        res_it = search_tenure_exact_iterative(records, tenures, target)
        res_rec = search_tenure_exact_recursive(records, tenures, target)
        expected = [r for r in records if r.tenure == target]
        assert res_it.records == expected
        assert res_rec.records == expected
        assert res_it.lower_index == res_rec.lower_index
        assert res_it.upper_index == res_rec.upper_index

    # Pencarian rentang tenure: iteratif == rekursif == linear scan
    for low_t, high_t in ((0, 5), (12, 24), (60, 72), (24, 12)):
        res_it = search_tenure_range_iterative(records, tenures, low_t, high_t)
        res_rec = search_tenure_range_recursive(records, tenures, low_t, high_t)
        expected = [r for r in records if low_t <= r.tenure <= high_t]
        assert res_it.records == expected
        assert res_rec.records == expected


if __name__ == "__main__":
    test_bounds_on_sample_array()
    test_first_match_best_and_worst_case()
    test_telco_dataset_consistency()
    print("All unit tests passed!")
