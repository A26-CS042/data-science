# Kamus Data (Data Dictionary) — Dataset Transaksi JB Laundry

Dokumen ini merupakan panduan teknis standar untuk seluruh anggota tim (**Data Science**, **Gen AI**, dan **Full-Stack / Dasbor Streamlit**) dalam memahami struktur, definisi kolom, aturan pemakaian fitur, serta batasan dataset transaksi **UMKM JB Laundry**.

## 1. Ringkasan & Sumber Data (*Data Provenance*)

* **Jenis Sumber Data:** **100% Data Primer Asli** hasil digitalisasi buku pencatatan transaksi fisik **UMKM JB Laundry** *(bukan data dummy, sintetis, maupun data publik)*.
* **Periode Cakupan:** `2026-05-01` s/d `2026-09-29` (5 bulan operasional penuh / 152 hari kalender).
* **Skrip Pengolahan:** Seluruh proses pembersihan, audit, *feature engineering*, dan pembagian *train-test* didokumentasikan secara reproduksibel pada `notebooks/Cleaning_jbLaundry.ipynb`.

### Struktur Folder Repositori Dataset

```text
data-science/
├── DATA_DICTIONARY.md                            # Dokumen Kamus Data ini
├── README.md                                     # Informasi repositori Data Science A26-CS042
├── notebooks/
│   └── Cleaning_jbLaundry.ipynb                  # Notebook data wrangling & split dataset
└── data/
    ├── raw/
    │   ├── LogTransaksiJBLaundry.xlsx            # Arsip data mentah asli (Excel)
    │   └── LogTransaksiJBLaundry_NeedToClean.csv # Arsip data mentah sebelum cleaning (CSV)
    ├── processed/
    │   └── dataset_transaksi_clean.csv           # [Tim Streamlit & Gen AI] Data transaksi bersih (2.068 baris)
    ├── churn/                                    # [Tim Model Customer Churn]
    │   ├── dataset_churn_customer.csv            # Master profil pelanggan (226 pelanggan)
    │   ├── churn_train.csv                       # Data latih stratified 80% (180 pelanggan)
    │   └── churn_test.csv                        # Data uji stratified 20% (46 pelanggan)
    └── forecast/                                 # [Tim Model Demand Forecasting]
        ├── dataset_forecasting_daily.csv         # Master deret waktu harian utuh (152 hari)
        ├── forecast_train.csv                    # Data latih siap model, 0 NaN (116 hari)
        └── forecast_test.csv                     # Data uji siap model, 0 NaN (29 hari)
```

## 2. Riwayat Pembersihan & Audit Kualitas Data (*Data Wrangling Log*)

Transformasi dari data mentah (`2.072` baris) menjadi data bersih (`2.068` baris valid):

1. **Penghapusan Baris Rusak:** Menghapus **4 baris** yang kehilangan informasi transaksi krusial (`Nama_Pelanggan`, `Jenis_Pakaian`, `Jenis_Laundry`, atau `Harga(Rp)` kosong). Pengecekan duplikat identik menghasilkan **0 baris duplikat**.
2. **Standarisasi Teks & Tipe Data:**
   * Kolom `Tanggal` dikonversi ke format `YYYY-MM-DD`.
   * Kolom `Nama_Pelanggan`, `Jenis_Pakaian`, dan `Jenis_Laundry` diseragamkan ke format *Title Case* tanpa spasi berlebih (mis. `"biasa"` $\rightarrow$ `"Biasa"`, `"reguler"` $\rightarrow$ `"Reguler"`, `"KIlat"` $\rightarrow$ `"Kilat"`).
   * Nilai `"-"` pada `Jenis_Laundry` (`158` baris transaksi non-cuci seperti jasa setrika saja) diubah menjadi label **`"Khusus"`**.
   * Nilai kosong pada `Berat(kg)` (`332` baris transaksi satuan/non-cuci) diisi **`0.0`**, dan nilai kosong pada `Layanan_Tambahan` (`1.851` baris) diisi **`"Tidak Ada"`**.
