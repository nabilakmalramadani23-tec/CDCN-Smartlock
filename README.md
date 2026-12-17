# CDCN untuk Face Anti-Spoofing pada Prototipe Smart Lock

Evaluasi offline model Central Difference Convolutional Networks (CDCN) epoch 138 pada data uji awal Realme dan SiW. Model mengklasifikasikan video sebagai wajah asli atau serangan. Evaluasi ini tidak mengukur keberhasilan identifikasi pemilik atau pembukaan pintu.

## Mulai dengan satu klik

Ekstrak ZIP terlebih dahulu. Di Windows dengan Python 3.11, klik dua kali **JALANKAN.bat**. Laporan terbuka di browser dan tersimpan di **output/arsip.html**. Di terminal Windows, Linux atau macOS, jalankan perintah berikut dari folder proyek.

    python evaluasi.py

Mode cepat hanya memerlukan pustaka standar Python. Program membaca 138 skor per video di **skor_awal.csv**, menerapkan ambang validasi, lalu menghitung metrik. Kolom ID menggunakan kode berurutan untuk menggantikan ID rekaman. Skor ini berasal dari pengujian sebelumnya. Untuk menjalankan jaringan saraf pada gambar, gunakan mode inferensi di bawah.

## Hasil uji awal

| Sumber | Benar / jumlah video | Akurasi | APCER | BPCER | ACER |
|---|---:|---:|---:|---:|---:|
| Gabungan | 135 / 138 | 97,83% | 1,59% | 2,67% | 2,13% |
| Realme | 6 / 8 | 75,00% | 0,00% | 66,67% | 33,33% |
| SiW | 129 / 130 | 99,23% | 1,72% | 0,00% | 0,86% |

Satu dari 63 serangan diterima (APCER). Dua dari 75 video wajah asli ditolak (BPCER). ACER adalah rata-rata APCER dan BPCER. Akurasi gabungan dihitung dari seluruh video. Sebanyak 130 dari 138 video berasal dari SiW, sehingga angka gabungan belum dapat mewakili performa kamera Realme di lapangan.

Ambang validasi epoch 138 adalah 0.3287479153701237. Skor yang sama dengan atau melebihi ambang diprediksi asli (1). Skor di bawah ambang diprediksi serangan (0). Skor merupakan rata-rata keluaran peta kedalaman, bukan probabilitas. Evaluasi revisi eksploratif tidak digunakan.

## Inferensi dari data lokal

Pada komputer penelitian, simpan folder proyek langsung di bawah folder CDCN Hasil dan klik dua kali **UJI_MODEL.bat**. Peluncur memakai lingkungan Python lokal bila tersedia. Proses CPU memerlukan waktu beberapa menit. Hasil terpisah tersedia di **output/inferensi.html**, **output/inferensi.csv** dan **output/inferensi_metrik.csv**.

Untuk komputer lain, siapkan Python 3.11 dan lingkungan virtual. Versi paket yang digunakan saat pengembangan tercantum dalam requirements.txt. Gunakan build PyTorch CPU yang sesuai dengan sistem operasi.

    python -m venv .venv
    .venv\Scripts\activate
    python -m pip install -r requirements.txt
    python inferensi.py --data "D:\Riset\CDCN Hasil"

Sesuaikan lokasi setelah --data. Pada Linux atau macOS aktifkan lingkungan dengan source .venv/bin/activate. Empat berkas penelitian berikut diperlukan di dalam direktori data.

    01_Program_Utama/checkpoints/CDCN_RealmeSiW_epoch138.pth
    02_Training_Colab/Paket_Data_dan_Kode_Training/CDCN-Realme-SiW-50-Epoch.zip
    03_Hasil_Test_Awal_dan_Grafik/sumber/dataset/test.csv
    03_Hasil_Test_Awal_dan_Grafik/sumber/dataset/test_depth.csv

Nama ZIP merujuk ke paket data awal. Bobot yang digunakan berasal dari epoch 138. SHA-256 checkpoint yang digunakan adalah 517F032D0EB33CFF6CA8F2BF3194178432E2FD5135BD8EFAD58D15C34000D276.

Program memilih hingga delapan frame per video secara merata menurut urutan waktu, membaca 1.015 frame dari ZIP, lalu memakai koordinat wajah yang sudah tersedia di manifest. Potongan wajah diperluas 1,3 kali, diubah ke RGB 256 × 256, lalu dinormalisasi dengan (piksel − 127,5) / 128. CDCN memakai theta 0,7. Skor video diperoleh dengan merata-ratakan skor frame. Perbedaan kecil pada skor dapat terjadi antarperangkat atau versi pustaka.

## Pemeriksaan dan privasi

Jalankan **python -m unittest -v** untuk menguji metrik, batas klasifikasi, dan perubahan skor. CSV metrik menyimpan persentase pada skala 0 hingga 100. Kolom accepted dan rejected masing-masing menyatakan jumlah serangan yang lolos dan wajah asli yang ditolak.

Repositori ini tidak menyertakan foto, video, manifest asli, atau checkpoint. Gunakan hanya data yang diizinkan. Sebelum membuka akses publik, periksa persetujuan penggunaan skor per video dan ketentuan distribusi data serta kode. Berkas .gitignore membatasi penambahan otomatis ke berkas proyek. Jangan unggah seluruh folder induk.

## Atribusi

Arsitektur dalam CDCNs.py mengikuti Zitong Yu dan Zhuo Su. Keterangan penulis dipertahankan, termasuk batas penggunaan untuk penelitian dan larangan penggunaan komersial. Rujukan metode [Yu dkk., Searching Central Difference Convolutional Networks for Face Anti-Spoofing, CVPR 2020](https://arxiv.org/abs/2003.04092). Angka evaluasi di atas berasal dari percobaan Realme dan SiW proyek ini.
