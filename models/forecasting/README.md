# Forecasting Permintaan Harian — JB Laundry (A26-CS042)

Model prediksi harian untuk aplikasi UMKM laundry kiloan. Memperkirakan **berat cucian (kg)**, **jumlah transaksi**, dan **omzet (Rp)** untuk **1–7 hari ke depan**, lengkap dengan rentang ketidakpastian ±80%.

> **Status:** prototipe. Model menangkap pola mingguan, tetapi fluktuasi harian di luar pola itu belum bisa diprediksi dengan presisi tinggi (lihat [Hasil](#7-hasil) dan [Keterbatasan](#9-keterbatasan)).

---

## Daftar Isi

1. [Struktur Folder](#1-struktur-folder)
2. [Data](#2-data)
3. [Hasil Audit Data](#3-hasil-audit-data)
4. [Metodologi](#4-metodologi)
5. [Seleksi Model (tanpa mengintip data uji)](#5-seleksi-model-tanpa-mengintip-data-uji)
6. [Metrik](#6-metrik)
7. [Hasil](#7-hasil)
8. [Memakai Model: `predict.py`](#8-memakai-model-predictpy)
9. [Keterbatasan](#9-keterbatasan)
10. [Cara Menjalankan / Melatih Ulang](#10-cara-menjalankan--melatih-ulang)
11. [Saran Pengembangan](#11-saran-pengembangan)

---

## 1. Struktur Folder

```
data/forecast/
├── dataset_forecasting_daily.csv   # data harian lengkap (master)
├── forecast_train.csv              # 8 Mei – 31 Agu 2026 (116 hari)
└── forecast_test.csv               # 1 – 29 Sep 2026 (29 hari)

models/forecasting/
├── forecasting_umkm.ipynb          # notebook: audit → EDA → modelling → simpan model
├── predict.py                      # skrip inferensi mandiri (dipakai ai-service)
├── demand_forecast_model.joblib    # artefak model (dibuat oleh notebook)
├── requirements.txt                # scikit-learn==1.9.1 (sama dengan ai-service)
└── README.md
```

Notebook mencari folder data otomatis (`.`, `data/forecast`, `../data/forecast`, `../../data/forecast`), jadi bisa langsung dijalankan dari `models/forecasting/`.

## 2. Data

| File | Baris | Periode | Peran |
|---|---|---|---|
| `dataset_forecasting_daily.csv` | 152 | 1 Mei – 29 Sep 2026 | Master; kolom `Dataset_Split` menandai Train / Test |
| `forecast_train.csv` | 116 | 8 Mei – 31 Agu 2026 | Diverifikasi identik dengan bagian Train di file daily |
| `forecast_test.csv` | 29 | 1 – 29 Sep 2026 | Diverifikasi identik dengan bagian Test di file daily |

Pembagian: **Mei–Agustus = latih, September = uji** (urut waktu). Setelah 7 hari tutup dan 7 baris awal tanpa riwayat lag dibuang, data latih efektif = **109 baris**, data uji = **29 baris**.

Kamus kolom lengkap: lihat `DATA_DICTIONARY.md`.

## 3. Hasil Audit Data

**Sudah baik:** tidak ada missing value (selain NaN wajar di baris awal akibat lag), tidak ada duplikat, tidak ada tanggal hilang; split urut waktu dan tidak tumpang tindih; ketiga file konsisten; `Lag_*` dan `Rolling_Mean_7_*` bawaan benar dan tidak bocor.

**Ditangani:**

| # | Temuan | Penanganan |
|---|---|---|
| 1 | 7 hari bernilai 0 (27 Mei, 18–23 Juni) | **Hari tutup operasional (tervalidasi, lihat `DATA_DICTIONARY.md`).** Target pada hari itu dijadikan `NaN`; tidak jadi target latih, diabaikan di lag/rolling. Dampaknya diukur lewat sensitivitas `TREAT_ZERO_AS_CLOSED` |
| 2 | Kolom hari-yang-sama (`Total_Transaksi`, `Total_Omzet_Rp`, `Order_*`, `Pelanggan_Unik`) baru diketahui setelah hari berjalan | **Tidak dipakai sebagai fitur** (kebocoran data) |
| 3 | Lag bawaan hanya `Lag_1` dan `Lag_7` | Fitur dibangun ulang agar bisa meramal sampai 7 hari |
| 4 | Kategori `Order_*` tidak saling lepas (jumlahnya sama dengan `Total_Transaksi` hanya di 9% baris) | Tidak dijumlahkan |
| 5 | Outlier rasio omzet/kg (mis. 17 Mei: ±Rp24.800/kg, normalnya ±Rp10.000) | Perlu dicek apakah salah catat berat |
| 6 | Data pendek (±5 bulan) | Tidak ada pola tahunan/hari raya yang dapat dipelajari |

## 4. Metodologi

Alur notebook (55 sel; 14 di antaranya sel **Insight** yang menafsirkan output tiap tahap):

1. **Setup** — library, cek versi scikit-learn terhadap `ai-service` (1.9.1), cari path CSV otomatis
2. **Audit data** — missing, duplikat, kontinuitas tanggal, konsistensi antar-file, verifikasi lag/rolling, logika bisnis
3. **EDA** — pola mingguan, tren bulanan, ACF, korelasi
4. **Pembersihan** — hari tutup → `NaN` (saklar `TREAT_ZERO_AS_CLOSED`)
5. **Feature engineering** — tiga paket fitur (di bawah)
6. **Baseline** — rata-rata global, rata-rata per hari, seasonal naive
7. **Modelling + ablasi fitur** — 5 model ML × 3 paket fitur, plus Holt-Winters
8. **Sensitivitas hari tutup** — `TREAT_ZERO_AS_CLOSED` True vs False
9. **Tuning** — `alpha` Ridge, Random Forest, Gradient Boosting
10. **Seleksi model lewat CV** → uji sekali di September
11. **Interpretasi** — permutation importance
12. **Multi-target** — berat, transaksi, omzet
13. **Model final** — latih ulang pada semua data, simpan `demand_forecast_model.joblib`, forecast 7 hari

### Paket fitur

| Paket | Isi | Dipakai untuk |
|---|---|---|
| `CAL` | `dow`, `is_weekend`, `day_of_month`, `is_gajian` (tgl ≥25 atau ≤3), `dow_sin`, `dow_cos` | Pembanding (hanya kalender) |
| **`H7`** (utama) | `CAL` + `lag_7`, `lag_14`, `lag_21`, `same_dow_mean`, `roll7_mean_s7`, `roll7_std_s7` | Ramalan **hingga 7 hari ke depan** tanpa prediksi berulang |
| `H1` | `H7` + `lag_1`, `lag_2`, `roll7_mean_s1` | Ramalan **besok saja** |

Paket `H7` memakai lag **minimal 7 hari**: untuk meramal hari ke-h (h ≤ 7), semua fitur berasal dari data yang sudah ada hari ini, sehingga tidak perlu memakai prediksi sebagai masukan prediksi berikutnya (error tidak menumpuk).

### Pencegahan kebocoran data

- Pembagian berdasarkan **waktu**, validasi `TimeSeriesSplit`.
- Hanya fitur kalender dan lag/rolling dari target itu sendiri; kolom hari-yang-sama dilarang.
- Imputasi median **di dalam pipeline** (dihitung dari data latih saja).
- **Model dipilih dari CV pada data latih**; data September hanya dipakai sekali untuk menguji model terpilih.

### Deret harus harian kontinu (`prepare_history`)

`build_features()` memakai `shift(7/14/21)` per **baris**. Jika riwayat dari API tidak memuat baris hari tutup, shift akan bergeser ke tanggal yang salah. Karena itu:

- `prepare_history()` melakukan `set_index("Tanggal").asfreq("D")` sehingga tanggal yang tidak dikirim ditambahkan sebagai `NaN`;
- hari dengan `Total_Transaksi == 0` dijadikan `NaN`, duplikat dihapus, urutan dirapikan;
- `build_features()` **menolak** deret dengan tanggal bolong (`ValueError`);
- parameter `as_of` memaksa deret berakhir di tanggal tertentu (mis. hari ini) bila baris terakhir belum dikirim.

Teruji: riwayat **dengan** dan **tanpa** baris hari tutup menghasilkan ramalan yang identik.

## 5. Seleksi Model (tanpa mengintip data uji)

**Validasi:** `TimeSeriesSplit(n_splits=4, test_size=14)` — empat lipatan, tiap lipatan menguji 14 hari ke depan; ukuran data latih per lipatan 53, 67, 81, 95 baris. (Skema lama 5 lipatan membuat lipatan pertama hanya berisi ±19 baris latih sehingga `CV_MAE` terlihat jauh lebih besar dan tidak adil untuk model linear.)

**Aturan one-standard-error:**

1. Hitung rata-rata MAE per lipatan (`CV_MAE`) dan *standard error*-nya (`CV_SE`) tiap kandidat.
2. Kandidat dengan `CV_MAE` dalam rentang `CV_MAE_terbaik + CV_SE_terbaik` dianggap **setara**.
3. Dari yang setara, pilih **yang paling sederhana** (Ridge < Random Forest/Extra Trees < boosting).

Alasan: dengan ±100 baris data, selisih kecil hampir pasti noise; model sederhana lebih stabil dan mudah dijelaskan.

**Tuning** (`GridSearchCV` + `TimeSeriesSplit` yang sama, paket `H7`):

| Model | Ruang pencarian | Terbaik | CV MAE |
|---|---|---|---|
| **Ridge** | `alpha` ∈ {0,1; 1; 3; 5; 10; 30; 100; 300} | `alpha = 5` | 19,81 |
| Random Forest | `n_estimators` {200, 400}, `max_depth` {3, 5, None}, `min_samples_leaf` {2, 4, 8} | 200, 3, 8 | 20,29 |
| Gradient Boosting | `n_estimators` {100, 200}, `learning_rate` {0,03; 0,08}, `max_depth` {2, 3}, `subsample` {0,7; 1,0} | 100, 0,03, 2, 0,7 | 22,23 |

Hasil seleksi (berat, paket `H7`):

| Kandidat | CV MAE | CV SE | Setara terbaik? |
|---|---|---|---|
| Extra Trees | 19,64 | 1,19 | ✅ |
| **Ridge (tuned)** | **19,81** | 1,26 | ✅ → **dipilih** (paling sederhana) |
| Random Forest (tuned) | 20,29 | 1,01 | ✅ |
| Gradient Boosting (tuned) | 22,23 | 0,55 | ❌ |
| LightGBM | 23,49 | 2,88 | ❌ |

## 6. Metrik

| Metrik | Arti |
|---|---|
| **MAE** | Rata-rata selisih absolut (satuan target) |
| **RMSE** | Seperti MAE, menghukum selisih besar lebih berat |
| **MAPE_%** | Rata-rata selisih relatif terhadap nilai aktual. Baris dengan aktual = 0 dilewati; hari tutup sudah tidak ada di data latih/uji |
| **WAPE_%** | Total selisih absolut ÷ total aktual × 100 (lebih stabil saat ada nilai kecil) |
| **R²** | Proporsi variasi yang dijelaskan (0 = setara menebak rata-rata) |

## 7. Hasil

### 7.1 Model terpilih di data uji September (berat, 29 hari)

| Model | MAE (kg) | RMSE | MAPE_% | WAPE_% | R² |
|---|---|---|---|---|---|
| **Ridge (H7, alpha = 5)** | **12,29** | 18,07 | 19,89 | 16,32 | 0,32 |
| Baseline: rata-rata per hari | 12,34 | 16,49 | 19,49 | 16,39 | 0,44 |
| Holt-Winters (ramal 29 hari sekaligus) | 12,39 | 16,48 | 19,80 | 16,46 | 0,44 |

Rata-rata berat harian ±73 kg, sehingga MAE 12,29 kg ≈ 16% (WAPE).

### 7.2 Ablasi feature engineering: `CAL` vs `H7` vs `H1`

**Test MAE (kg)**

| Model | CAL | H7 | H1 |
|---|---|---|---|
| Ridge | 13,20 | **12,29** | 12,84 |
| Random Forest | 14,96 | 13,80 | 14,80 |
| Extra Trees | 15,22 | 14,46 | 13,92 |
| Gradient Boosting | 18,04 | 15,00 | 15,23 |
| LightGBM | 18,40 | 15,49 | 17,39 |

**CV MAE (kg)**

| Model | CAL | H7 | H1 |
|---|---|---|---|
| Ridge | **19,08** | 19,81 | 19,48 |
| Random Forest | 22,11 | 21,38 | 20,20 |
| Extra Trees | 20,42 | 19,64 | 19,82 |
| Gradient Boosting | 28,49 | 24,44 | 21,57 |
| LightGBM | 25,57 | 23,49 | 22,70 |

**Temuan:**
- Untuk **model pohon dan boosting**, lag/rolling membantu (terutama boosting: CV 28,5 → 24,4 pada H7 dan 21,6 pada H1).
- Untuk **Ridge**, tambahan lag/rolling **tidak konsisten**: MAE uji membaik 0,9 kg (13,20 → 12,29), tetapi CV justru sedikit memburuk (19,08 → 19,81), dan selisihnya masih dalam kisaran *standard error* (±1,2). Artinya di luar pola hari-dalam-seminggu, lag belum menambah sinyal yang jelas. `H7` tetap dipakai karena dibutuhkan untuk meramal beberapa hari ke depan dan MAE ujinya terbaik, tetapi ini perlu dievaluasi ulang saat data bertambah.

### 7.3 Sensitivitas `TREAT_ZERO_AS_CLOSED` (paket `H7`, Test MAE kg)

| Model | `True` (hari tutup → NaN) | `False` (dibiarkan 0) |
|---|---|---|
| Ridge | **12,29** | 14,29 |
| Baseline rata-rata per hari | **12,34** | 12,94 |
| Random Forest | **13,80** | 14,87 |
| Extra Trees | 14,46 | 14,69 |

Memperlakukan hari nol sebagai hari tutup paling jelas menguntungkan **Ridge** (MAE 12,29 vs 14,29 kg; MAPE 19,89% vs 22,85%). Untuk metrik MAE, `True` setara atau lebih baik di semua model.

Hasilnya **tidak seragam di semua metrik**. Pada baseline rata-rata per hari, MAE dan RMSE lebih baik dengan `True` (12,34 vs 12,94 kg), tetapi MAPE justru sedikit lebih baik dengan `False` (18,85% vs 19,49%). Penyebabnya, memasukkan hari nol menurunkan rata-rata prediksi dan MAPE cenderung menyukai prediksi yang lebih rendah, sehingga MAPE tidak boleh dibaca sendirian. `True` tetap dipakai karena setara atau lebih baik di MAE dan masuk akal secara bisnis (toko tutup bukan permintaan nol).

Catatan: `CV_MAE` pada skenario `False` ikut memuat hari nol sebagai target validasi sehingga tidak sebanding; perbandingan yang adil adalah di data uji September yang tidak punya hari nol.

### 7.4 Multi-target (dipilih dengan aturan CV yang sama)

| Target | Model | MAE | RMSE | MAPE_% | WAPE_% | R² | MAE baseline hari | MAPE_% baseline |
|---|---|---|---|---|---|---|---|---|
| Berat (kg) | Ridge | 12,29 | 18,07 | 19,89 | 16,32 | 0,32 | 12,34 | 19,49 |
| Transaksi | Ridge | 2,88 | 3,56 | 24,05 | 20,72 | 0,16 | 2,70 | 22,91 |
| Omzet (Rp) | Ridge | 151.582 | 199.586 | 25,46 | 20,11 | 0,16 | 158.317 | 27,48 |

Rentang ±80% (kuantil 10% dan 90% residual di September): berat −20,7 s/d +12,1 kg; transaksi −4,3 s/d +4,1; omzet −229.355 s/d +292.151 Rp.

### 7.5 Cara membaca hasil

- Model hanya **setara** dengan baseline "rata-rata per hari" (selisih 0,05 kg tidak bermakna); untuk transaksi, baseline bahkan sedikit lebih baik. Model yang lebih kompleks tidak membantu.
- `CV_MAE` (±19,6–19,8 kg) jauh lebih besar dari MAE uji September (12,3 kg). Ini bukan overfit: September merupakan bulan yang relatif lebih mudah diprediksi, sedangkan CV mencakup banyak jendela 14 hari Mei–Agustus (termasuk periode setelah hari tutup dan lonjakan). Evaluasi *rolling-origin* tambahan (meramal 7 hari berulang kali, Juli–September) juga memberi MAE ≈ 18 kg. Jadi **kinerja nyata kemungkinan lebih dekat ke 18–20 kg (±25%) daripada 12 kg**.
- Kesalahan terbesar ada pada lonjakan mendadak (mis. 12 Sep: aktual 121 kg vs perkiraan ±81; 28 Sep: 131 kg vs ±94), yang penyebabnya tidak ada di data.

**Klaim yang jujur untuk laporan:**
> *Model menangkap pola mingguan permintaan dan memprediksi berat cucian dengan selisih rata-rata sekitar 12–20 kg (±16–25%). Fluktuasi harian di luar pola mingguan belum dapat diprediksi karena data terbatas dan belum memuat faktor eksternal.*

## 8. Memakai Model: `predict.py`

`predict.py` berdiri sendiri (tidak perlu menyalin dari notebook). Bagian di antara `# ==== KODE BERSAMA` dan `# ==== AKHIR KODE BERSAMA` **identik** dengan sel Feature Engineering di notebook; jika salah satu diubah, ubah keduanya.

```python
from models.forecasting.predict import load_bundle, forecast_next_days

bundle = load_bundle()                              # demand_forecast_model.joblib di folder yang sama
hasil  = forecast_next_days(riwayat_df, bundle, n_days=7)
# opsional: as_of="2026-09-29" bila baris hari ini belum dikirim
```

CLI untuk uji cepat:
```bash
python predict.py --history riwayat.csv --days 7
```

**Input** `riwayat_df`: kolom `Tanggal`, `Total_Berat_kg`, `Total_Transaksi`, `Total_Omzet_Rp`. Baris hari tutup boleh dikirim (transaksi = 0) atau tidak dikirim; keduanya memberi hasil sama. Minimal 14 hari riwayat; disarankan ≥ 28 hari.

**Output** (satu baris per hari): `Tanggal`, `Hari`, lalu untuk setiap target (`Total_Berat_kg`, `Total_Transaksi`, `Total_Omzet_Rp`) tiga kolom: nilai prediksi `X`, batas bawah `X_low`, dan batas atas `X_high` (rentang ±80%). Nilai dipotong agar tidak negatif.

**Validasi bawaan:** `n_days` harus 1–7 (`ValueError`); riwayat < 14 hari ditolak; tanggal bolong pada `build_features` ditolak; duplikat tanggal diambil yang terakhir; urutan baris diacak tetap aman.

**Isi bundle `demand_forecast_model.joblib`:**

| Kunci | Isi |
|---|---|
| `models` | Pipeline Ridge per target |
| `features` | Daftar fitur `H7` (urutan harus sama) |
| `targets`, `model_names` | Tiga target dan nama modelnya |
| `resid_q` | Kuantil residual 10% dan 90% per target |
| `treat_zero_as_closed` | `True` |
| `max_horizon` | `7` |
| `sklearn_version` | Versi scikit-learn saat training (`1.9.1`) |
| `trained_on`, `created` | Rentang data latih dan tanggal pembuatan |

**Versi scikit-learn:** `load_bundle()` memberi `RuntimeWarning` jika versi runtime berbeda dari versi saat training. File `.joblib` yang disertakan dilatih dengan scikit-learn **1.9.1**, sama dengan `ai-service`. Jika `ai-service` naik versi, jalankan ulang notebook dengan versi tersebut (lihat `requirements.txt`).

## 9. Keterbatasan

1. Data hanya ±5 bulan: pola tahunan dan hari raya belum bisa dipelajari.
2. Belum ada fitur eksternal (promo, cuaca, tanggal merah, pelanggan langganan).
3. Setelah pola mingguan dihilangkan, hampir tidak ada pola harian tersisa; lag/rolling belum menambah sinyal jelas untuk Ridge (lihat 7.2).
4. Ramalan valid maksimal **7 hari ke depan**.
5. Rentang ±80% dihitung dari residual satu bulan (September, 29 titik) dan belum dikalibrasi lebih ketat.
6. Kinerja nyata kemungkinan lebih rendah dari angka uji September (lihat 7.5).
7. Ketiga target memakai Ridge dengan `alpha = 5` hasil tuning target berat; `alpha` belum dituning terpisah per target.

## 10. Cara Menjalankan / Melatih Ulang

**Lokal / dari repo**
```bash
pip install -r models/forecasting/requirements.txt
cd models/forecasting
jupyter notebook forecasting_umkm.ipynb      # Run All
```
Notebook membaca `data/forecast/*.csv` otomatis dan menulis `demand_forecast_model.joblib` serta `forecast_7_hari.csv` di folder yang sama.

**Google Colab:** buka notebook, jalankan sel pertama, unggah ketiga CSV bila diminta, **Run all**. Dua file hasil terunduh otomatis.

> **Penting:** Colab bisa memakai scikit-learn yang lebih lama (teruji 1.6.1). Model yang dilatih dengan 1.6.1 **gagal dijalankan** di 1.9.1 (`AttributeError: 'SimpleImputer' object has no attribute '_fill_dtype'`), bukan sekadar peringatan. Jika sel pertama menampilkan peringatan versi, jalankan `pip install scikit-learn==1.9.1`, **restart runtime**, lalu Run all sebelum memakai `.joblib` untuk `ai-service`.

**Melatih ulang berkala:** setiap 2–4 minggu saat data baru bertambah.

## 11. Saran Pengembangan

| Prioritas | Perbaikan | Alasan |
|---|---|---|
| Tinggi | Kumpulkan data ≥ 12 bulan | Data pendek adalah batas utama kualitas |
| Tinggi | Tambah fitur eksternal: promo, cuaca, tanggal merah dan libur sekolah, pelanggan langganan | Lonjakan harian kemungkinan berasal dari faktor ini |
| Sedang | Model prediksi **mingguan** | Fluktuasi harian saling menutupi sehingga lebih stabil |
| Sedang | Evaluasi *rolling-origin* di notebook sebagai metrik utama | Lebih kredibel daripada satu bulan uji |
| Sedang | Selaraskan kontrak `POST /api/v1/predict-demand` dengan kolom output di bagian 8 | Setelah `predict.py` masuk |
| Sedang | Cek outlier 17 Mei ke pemilik | Kualitas data memengaruhi semua tahap |
| Rendah | Kalibrasi interval prediksi (mis. dari residual CV) | Setelah data bertambah |
