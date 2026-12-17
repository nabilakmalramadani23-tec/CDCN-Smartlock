"""Evaluasi CPU dari paket lokal penelitian, tanpa mengekstrak foto ke disk."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
import re
from statistics import mean
import zipfile

import cv2
import numpy as np
import torch
from CDCNs import CDCN

ROOT = Path(__file__).resolve().parent


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def load_frame(archive, path, row):
    raw = archive.read("data/realme_siw_update/" + path)
    image = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
    if image is None:
        raise ValueError("Frame tidak terbaca")
    h, w = image.shape[:2]
    scale = min(512 / max(h, w), 1)
    w, h = round(w * scale), round(h * scale)
    image = cv2.resize(image, (w, h), interpolation=cv2.INTER_AREA)
    x, y, bw, bh = [float(row["bbox_" + key]) for key in "xywh"]
    left, top = max(0, int(np.floor(x - .15*bw))), max(0, int(np.floor(y - .15*bh)))
    right, bottom = min(w, int(np.floor(x + 1.15*bw))), min(h, int(np.floor(y + 1.15*bh)))
    crop = cv2.resize(image[top:bottom, left:right], (256, 256))
    rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
    return (torch.from_numpy(rgb.transpose(2, 0, 1).copy()).float() - 127.5) / 128


def run(base):
    model = CDCN(theta=0.7)
    torch.set_num_threads(min(4, torch.get_num_threads()))
    state = torch.load(base / "01_Program_Utama/checkpoints/CDCN_RealmeSiW_epoch138.pth",
                       map_location="cpu", weights_only=True)
    if state["epoch"] != 137 or state["normalization"] != "rgb_pixel_minus_127.5_div_128":
        raise ValueError("Periksa epoch dan normalisasi checkpoint")
    model.load_state_dict(state["state_dict"])
    model.eval()
    data = base / "03_Hasil_Test_Awal_dan_Grafik/sumber/dataset"
    paths = {}
    for row in read_csv(data / "test.csv"):
        index = int(re.search(r"(\d+)\.\w+$", row["path"])[1])
        key = ("realme_update/" + row["video_id"], index)
        if key in paths:
            raise ValueError("Frame ganda")
        paths[key] = row["path"]
    groups = defaultdict(list)
    for row in read_csv(data / "test_depth.csv"):
        groups[row["video_id"]].append(row)
    if len(groups) != 138:
        raise ValueError("Manifest uji awal harus berisi 138 video")
    package = base / "02_Training_Colab/Paket_Data_dan_Kode_Training/CDCN-Realme-SiW-50-Epoch.zip"
    results = []
    count = 0
    with zipfile.ZipFile(package) as archive, torch.inference_mode():
        for i, (video, rows) in enumerate(groups.items(), 1):
            rows.sort(key=lambda r: (int(r["frame_index"]), r["path"]))
            indices = np.linspace(0, len(rows)-1, min(8, len(rows)), dtype=int)
            scores = []
            for j in indices:
                row = rows[j]
                frame = load_frame(archive, paths[video, int(row["frame_index"])], row)
                depth = model(frame[None])[0]
                scores.append(depth.mean().item())
            count += len(scores)
            domain = "Realme" if "/realme/" in video else "SiW"
            results.append((f"V{i:03}", domain, int(rows[0]["label"]), mean(scores)))
            if i == 1 or i % 10 == 0:
                print(f"{i}/138 video, {count} frame", flush=True)
    if count != 1015:
        raise ValueError("Jumlah frame tidak cocok")
    return results


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--data", type=Path, default=ROOT.parent)
    args = parser.parse_args()
    results = run(args.data)
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    with (out / "inferensi.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["id", "domain", "label", "score"])
        writer.writerows(results)
    from evaluasi import report
    report(results, "inferensi")
