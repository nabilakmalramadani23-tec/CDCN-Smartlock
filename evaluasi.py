"""Hitung metrik per video memakai pustaka standar Python."""
import csv
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
THRESHOLD = 0.3287479153701237


def read_scores(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        rows = [(r["id"], r["domain"], int(r["label"]), float(r["score"]))
                for r in csv.DictReader(stream)]
    if len(rows) != 138 or {r[0] for r in rows} != {f"V{i:03}" for i in range(1, 139)}:
        raise ValueError("Periksa jumlah dan ID video uji awal.")
    if any(d not in ("Realme", "SiW") or y not in (0, 1) or not math.isfinite(s)
           for _, d, y, s in rows):
        raise ValueError("Domain, label, atau skor tidak valid.")
    return rows


def metrics(rows):
    attacks = sum(y == 0 for _, _, y, _ in rows)
    genuine = len(rows) - attacks
    if not attacks or not genuine:
        raise ValueError("Kedua kelas harus tersedia.")
    accepted = sum(y == 0 and s >= THRESHOLD for _, _, y, s in rows)
    rejected = sum(y == 1 and s < THRESHOLD for _, _, y, s in rows)
    correct = len(rows) - accepted - rejected
    apcer, bpcer = 100 * accepted / attacks, 100 * rejected / genuine
    return dict(n=len(rows), correct=correct, accuracy=100*correct/len(rows),
                apcer=apcer, bpcer=bpcer, acer=(apcer+bpcer)/2,
                accepted=accepted, rejected=rejected)


def pct(value):
    return f"{value:.2f}%".replace(".", ",")


def report(rows, mode):
    folder = ROOT / "output"
    folder.mkdir(exist_ok=True)
    title = {"arsip": "Hitung ulang skor tersimpan", "inferensi": "Inferensi ulang dari frame RGB"}[mode]
    results = {"Gabungan": metrics(rows)}
    for name in ("Realme", "SiW"):
        results[name] = metrics([r for r in rows if r[1] == name])
    summary = results["Gabungan"]
    print(title, "| CDCN epoch 138")
    table = ""
    with (folder / (mode + "_metrik.csv")).open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["dataset", *summary])
        for name, m in results.items():
            writer.writerow([name, *m.values()])
            rates = [pct(m[k]) for k in ("accuracy", "apcer", "bpcer", "acer")]
            cells = [name, f"{m['correct']}/{m['n']}", *rates]
            print(f"{name:10} {cells[1]:8} Akurasi {rates[0]}  APCER {rates[1]}  BPCER {rates[2]}  ACER {rates[3]}")
            table += "<tr>" + "".join(f"<td>{cell}</td>" for cell in cells) + "</tr>"
    mistakes = "".join(f"<li>{key} ({domain}) &middot; " +
                       ("Wajah asli ditolak" if y else "Serangan diterima") +
                       f" &middot; skor {s:.6f}</li>"
                       for key, domain, y, s in rows if (s >= THRESHOLD) != y)
    html = f"""<!doctype html><html lang="id"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>CDCN | Uji awal</title><style>
body{{margin:5% auto;padding:0 5%;max-width:880px;color:#193146;background:#f4f8fa;font:17px/1.55 system-ui}}
h1{{font-size:clamp(26px,5vw,40px);line-height:1.15}}b{{font-size:2.8rem;color:#006754}}
section{{background:white;border-left:5px solid #007863;padding:1em 1.5em}}
div{{overflow:auto}}table{{border-collapse:collapse;width:100%;background:white}}
td,th{{padding:.8em;text-align:right;border-bottom:1px solid #dae3e9}}
th{{background:#193146;color:white}}td:first-child,th:first-child{{text-align:left}}
</style><body><p>CDCN &nbsp; / &nbsp; EPOCH 138 &nbsp; / &nbsp; UJI AWAL</p>
<h1>Deteksi pemalsuan wajah</h1><p>{title} · Ambang validasi {THRESHOLD}</p>
<section><b>{pct(summary['accuracy'])}</b><br>{summary['correct']} dari {summary['n']} video diklasifikasikan dengan benar.</section>
<h2>Hasil per sumber data</h2><div><table><tr><th>Data</th><th>Benar</th><th>Akurasi</th><th>APCER</th><th>BPCER</th><th>ACER</th></tr>{table}</table></div>
<p>APCER mengukur persentase serangan yang diterima. BPCER mengukur persentase wajah asli yang ditolak. ACER adalah rata-rata kedua persentase tersebut.</p>
<h2>Kesalahan klasifikasi</h2><ul>{mistakes}</ul>
<p>Data Realme hanya mencakup {results['Realme']['n']} video. Akurasi gabungan dipengaruhi jumlah video SiW yang lebih besar. Pengujian ini mengukur modul CDCN secara offline.</p></body></html>"""
    (folder / (mode + ".html")).write_text(html, encoding="utf-8")


if __name__ == "__main__":
    report(read_scores(ROOT / "skor_awal.csv"), "arsip")