3. **Audit & Validasi ke Buku Pencatatan Fisik:**
   * **Koreksi Salah Input (1 baris — `No. 1106`):** Transaksi `Tri` (`2026-07-20`, `Berat(kg) = 0.0`, `Harga(Rp) = 95.000`) terverifikasi pada buku fisik sebagai kategori **`Satuan`** (sebelumnya keliru tercatat sebagai `Biasa`) dan telah dikoreksi. Seluruh transaksi kiloan (`Biasa`) kini memiliki berat $> 0\text{ kg}$.
   * **Validasi Layanan Gratis (2 baris — `No. 1764` & `No. 2049`):** Transaksi `Wisma Sani` (`2026-09-08`) dan `Aldin` (`2026-09-28`) bernilai `Harga(Rp) = 0`. Keduanya terverifikasi sebagai transaksi **gratis/garansi yang sah** dan dipertahankan karena tetap memengaruhi beban kerja serta frekuensi kunjungan pelanggan.
   * **Validasi Hari Tanpa Transaksi (7 hari):** Tanggal `2026-05-27` serta rentang `2026-06-18` s/d `2026-06-23` bernilai `0` pada data harian karena toko **resmi tutup/libur operasional** sesuai buku fisik *(bukan data hilang)*.

## 3. Kamus Data per Dataset

### A. Dataset Transaksi Bersih — `data/processed/dataset_transaksi_clean.csv`

* **Pengguna Utama:** Tim Dasbor Streamlit & Tim Gen AI.
* **Dimensi:** `2.068` baris, `8` kolom (`0` *missing values*, `253` pelanggan unik).
* **Granularitas:** 1 baris = 1 nota transaksi masuk.

| Nama Kolom | Tipe Data | Peran / Kegunaan | Deskripsi & Aturan Nilai | Contoh Nilai |
| :--- | :--- | :--- | :--- | :--- |
| `No` | `int` | ID Baris | Nomor urut kronologis transaksi (`1` s/d `2068`). | `1`, `2068` |
| `Nama_Pelanggan` | `string` | Dimensi / Grouping | Nama pelanggan terstandardisasi (*Title Case*). | `Selfi`, `Iva Pandu` |
| `Tanggal` | `date` | Dimensi Waktu | Tanggal transaksi masuk (`YYYY-MM-DD`). | `2026-05-01` |
| `Jenis_Pakaian` | `categorical` | Dimensi / Filter | Kategori cucian: `Biasa` (68,2%), `Biasa, Satuan` (16,0%), `Satuan` (15,9%). | `Biasa`, `Satuan` |
| `Jenis_Laundry` | `categorical` | Dimensi / Filter | Kecepatan layanan: `Reguler` (85,1%), `Khusus`, `Express`, `Kilat`. | `Reguler`, `Khusus` |
| `Layanan_Tambahan` | `categorical` | Dimensi / Filter | Jasa ekstra (`Setrika`, `Treatment`, `Setrika Express`, dll.) atau `Tidak Ada`. | `Tidak Ada`, `Treatment` |
| `Berat(kg)` | `float` | Metrik Operasional | Berat cucian kiloan (kg). Bernilai `0.0` untuk transaksi murni `Satuan`/non-cuci. Rentang: `0.0` – `22.2` (rata-rata `5.38`, atau `6.39` khusus `Berat > 0`). | `3.5`, `0.0` |
| `Harga(Rp)` | `int` | Metrik Finansial | Total biaya transaksi (IDR). Rentang: `0` – `261.000` (rata-rata `54.608`, median `46.000`). Nilai `0` adalah layanan gratis/garansi sah. | `24500`, `0` |

### B. Dataset Demand Forecasting — Folder `data/forecast/`

* **Pengguna Utama:** Tim Model Prediksi Permintaan (*Demand Forecasting*).
* **Daftar File & Dimensi:**
  * `dataset_forecasting_daily.csv`: `152` baris, `21` kolom (`2026-05-01` s/d `2026-09-29`). Master harian utuh untuk EDA/visualisasi; 7 baris pertama (`1`–`7 Mei`) memiliki `NaN` pada kolom `Lag_*` dan `Rolling_*`.
  * `forecast_train.csv`: `116` baris, `20` kolom (`2026-05-08` s/d `2026-08-31`, **`0 NaN`**, kolom `Dataset_Split` telah dihapus).
  * `forecast_test.csv`: `29` baris, `20` kolom (`2026-09-01` s/d `2026-09-29`, **`0 NaN`**, kolom `Dataset_Split` telah dihapus).
