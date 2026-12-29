"""Modul pembaca, pembersih, dan pengurut dataset Telco Customer Churn."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class CustomerRecord:
    """Menyimpan satu baris data pelanggan yang sudah dibersihkan."""

    customer_id: str
    tenure: int
    gender: str
    contract: str
    internet_service: str
    payment_method: str
    monthly_charges: str
    total_charges: str
    churn: str

    def to_dict(self) -> dict[str, str | int]:
        """Ubah data pelanggan ke format dictionary."""
        return {
            "customerID": self.customer_id,
            "tenure": self.tenure,
            "gender": self.gender,
            "Contract": self.contract,
            "InternetService": self.internet_service,
            "PaymentMethod": self.payment_method,
            "MonthlyCharges": self.monthly_charges,
            "TotalCharges": self.total_charges,
            "Churn": self.churn,
        }


@dataclass(frozen=True, slots=True)
class DatasetStats:
    """Ringkasan statistik hasil pembacaan dan pembersihan dataset."""

    total_rows: int
    valid_rows: int
    dropped_rows: int
    min_tenure: int
    max_tenure: int


def load_and_sort_telco_data(
    csv_path: str | Path,
) -> tuple[list[CustomerRecord], list[int], DatasetStats]:
    """Baca CSV, buang baris tenure kosong, dan urutkan menaik berdasarkan tenure."""
    records: list[CustomerRecord] = []
    total_rows = 0
    dropped_rows = 0

    with open(csv_path, mode="r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            total_rows += 1
            # Lewati baris dengan tenure kosong agar tidak gagal saat konversi angka
            raw_tenure = (row.get("tenure") or "").strip()
            if not raw_tenure:
                dropped_rows += 1
                continue

            # Ubah format string (misal "1.0") ke integer agar perbandingan akurat
            tenure_val = int(float(raw_tenure))
            records.append(
                CustomerRecord(
                    customer_id=row.get("customerID", "").strip(),
                    tenure=tenure_val,
                    gender=row.get("gender", "").strip(),
                    contract=row.get("Contract", "").strip(),
                    internet_service=row.get("InternetService", "").strip(),
                    payment_method=row.get("PaymentMethod", "").strip(),
                    monthly_charges=row.get("MonthlyCharges", "").strip(),
                    total_charges=row.get("TotalCharges", "").strip(),
                    churn=row.get("Churn", "").strip(),
                )
            )

    # Urutkan data menaik berdasarkan tenure sebagai syarat wajib Binary Search
    records.sort(key=lambda r: r.tenure)
    # Pisahkan daftar tenure ke list integer agar akses saat pencarian lebih cepat
    tenures = [r.tenure for r in records]

    stats = DatasetStats(
        total_rows=total_rows,
        valid_rows=len(records),
        dropped_rows=dropped_rows,
        min_tenure=tenures[0] if tenures else 0,
        max_tenure=tenures[-1] if tenures else 0,
    )
    return records, tenures, stats
