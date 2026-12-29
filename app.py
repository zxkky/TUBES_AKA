"""Server web Flask yang menghubungkan frontend dengan logika Binary Search."""

from flask import Flask, jsonify, render_template, request

# Memakai fungsi yang sudah ada di main.py (main.py juga menambahkan src/ ke path)
from main import (ROOT, load_and_sort_telco_data, timed_call,
                  search_tenure_range_iterative as iterative,
                  search_tenure_range_recursive as recursive)

app = Flask(__name__)
# Muat dan urutkan dataset sekali saat server menyala agar request API cepat
records, tenures, stats = load_and_sort_telco_data(ROOT / "data" / "telco_data.csv")


def run(recs, tens, low, high, repeats):
    # Jalankan kedua algoritma pada input yang sama untuk perbandingan adil
    a, a_us = timed_call(lambda: iterative(recs, tens, low, high), repeats)
    b, b_us = timed_call(lambda: recursive(recs, tens, low, high), repeats)
    return a, a_us, b, b_us


@app.get("/")
def index():
    return render_template("index.html", total=stats.valid_rows)


@app.get("/api/search")
def search():
    low = request.args.get("min", type=int)
    high = request.args.get("max", type=int)
    if low is None or high is None or low > high:
        return jsonify(error="Isi tenure minimum dan maksimum dengan benar."), 400
    # Ulangi 200 kali agar rata-rata waktu mikrodetik tidak terlalu fluktuatif
    a, a_us, b, b_us = run(records, tenures, low, high, 200)
    return jsonify(
        count=a.count, churn_rate=a.churn_rate, same=a.count == b.count,
        iterative={"us": a_us, "steps": a.steps},
        recursive={"us": b_us, "steps": b.steps},
        rows=[[r.customer_id, r.tenure, r.contract, str(r.monthly_charges), r.churn]
              for r in a.records[:10]])


@app.get("/api/benchmark")
def benchmark():
    out = []
    for n in [1, 10, 100, 500, 1000, 2500, 5000, 7500, 10000]:
        # Sampel merata agar tetap terurut; di atas jumlah data asli, baris diulang
        idx = [i * len(records) // n for i in range(n)]
        recs = [records[i] for i in idx]
        tens = [tenures[i] for i in idx]
        # Uji dua skenario: target ada di tengah array dan target di luar rentang data
        for case, target in (("ada", tens[n // 2]), ("tidak", tens[-1] + 1)):
            _, a_us, _, b_us = run(recs, tens, target, target, 50)
            out.append({"n": n, "case": case, "it": a_us, "rec": b_us})
    return jsonify(out)


if __name__ == "__main__":
    app.run(debug=True)