* **Granularitas:** 1 baris = 1 hari operasional (termasuk 7 hari tutup yang diisi `0` agar deret waktu kontinyu).

> **PERINGATAN ANTI-DATA LEAKAGE (WAJIB DIBACA):**
> Pada `forecast_train.csv` dan `forecast_test.csv`, kolom yang mencatat kejadian **pada hari yang sama** (`Total_Omzet_Rp`, `Order_Biasa`, `Order_Satuan`, `Order_Express_Kilat`, `Order_Layanan_Tambahan`, `Pelanggan_Unik`) **TIDAK BOLEH** dimasukkan langsung sebagai fitur input ($X$) untuk memprediksi permintaan hari itu sendiri, karena nilainya baru diketahui setelah hari berakhir. Gunakan hanya sebagai referensi EDA atau buat versi *lag*-nya terlebih dahulu jika ingin dipakai.

| Nama Kolom | Tipe Data | Peran dalam Modeling | Deskripsi & Aturan Nilai |
| :--- | :--- | :--- | :--- |
| `Tanggal` | `date` | Indeks Waktu (Non-Fitur) | Tanggal harian berurutan (`YYYY-MM-DD`). |
| `Total_Berat_kg` | `float` | **Target Utama ($y_1$)** | Total berat cucian masuk harian (kg) untuk estimasi beban mesin & staf. |
| `Total_Transaksi` | `int` | **Target Alternatif ($y_2$)** | Total jumlah nota order masuk harian. |
| `Total_Omzet_Rp` | `int` | Referensi Saja *(Jangan Jadi $X$)* | Total pendapatan harian (IDR). |
| `Order_Biasa` | `int` | Referensi Saja *(Jangan Jadi $X$)* | Jumlah transaksi harian yang mengandung pakaian kiloan (`Biasa`). |
| `Order_Satuan` | `int` | Referensi Saja *(Jangan Jadi $X$)* | Jumlah transaksi harian yang mengandung pakaian `Satuan`. |
| `Order_Express_Kilat` | `int` | Referensi Saja *(Jangan Jadi $X$)* | Jumlah transaksi layanan cepat (`Express` atau `Kilat`) pada hari tersebut. |
| `Order_Layanan_Tambahan` | `int` | Referensi Saja *(Jangan Jadi $X$)* | Jumlah transaksi yang memakai layanan tambahan pada hari tersebut. |
| `Pelanggan_Unik` | `int` | Referensi Saja *(Jangan Jadi $X$)* | Jumlah pelanggan unik yang bertransaksi pada hari tersebut. |
| `Hari_Ke` | `int` | **Fitur Input ($X$)** | Indeks hari dalam minggu (`0` = Senin s/d `6` = Minggu). |
| `Nama_Hari` | `string` | Label Referensi | Nama hari dalam bahasa Inggris (`Monday` s/d `Sunday`). |
| `Is_Weekend` | `int` | **Fitur Input ($X$)** | Indikator biner akhir pekan: `1` = Sabtu/Minggu, `0` = Senin–Jumat. |
| `Tanggal_Bulan` | `int` | **Fitur Input ($X$)** | Tanggal kalender dalam bulan (`1` s/d `31`) untuk menangkap pola tanggal gajian. |
| `Bulan` | `int` | **Fitur Input ($X$)** | Nomor bulan kalender (`5` = Mei s/d `9` = September). |
| `Lag_1_Berat` | `float` | **Fitur Input ($X$)** | Total berat cucian 1 hari sebelumnya ($t - 1$). |
| `Lag_7_Berat` | `float` | **Fitur Input ($X$)** | Total berat cucian 7 hari sebelumnya / hari yang sama minggu lalu ($t - 7$). |
| `Rolling_Mean_7_Berat` | `float` | **Fitur Input ($X$)** | Rata-rata bergerak `Total_Berat_kg` selama 7 hari terakhir sebelum hari $t$. |
| `Lag_1_Transaksi` | `float` | **Fitur Input ($X$)** | Total jumlah transaksi 1 hari sebelumnya ($t - 1$). |
| `Lag_7_Transaksi` | `float` | **Fitur Input ($X$)** | Total jumlah transaksi 7 hari sebelumnya ($t - 7$). |
| `Rolling_Mean_7_Transaksi` | `float` | **Fitur Input ($X$)** | Rata-rata bergerak `Total_Transaksi` selama 7 hari terakhir sebelum hari $t$. |
| `Dataset_Split` | `string` | Metadata Split *(Hanya di Master)* | Penanda baku: `Train (Mei-Ags)` vs `Test (Sept)`. Tidak ada di `forecast_train/test.csv`. |

