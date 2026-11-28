# Forecasting Permintaan Harian UMKM Laundry Kiloan

Dokumen ini menjelaskan **secara lengkap apa yang dikerjakan di `forecasting_umkm.ipynb`**: dari pemeriksaan data, pembuatan fitur, pelatihan dan perbandingan model, sampai menghasilkan ramalan 7 hari ke depan yang siap dipakai aplikasi.

Notebook meramal tiga hal untuk **1–7 hari ke depan**:
- **Berat cucian harian (kg)** → target utama
- **Jumlah transaksi harian**
- **Omzet harian (Rp)**

---

## Daftar Isi

1. [Gambaran Umum](#1-gambaran-umum)
2. [Data yang Dipakai](#2-data-yang-dipakai)
3. [Tahap 1 – Setup dan Load Data](#3-tahap-1--setup-dan-load-data)
4. [Tahap 2 – Audit Kualitas Data](#4-tahap-2--audit-kualitas-data)
5. [Tahap 3 – Exploratory Data Analysis](#5-tahap-3--exploratory-data-analysis-eda)
6. [Tahap 4 – Pembersihan Hari Tutup](#6-tahap-4--pembersihan-hari-tutup)
7. [Tahap 5 – Feature Engineering](#7-tahap-5--feature-engineering)
8. [Tahap 6 – Baseline](#8-tahap-6--baseline)
9. [Tahap 7 – Pelatihan dan Perbandingan Model](#9-tahap-7--pelatihan-dan-perbandingan-model)
10. [Tahap 8 – Tuning Hyperparameter](#10-tahap-8--tuning-hyperparameter)
11. [Tahap 9 – Evaluasi di Data Uji](#11-tahap-9--evaluasi-di-data-uji-september)
12. [Tahap 10 – Interpretasi Model](#12-tahap-10--interpretasi-model)
13. [Tahap 11 – Multi-Target](#13-tahap-11--multi-target)
14. [Tahap 12 – Model Final dan Forecast 7 Hari](#14-tahap-12--model-final-dan-forecast-7-hari)
15. [Ringkasan Hasil](#15-ringkasan-hasil)
16. [Keterbatasan dan Hal yang Belum Dikerjakan](#16-keterbatasan-dan-hal-yang-belum-dikerjakan)
17. [Cara Menjalankan](#17-cara-menjalankan)
18. [Memakai Model di Aplikasi](#18-memakai-model-di-aplikasi)
19. [Saran Pengembangan](#19-saran-pengembangan)

---

## 1. Gambaran Umum

Alur kerja notebook (36 sel, 12 tahap):

```
Load data → Audit data → EDA → Bersihkan hari tutup → Buat fitur
      → Baseline → Latih 5 model ML + Holt-Winters (validasi time-series)
      → Tuning → Evaluasi di September → Interpretasi
      → Ulangi untuk 3 target → Latih ulang di semua data → Forecast 7 hari + simpan model
```

Prinsip yang dijaga sepanjang notebook:

| Prinsip | Alasan |
|---|---|
| Pembagian data **berdasarkan waktu**, bukan acak | Di dunia nyata kita meramal masa depan dari masa lalu |
| Semua fitur hanya memakai informasi yang **sudah tersedia saat prediksi dibuat** | Mencegah kebocoran data (*data leakage*) |
| Setiap model **dibandingkan dengan baseline** sederhana | Model rumit baru layak dipakai jika benar-benar lebih baik |
| Hasil dilaporkan **apa adanya** | Data terbatas; klaim berlebihan merugikan |

## 2. Data yang Dipakai

| File | Baris | Periode | Peran |
|---|---|---|---|
| `dataset_forecasting_daily.csv` | 152 | 1 Mei – 29 Sep 2026 | Data master. Notebook membangun fitur dari file ini. Kolom `Dataset_Split` menandai Train atau Test |
| `forecast_train.csv` | 116 | 8 Mei – 31 Agu 2026 | Dipakai untuk **memverifikasi** konsistensi (tahap audit) |
| `forecast_test.csv` | 29 | 1 – 29 Sep 2026 | Dipakai untuk **memverifikasi** konsistensi (tahap audit) |

Pembagian latih dan uji yang dipakai model: **Mei–Agustus (123 hari) untuk latih, September (29 hari) untuk uji**, mengikuti kolom `Dataset_Split`. Di tahap audit dibuktikan bahwa gabungan `forecast_train.csv` dan `forecast_test.csv` identik dengan file daily, sehingga pembagiannya sama.

**Kolom data**

| Kelompok | Kolom |
|---|---|
| Target | `Total_Berat_kg` (utama), `Total_Transaksi`, `Total_Omzet_Rp` |
| Komposisi order | `Order_Biasa`, `Order_Satuan`, `Order_Express_Kilat`, `Order_Layanan_Tambahan`, `Pelanggan_Unik` |
| Kalender | `Tanggal`, `Hari_Ke`, `Nama_Hari`, `Is_Weekend`, `Tanggal_Bulan`, `Bulan` |
| Fitur bawaan | `Lag_1_*`, `Lag_7_*`, `Rolling_Mean_7_*` untuk berat dan transaksi |

## 3. Tahap 1 – Setup dan Load Data

- Mengimpor library: pandas, numpy, matplotlib, seaborn, scikit-learn, statsmodels, LightGBM (opsional), joblib.
- Mengatur `RANDOM_STATE = 42` agar hasil dapat diulang.
- Di Google Colab, sel upload otomatis meminta ketiga CSV bila belum ada di folder kerja.
- Membaca ketiga file dengan `parse_dates=["Tanggal"]`; data master diurutkan berdasarkan tanggal.

## 4. Tahap 2 – Audit Kualitas Data

Pertanyaan yang dijawab: *apakah data sudah tinggal pakai?*

| Pemeriksaan | Hasil |
|---|---|
| Missing value | Hanya NaN wajar di baris awal akibat lag (`Lag_1` 1 baris, `Lag_7` dan `Rolling_Mean_7` masing-masing 7 baris) |
| Duplikat | 0 baris |
| Tanggal hilang | Tidak ada, kalender 1 Mei – 29 Sep lengkap |
| Split latih/uji | Urut waktu, tidak tumpang tindih |
| Konsistensi antar-file | Train + Test identik dengan file daily |
| Kebenaran `Lag_1` dan `Lag_7` | Benar |
| `Rolling_Mean_7` | Dihitung dari data sampai **kemarin** saja (tidak bocor). Jika hari ini ikut dihitung, selisihnya mencapai 22,1 kg |
| `Hari_Ke` dan `Is_Weekend` | Cocok dengan kalender sebenarnya |
| `Pelanggan_Unik > Total_Transaksi` | 0 baris |
| Jumlah `Order_Biasa + Satuan + Express` sama dengan `Total_Transaksi` | Hanya **9%** baris, artinya kategori order **tidak saling lepas** |
| Hari dengan 0 transaksi | **7 hari**: 27 Mei, serta 18–23 Juni berturut-turut |
| Rasio omzet per kg | Rata-rata ±Rp10.457; maksimum Rp24.848 pada 17 Mei (berat hanya 26,4 kg) → kandidat outlier |

**Kesimpulan audit:** data *hampir* siap pakai. Yang perlu ditindaklanjuti:

1. **Hari bernilai 0** dianggap hari tutup, bukan permintaan nol (ditangani di Tahap 4). *Perlu dikonfirmasi ke pemilik UMKM.*
2. **Kolom hari-yang-sama tidak boleh jadi fitur**: `Total_Transaksi`, `Total_Omzet_Rp`, `Order_*`, `Pelanggan_Unik` baru diketahui setelah hari berjalan, sehingga memakainya untuk memprediksi hari itu adalah kebocoran data.
3. **Lag bawaan hanya `Lag_1` dan `Lag_7`**; `Lag_1` hanya berguna untuk prediksi besok. Karena itu fitur dibangun ulang (Tahap 5).
4. Kategori `Order_*` tidak boleh dijumlahkan untuk mendapat total transaksi.
5. Outlier 17 Mei perlu dicek ke pemilik apakah salah catat.
6. Data pendek (±5 bulan): tidak ada pola tahunan atau hari raya yang bisa dipelajari.

## 5. Tahap 3 – Exploratory Data Analysis (EDA)

Visualisasi yang dibuat:

1. **Garis berat harian**, hari tutup ditandai merah, garis pemisah di 1 September.
2. **Boxplot berat per hari dalam seminggu**, **bar rata-rata per bulan**, dan **histogram distribusi** (hanya hari buka).
3. **ACF (autokorelasi)** sampai lag 28 untuk melihat musiman.
4. **Heatmap korelasi** antar kolom numerik.

Rata-rata per hari (hari buka):

| Hari | Berat (kg) | Transaksi | Omzet (Rp) |
|---|---|---|---|
| Senin | 94,7 | 17,0 | 920.357 |
| Selasa | 72,7 | 14,0 | 783.310 |
| Rabu | 56,2 | 10,6 | 647.080 |
| Kamis | 61,0 | 12,0 | 647.025 |
| Jumat | 82,0 | 14,4 | 799.714 |
| Sabtu | 83,0 | 15,5 | 801.786 |
| Minggu | 85,4 | 16,1 | 839.929 |

**Temuan:** ada **pola mingguan yang jelas** (awal pekan ramai, Rabu–Kamis sepi). Inilah pola utama yang bisa dipelajari model. Berat, transaksi, dan jumlah pelanggan sangat berkorelasi (≈0,9–0,99), tetapi karena baru diketahui di hari yang sama, ketiganya tidak boleh dipakai sebagai fitur.

## 6. Tahap 4 – Pembersihan Hari Tutup

- Dibuat kolom `Is_Tutup = 1` untuk hari dengan `Total_Transaksi == 0`.
- Nilai ketiga target pada hari tersebut diubah menjadi **`NaN`** (bukan 0), dalam DataFrame `clean`.
- Akibatnya:
  - Hari tutup **tidak dipakai sebagai target latih** (model tidak belajar "kadang tiba-tiba 0").
  - Fitur lag dan rolling **mengabaikan** hari tutup.
- Dikendalikan oleh saklar `TREAT_ZERO_AS_CLOSED = True`. Jika ternyata 18–23 Juni bukan tutup melainkan benar-benar sepi, ubah ke `False`.

Dampak ke jumlah data: dari 123 hari latih, 7 hari tutup dibuang, lalu 7 baris awal (1–7 Mei) dibuang karena belum punya riwayat lag. **Data latih efektif = 109 baris, data uji = 29 baris.**

## 7. Tahap 5 – Feature Engineering

Fungsi `build_features(frame, target)` membuat fitur dari target yang sudah dibersihkan. Ada dua paket fitur.

**Fitur kalender (selalu diketahui sebelumnya)**

| Fitur | Penjelasan |
|---|---|
| `dow` | Hari dalam seminggu (0 = Senin … 6 = Minggu) |
| `is_weekend` | 1 jika Sabtu atau Minggu |
| `day_of_month` | Tanggal dalam bulan |
| `is_gajian` | 1 jika tanggal ≥ 25 atau ≤ 3 (awal/akhir bulan) |
| `dow_sin`, `dow_cos` | Representasi siklis hari agar Minggu dan Senin dianggap berdekatan |

**Paket H7 (utama), aman untuk meramal hingga 7 hari ke depan**

| Fitur | Penjelasan |
|---|---|
| `lag_7`, `lag_14`, `lag_21` | Nilai target 7, 14, 21 hari sebelumnya |
| `same_dow_mean` | Rata-rata dari ketiga lag di atas (hari yang sama pada 3 minggu terakhir) |
| `roll7_mean_s7` | Rata-rata 7 hari, **digeser 7 hari** (minimal 3 data) |
| `roll7_std_s7` | Simpangan baku 7 hari, digeser 7 hari |

**Paket H1 (pembanding), khusus meramal besok.** H7 ditambah `lag_1`, `lag_2`, dan `roll7_mean_s1` (rolling sampai kemarin).

**Mengapa lag minimal 7 hari di paket H7?** Untuk meramal hari ke-h (h ≤ 7), fitur harus berasal dari data yang sudah ada hari ini. Lag 7 hari dari hari ke-7 jatuh tepat di hari ini, sehingga semua fitur H7 valid untuk satu minggu penuh **tanpa perlu meramal berulang** (prediksi yang dipakai sebagai masukan prediksi berikutnya, yang membuat error menumpuk).

**Fitur yang sengaja tidak dipakai:** `Total_Transaksi`, `Total_Omzet_Rp`, `Order_*`, `Pelanggan_Unik` hari yang sama (kebocoran data), serta kolom `Lag_*` dan `Rolling_*` bawaan (digantikan versi buatan sendiri).

Fungsi `make_dataset(target)` lalu menggabungkan target dan fitur, membuang baris tanpa riwayat dan baris hari tutup, dan memisahkan latih (Mei–Agu) dan uji (Sep).

## 8. Tahap 6 – Baseline

Baseline = tebakan sederhana yang **harus dikalahkan** model.

| Baseline | Cara kerja |
|---|---|
| Rata-rata global | Selalu menebak rata-rata data latih |
| Rata-rata per hari | Menebak rata-rata untuk hari yang sama (mis. semua Senin) dari data latih |
| Seasonal naive (lag 7) | Menebak nilai persis 7 hari lalu |

**Metrik** (fungsi `metrics()`):

| Metrik | Arti |
|---|---|
| **MAE** | Rata-rata selisih absolut (kg). Mudah dipahami |
| **RMSE** | Seperti MAE, tetapi menghukum selisih besar lebih berat |
| **WAPE (%)** | Total selisih absolut dibagi total nilai aktual × 100. Aman saat ada nilai kecil |
| **R²** | Proporsi variasi yang dijelaskan model. 0 = setara menebak rata-rata, 1 = sempurna |

## 9. Tahap 7 – Pelatihan dan Perbandingan Model

### Algoritma yang dilatih

| Kelompok | Algoritma | Konfigurasi awal |
|---|---|---|
| Linear | **Ridge Regression** | `alpha=5`, dengan `StandardScaler` |
| Ensemble pohon | **Random Forest** | 300 pohon, `min_samples_leaf=3` |
| | **Extra Trees** | 300 pohon, `min_samples_leaf=3` |
| | **Gradient Boosting** | 200 pohon, `learning_rate=0.05`, `max_depth=3`, `subsample=0.8` |
| | **LightGBM** | 200 pohon, `learning_rate=0.05`, `num_leaves=8`, `min_child_samples=5`, `subsample=0.8`, `colsample_bytree=0.8` |
| Statistik klasik | **Holt-Winters** | Exponential smoothing aditif, musiman 7 hari, tanpa tren |

Setiap model ML dibungkus **Pipeline** dengan `SimpleImputer(strategy="median")`. Missing fitur (misalnya `lag_7` yang kosong beberapa hari setelah libur) diisi median dari data latih, dilakukan di dalam pipeline agar tidak bocor.

### Validasi

- **`TimeSeriesSplit(n_splits=5)`**: setiap lipatan melatih di masa lalu dan menguji di masa setelahnya, bukan acak.
- Skor `CV_MAE` dipakai untuk **membandingkan antar-model**. Nilainya tidak boleh dibandingkan langsung dengan `Test_MAE`, karena lipatan awal hanya dilatih dengan sedikit baris sehingga errornya lebih besar.
- Setiap model ML dijalankan di **dua paket fitur** (H7 dan H1), lalu dilatih penuh di data latih dan diuji di September.

### Holt-Winters

Berbeda dari model fitur: tidak memakai fitur kalender atau lag, hanya deret waktu itu sendiri. Hari tutup diisi interpolasi agar deret kontinu, dilatih sampai 31 Agustus, lalu meramal **29 hari sekaligus** (lebih sulit dari ramalan 1–7 hari).

### Hasil perbandingan (berat, data uji September)

| Model | Test MAE (kg) | Test RMSE | WAPE (%) | R² | CV MAE |
|---|---|---|---|---|---|
| **Ridge [H7]** | **12,29** | 18,07 | 16,32 | 0,32 | 27,25 |
| Baseline: rata-rata per hari | 12,34 | 16,49 | 16,39 | 0,44 | – |
| Holt-Winters | 12,39 | 16,48 | 16,46 | 0,44 | – |
| Ridge [H1] | 12,84 | 17,75 | 17,06 | 0,35 | 26,97 |
| Random Forest [H7] | 13,79 | 18,84 | 18,32 | 0,27 | 24,64 |
| Extra Trees [H1] | 13,92 | 19,07 | 18,49 | 0,25 | 23,51 |
| Extra Trees [H7] | 14,46 | 20,73 | 19,20 | 0,11 | 23,25 |
| Random Forest [H1] | 14,80 | 20,25 | 19,66 | 0,15 | 24,11 |
| Gradient Boosting [H7] | 15,21 | 21,60 | 20,20 | 0,03 | 28,36 |
| LightGBM [H7] | 15,49 | 20,93 | 20,57 | 0,09 | 30,53 |
| Gradient Boosting [H1] | 16,31 | 22,16 | 21,67 | -0,02 | 26,63 |
| Baseline: rata-rata global | 16,88 | 22,02 | 22,42 | 0,00 | – |
| LightGBM [H1] | 17,39 | 23,23 | 23,10 | -0,12 | 26,64 |
| Baseline: seasonal naive (lag 7) | 19,10 | 22,71 | 25,36 | -0,07 | – |

> Angka dapat berbeda tipis antar-run pada model berbasis pohon yang acak.

**Cara membaca:**
- Model ML hanya **setara** dengan baseline "rata-rata per hari" (selisih 0,05 kg tidak bermakna), dan model yang lebih kompleks justru lebih buruk.
- *Seasonal naive* lebih buruk dari rata-rata global: nilai satu minggu lalu terlalu berisik untuk dijadikan tebakan tunggal.
- Pola mingguan menjelaskan sebagian besar yang bisa diprediksi; sisanya cenderung acak.

## 10. Tahap 8 – Tuning Hyperparameter

`GridSearchCV` dengan `TimeSeriesSplit` dan skor MAE, pada paket fitur H7. Grid sengaja kecil karena data hanya ±100 baris (grid besar mudah overfit ke validasi).

| Model | Ruang pencarian | Parameter terbaik | CV MAE | Test MAE | R² |
|---|---|---|---|---|---|
| Random Forest | `n_estimators` {200, 400}, `max_depth` {3, 5, None}, `min_samples_leaf` {2, 4, 8} | `n_estimators=200`, `max_depth=3`, `min_samples_leaf=8` | 23,02 | 14,20 | 0,29 |
| Gradient Boosting | `n_estimators` {100, 200}, `learning_rate` {0,03; 0,08}, `max_depth` {2, 3}, `subsample` {0,7; 1,0} | `n_estimators=100`, `learning_rate=0,03`, `max_depth=2`, `subsample=0,7` | 25,87 | 14,86 | 0,19 |

Parameter terbaik cenderung ke arah **model yang lebih sederhana** (pohon dangkal, daun besar, pembelajaran lambat). Ini sejalan dengan temuan bahwa data tidak punya cukup sinyal untuk model kompleks.

## 11. Tahap 9 – Evaluasi di Data Uji (September)

- Kandidat: model hasil tuning ditambah model default paket H7.
- Model terbaik dipilih otomatis berdasarkan **Test MAE terendah** → **Ridge [H7], MAE 12,29 kg**.
- Grafik yang dibuat: aktual vs prediksi selama September, histogram residual (aktual − prediksi), dan MAE per hari dalam seminggu.

**Catatan metodologi:** karena model dipilih memakai data September, angka uji ini sedikit optimistis. Pendekatan yang lebih ketat: pilih model dari validasi silang, lalu pakai data uji sekali saja.

## 12. Tahap 10 – Interpretasi Model

Dihitung **permutation importance** pada model terbaik: setiap fitur diacak satu per satu, lalu dilihat seberapa besar MAE naik (30 kali pengulangan). Fitur dengan kenaikan error terbesar adalah yang paling dipakai model. Hasilnya berupa diagram batang di notebook.

## 13. Tahap 11 – Multi-Target

Pipeline yang sama dijalankan untuk ketiga target (paket H7). Untuk tiap target, semua model dicoba dan dipilih yang Test MAE-nya terendah, lalu dibandingkan dengan baseline "rata-rata per hari".

| Target | Model terpilih | MAE model | MAE baseline | WAPE model | WAPE baseline | R² |
|---|---|---|---|---|---|---|
| Berat (kg) | Ridge | 12,29 | 12,34 | 16,32% | 16,39% | 0,32 |
| Transaksi | Ridge | 2,88 | 2,70 | 20,72% | 19,46% | 0,16 |
| Omzet (Rp) | Ridge | 151.582 | 158.317 | 20,11% | 21,00% | 0,16 |

Untuk **transaksi**, baseline sederhana bahkan sedikit lebih baik dari model.

## 14. Tahap 12 – Model Final dan Forecast 7 Hari

1. **Rentang ketidakpastian.** Model (dilatih di data latih) dipakai meramal September; kuantil 10% dan 90% dari residualnya disimpan sebagai rentang ±80%:

   | Target | Batas bawah | Batas atas |
   |---|---|---|
   | Berat (kg) | −20,7 | +12,1 |
   | Transaksi | −4,3 | +4,1 |
   | Omzet (Rp) | −229.355 | +292.151 |

2. **Model final.** Tiap target dilatih ulang memakai **semua data** (Mei–September) agar memanfaatkan informasi terbaru.
3. **Fungsi `forecast_next_days(history, n_days=7)`**:
   - Menerima riwayat harian, menandai hari tutup sebagai `NaN`.
   - Menambahkan baris tanggal masa depan, membangun fitur H7, lalu memprediksi.
   - Hasil dipotong agar tidak negatif, ditambah kolom `_low` dan `_high` dari kuantil residual.
   - Maksimum 7 hari (ada `assert`), karena fitur memakai lag minimal 7 hari.
4. **Visualisasi** 6 minggu terakhir dan ramalan 7 hari dengan area rentang.
5. **Penyimpanan** ke `umkm_forecast_model.joblib` dan `forecast_7_hari.csv` (otomatis diunduh di Colab).

**Contoh ramalan berat** (data terakhir 29 September 2026):

| Tanggal | Hari | Prediksi (kg) | Rentang 80% |
|---|---|---|---|
| 30 Sep | Rabu | 65,6 | 44,9 – 77,7 |
| 1 Okt | Kamis | 51,3 | 30,6 – 63,4 |
| 2 Okt | Jumat | 71,1 | 50,5 – 83,3 |
| 3 Okt | Sabtu | 81,3 | 60,6 – 93,5 |
| 4 Okt | Minggu | 82,7 | 62,0 – 94,9 |
| 5 Okt | Senin | 87,7 | 67,0 – 99,8 |
| 6 Okt | Selasa | 70,2 | 49,5 – 82,3 |

## 15. Ringkasan Hasil

- Model **berhasil menangkap pola mingguan** (Senin ramai, Rabu–Kamis sepi).
- **Model terbaik: Ridge (paket H7)**, MAE 12,29 kg ≈ 16% dari rata-rata berat harian (±73 kg), R² 0,32.
- Model ML **tidak mengalahkan secara bermakna** baseline "rata-rata per hari" maupun Holt-Winters. Random Forest, Gradient Boosting, dan LightGBM bahkan lebih buruk.
- Pemeriksaan tambahan di luar notebook, yaitu evaluasi *rolling-origin* (meramal 7 hari ke depan berulang kali, 91 titik uji Juli–September), memberi MAE sekitar 18 kg (WAPE sekitar 25%) untuk baseline per hari. Angka September kemungkinan **lebih optimistis** dari kemampuan sebenarnya.
- Kesalahan terbesar terjadi pada lonjakan atau penurunan mendadak (mis. 12 Sep: aktual 121 kg vs perkiraan ±81; 28 Sep: 131 kg vs ±94) yang penyebabnya tidak ada di data.

**Klaim yang jujur untuk laporan:**

> *Model berhasil menangkap pola mingguan permintaan dan memprediksi berat cucian dengan selisih rata-rata sekitar 12–18 kg (±16–25%). Fluktuasi harian di luar pola mingguan belum dapat diprediksi karena data terbatas dan belum memuat faktor eksternal.*

## 16. Keterbatasan dan Hal yang Belum Dikerjakan

**Keterbatasan data dan model**
1. Data hanya ±5 bulan: pola tahunan dan hari raya tidak bisa dipelajari.
2. Tidak ada fitur eksternal (promo, cuaca, tanggal merah, pelanggan langganan).
3. Setelah pola mingguan dihilangkan, hampir tidak ada pola harian tersisa (autokorelasi residual mendekati 0).
4. Ramalan hanya valid sampai **7 hari ke depan**.
5. Pemilihan model memakai data September (lihat Tahap 9).
6. Status hari tutup 18–23 Juni belum dikonfirmasi ke pemilik UMKM.

**Hal yang belum ada di notebook ini**
- **MAPE belum dihitung.** Metrik yang dipakai: MAE, RMSE, WAPE, R². Bila tugas mensyaratkan MAPE, tambahkan ke fungsi `metrics()`. Hari tutup tidak masuk data uji, jadi nilai nol tidak jadi masalah.
- **Data dibaca dari file daily** lalu dipisah lewat `Dataset_Split`; `forecast_train.csv` dan `forecast_test.csv` hanya dipakai untuk verifikasi konsistensi. Hasilnya setara, tetapi bila tugas mensyaratkan membaca kedua file itu langsung, perlu penyesuaian kecil.
- **Algoritma yang tidak dipakai:** XGBoost, Prophet, SARIMAX.
- Evaluasi *rolling-origin* belum dimasukkan ke notebook.

## 17. Cara Menjalankan

**Google Colab**
1. Buka `forecasting_umkm.ipynb` di Colab.
2. Jalankan sel pertama; saat muncul tombol **Choose Files**, unggah ketiga CSV.
3. **Runtime → Run all**.
4. Dua file hasil (`umkm_forecast_model.joblib`, `forecast_7_hari.csv`) terunduh otomatis. File di Colab bersifat sementara, jadi pastikan sudah tersimpan.

**Lokal**
```bash
pip install pandas numpy scikit-learn statsmodels lightgbm matplotlib seaborn joblib jupyter
jupyter notebook forecasting_umkm.ipynb
```
Taruh ketiga CSV di folder yang sama. LightGBM bersifat opsional.

**Keluaran notebook**

| Keluaran | Keterangan |
|---|---|
| `umkm_forecast_model.joblib` | Model final 3 target, daftar fitur, kuantil residual |
| `forecast_7_hari.csv` | Ramalan 7 hari + rentang |
| Grafik | Hanya tampil di notebook, tidak disimpan sebagai file |

## 18. Memakai Model di Aplikasi

Isi `umkm_forecast_model.joblib`:

```python
{
  "models": {...},            # model per target
  "features": [...],          # daftar fitur H7 (urutan harus sama)
  "targets": [...],           # Total_Berat_kg, Total_Transaksi, Total_Omzet_Rp
  "resid_q": {...},           # kuantil residual 10% dan 90%
  "treat_zero_as_closed": True
}
```

Fungsi `build_features()` dan `forecast_next_days()` **tidak ikut tersimpan** di file joblib; salin keduanya dari notebook ke kode backend (mis. FastAPI atau Flask).

```python
import joblib, pandas as pd

bundle  = joblib.load("umkm_forecast_model.joblib")
history = pd.read_csv("riwayat_harian.csv", parse_dates=["Tanggal"])
hasil   = forecast_next_days(history, n_days=7)
```

Saran penggunaan:
- Tampilkan hasil sebagai **rentang** (mis. "Senin: 70–100 kg"), bukan satu angka.
- Riwayat harus **lengkap dan berurutan per hari**; hari tutup dicatat sebagai baris dengan `Total_Transaksi = 0`.
- **Latih ulang model setiap 2–4 minggu**.

## 19. Saran Pengembangan

| Prioritas | Perbaikan | Alasan |
|---|---|---|
| Tinggi | Kumpulkan data ≥ 12 bulan | Data pendek adalah batas utama kualitas |
| Tinggi | Tambah fitur eksternal: promo, cuaca, tanggal merah dan libur sekolah, jumlah pelanggan langganan | Lonjakan harian kemungkinan berasal dari faktor ini |
| Sedang | Model prediksi **mingguan** | Fluktuasi harian saling menutupi sehingga lebih stabil |
| Sedang | Evaluasi rolling-origin di notebook | Angka performa lebih kredibel |
| Sedang | Tambahkan MAPE, XGBoost, atau SARIMAX bila diperlukan tugas | Memenuhi ketentuan |
| Sedang | Konfirmasi hari tutup dan outlier 17 Mei | Kualitas data memengaruhi semua tahap |
| Rendah | Interval prediksi yang dikalibrasi lebih ketat | Setelah data bertambah |