### C. Dataset Customer Churn — Folder `data/churn/`

* **Pengguna Utama:** Tim Model Prediksi Customer Churn & Tim Gen AI.
* **Daftar File & Dimensi:**
  * `dataset_churn_customer.csv`: `226` pelanggan, `15` kolom (`0 NaN`).
  * `churn_train.csv`: `180` pelanggan, `15` kolom (`0 NaN`) — 80% *Stratified Split*.
  * `churn_test.csv`: `46` pelanggan, `15` kolom (`0 NaN`) — 20% *Stratified Split*.
* **Granularitas:** 1 baris = 1 pelanggan unik yang bertransaksi selama **Periode Observasi (`2026-05-01` s/d `2026-08-31`)**. *(27 pelanggan baru yang baru pertama kali datang di bulan September tidak masuk tabel ini karena belum memiliki riwayat observasi).*
* **Definisi Label Target (`Churn`):**
  * **`1` (Churn):** Pelanggan yang bertransaksi di periode Mei–Agustus, tetapi **tidak melakukan transaksi sama sekali sepanjang bulan September (`2026-09-01` s/d `2026-09-29`)**.
  * **`0` (Aktif):** Pelanggan yang kembali melakukan minimal 1 transaksi pada bulan September.

| Nama Kolom | Tipe Data | Peran dalam Modeling | Deskripsi & Aturan Nilai |
| :--- | :--- | :--- | :--- |
| `Nama_Pelanggan` | `string` | ID Pelanggan *(Jangan Jadi $X$)* | Identitas unik pelanggan untuk pengelompokan dan tindak lanjut retensi. |
| `Transaksi_Pertama` | `date` | Referensi *(Jangan Jadi $X$)* | Tanggal kunjungan pertama pada periode observasi (Mei–Agustus). |
| `Transaksi_Terakhir` | `date` | Referensi *(Jangan Jadi $X$)* | Tanggal kunjungan terakhir pada periode observasi (Mei–Agustus). |
| `Frequency` | `int` | **Fitur Input ($X$)** | Total frekuensi transaksi pelanggan selama Mei–Agustus (`1` s/d `67`). |
| `Total_Belanja_Rp` | `int` | **Fitur Input ($X$)** | Akumulasi pengeluaran pelanggan (*Monetary*) selama Mei–Agustus (IDR). |
| `Rata_Belanja_Rp` | `int` | **Fitur Input ($X$)** | Rata-rata pengeluaran per transaksi (IDR). |
| `Total_Berat_kg` | `float` | **Fitur Input ($X$)** | Akumulasi berat cucian kiloan selama Mei–Agustus (kg). |
| `Rata_Berat_kg` | `float` | **Fitur Input ($X$)** | Rata-rata berat cucian per kedatangan (kg). |
| `Rasio_Express_Kilat` | `float` | **Fitur Input ($X$)** | Proporsi transaksi layanan cepat `Express`/`Kilat` (`0.000` s/d `1.000`). |
| `Rasio_Satuan` | `float` | **Fitur Input ($X$)** | Proporsi transaksi yang melibatkan pakaian `Satuan` (`0.000` s/d `1.000`). |
| `Freq_Layanan_Tambahan` | `int` | **Fitur Input ($X$)** | Jumlah transaksi pelanggan yang menggunakan layanan tambahan. |
| `Rata_Jeda_Hari` | `float` | **Fitur Input ($X$)** | Rata-rata selisih hari antar-kedatangan. Bernilai **`-1.0`** khusus pelanggan yang baru datang 1 kali (sentinel untuk model berbasis pohon). |
| `Recency_Hari` | `int` | **Fitur Input ($X$)** | Selisih hari dari `Transaksi_Terakhir` hingga tanggal batas observasi `2026-08-31` (`0` s/d `122`). |
| `Tenure_Hari` | `int` | **Fitur Input ($X$)** | Rentang lama berlangganan (`Transaksi_Terakhir` $-$ `Transaksi_Pertama` dalam hari). Bernilai `0` jika hanya 1 kali datang atau hanya datang di 1 tanggal. |
| `Churn` | `int` | **Target Label ($y$)** | `1` = Churn (tidak kembali di Sept), `0` = Aktif (kembali di Sept). |

## 4. Strategi Pembagian Data & Distribusi Kelas

| Jalur Model | Metode Split | File Train | File Test | Jaminan Anti-Leakage |
| :--- | :--- | :--- | :--- | :--- |
| **Demand Forecasting** | *Time-Based Split* (Kronologis, tanpa acak) | `forecast_train.csv` (`116` hari: 8 Mei – 31 Ags) | `forecast_test.csv` (`29` hari: 1 – 29 Sept) | $\max(\text{Tanggal\_train}) < \min(\text{Tanggal\_test})$; seluruh fitur `Lag` & `Rolling` hanya memakai data $\le t - 1$. |
| **Customer Churn** | *Stratified Split* 80:20 (`random_state=42`) | `churn_train.csv` (`180` pelanggan) | `churn_test.csv` (`46` pelanggan) | Seluruh fitur $X$ dihitung hanya dari data Mei–Agustus, label $y$ dari September; 0 pelanggan beririsan antar-split. |

### Distribusi Kelas Target (`Customer Churn`)

Proporsi kelas tergolong cukup seimbang (*moderately balanced*, sekitar 58:42), namun evaluasi tetap disarankan memprioritaskan **`Recall` (kelas Churn = 1)**, **`F1-Score`**, dan **`ROC-AUC`**:

| Subset Dataset | Total Baris | Churn (`1`) | Aktif (`0`) | Rasio Churn : Aktif |
| :--- | :--- | :--- | :--- | :--- |
| `dataset_churn_customer.csv` | `226` | `131` | `95` | `58.0% : 42.0%` |
| `churn_train.csv` | `180` | `104` | `76` | `57.8% : 42.2%` |
| `churn_test.csv` | `46` | `27` | `19` | `58.7% : 41.3%` |

## 5. Keterbatasan Data (*Known Limitations*)

1. **Identitas Pelanggan Berbasis Nama Panggilan:** Buku pencatatan fisik tidak mencatat nomor HP/ID pelanggan. Kemungkinan terdapat variasi ejaan untuk orang yang sama (mis. `Deni`/`Denny`/`Deny`, `Desi`/`Desy`/`Dessy`, `Taufik`/`Taufiq`) atau dua orang berbeda dengan nama panggilan sama. Variasi nama dibiarkan sesuai buku asli untuk menghindari penggabungan keliru tanpa konfirmasi langsung.
2. **Rentang Musiman 5 Bulan:** Data mencakup periode Mei–September 2026 sehingga sudah kuat menangkap pola mingguan dan siklus bulanan (tanggal gajian), tetapi belum menangkap pola musiman tahunan penuh (*annual seasonality*) seperti bulan Ramadan/Idulfitri atau pergantian penuh musim hujan–kemarau.
3. **Nilai Sentinel `-1.0` pada `Rata_Jeda_Hari`:** Aman digunakan langsung untuk model berbasis pohon (*Random Forest*, *XGBoost*, *LightGBM*). Jika menggunakan model linear (*Logistic Regression* / *SVM*), disarankan menambahkan fitur indikator biner `Is_One_Time_Customer` (`Frequency == 1`) dan melakukan *scaling* fitur terlebih dahulu.
4. **Dampak 7 Hari Tutup pada Forecasting:** Tujuh hari tutup operasional (`27 Mei` & `18–23 Juni`) tercatat sebagai `0` pada `forecast_train.csv`. Tim Forecasting dapat mempertimbangkan penambahan fitur biner `Is_Store_Closed` atau evaluasi sensitivitas terhadap hari libur agar prediksi hari normal tidak tertarik turun.