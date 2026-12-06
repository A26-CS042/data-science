# Definisi Metrik Bisnis & Spesifikasi Query Agregasi Kas (CS042-46)

Dokumen ini menjadi acuan resmi tim Data Science untuk perhitungan metrik keuangan, rekapitulasi kas harian, dan analitik dasbor pemilik pada sistem **JB Laundry POS MVP** (`A26-CS042`).  
Seluruh definisi kolom dan query diselaraskan dengan skema PostgreSQL pada `jb-laundry-pos` (`backend/prisma/schema.prisma`) serta temuan pembersihan data pada [`DATA_DICTIONARY.md`](../DATA_DICTIONARY.md).

---

## 1. Prinsip Dasar Perhitungan Data Bisnis

| Aturan | Spesifikasi Resmi DS | Alasan Bisnis |
|---|---|---|
| **Zona Waktu Outlet** | Seluruh batas hari (`YYYY-MM-DD`) dan pengelompokan tren memakai **`Asia/Jakarta` (WIB)**. | Transaksi pukul `00:10 WIB` harus masuk hari kalender outlet tersebut, bukan hari sebelumnya akibat konversi UTC. |
| **Order Dibatalkan (`CANCELLED`)** | Order berstatus `CANCELLED` **tidak dihitung** dalam jumlah order, total berat (kg), total tagihan, maupun kas masuk. | Mencegah pembengkakan omzet dan beban kerja dari nota batal. |
| **Order Sah Bernilai Rp0** | Order non-`CANCELLED` dengan `total_price = 0` (garansi/gratis) **tetap dihitung** pada `orders_count` dan `total_weight_kg`. | Selaras dengan audit buku kas fisik (`DATA_DICTIONARY.md` butir `No. 1764` & `No. 2049`): layanan gratis tetap memengaruhi beban cucian. |
| **Privasi Data Laporan** | Rekap laporan cetak/dasbor tidak menampilkan nomor HP (`customer_phone`) atau alamat pelanggan. | Kepatuhan minimisasi PII pada laporan operasional. |

---

## 2. Pemisahan Kas Masuk (*Cash Basis*) vs Omzet Tagihan (*Order Basis*)

Untuk menghindari kekeliruan saat pencocokan dengan buku kas fisik pada sesi UAT (`CS042-98`), aplikasi memisahkan dua metrik keuangan berikut secara tegas:

1. **Kas Masuk / Total Debit (`cash_in`) — *Cash Basis***
   - **Sumber:** `transactions.amount` dikelompokkan berdasarkan `transactions.paid_at` (dikonversi ke WIB).
   - **Pemisahan Metode Bayar:** Selalu mengembalikan ketiga metode (`CASH`, `QRIS`, `BCA_TRANSFER`) walau bernilai `0`.
   - **Kegunaan:** Menggantikan rekap uang masuk harian di buku kas fisik dan menjadi total utama pada Laporan Rekapitulasi Kas PDF (`CS042-84` / `CS042-85`).

2. **Total Tagihan / Omzet Order (`total_billed`) — *Order Basis***
   - **Sumber:** `orders.total_price` dikelompokkan berdasarkan `orders.created_at` (dikonversi ke WIB).
   - **Kegunaan:** Menunjukkan nilai penjualan jasa dari nota yang masuk pada periode tersebut (setara dengan kolom `Total_Omzet_Rp` pada `dataset_forecasting_daily.csv`), meskipun sebagian nota belum dilunasi saat order dibuat.

3. **Piutang / Sisa Tagihan (`outstanding`)**
   - **Rumus:** `GREATEST(SUM(orders.total_price) - SUM(transactions.amount untuk order periode tersebut), 0)`
   - **Makna:** Total tagihan order yang dibuat pada periode terpilih yang hingga saat ini belum dibayar (termasuk memperhitungkan pelunasan/cicilan yang masuk setelah periode berakhir).

4. **Metrik Turunan Operasional:**
   - **Jumlah Order (`orders_count`):** `COUNT(*)` order non-`CANCELLED`.
   - **Total Beban Cucian (`total_weight_kg`):** `ROUND(SUM(weight_kg), 2)` untuk memantau kapasitas mesin cuci/setrika.
   - **Rata-rata Nilai Transaksi / *Average Order Value* (`avg_order_value_rp`):** `total_billed / orders_count` (bernilai `0` jika `orders_count = 0`).

---

## 3. Spesifikasi Query Agregasi SQL

Implementasi query PostgreSQL lengkap tersedia pada [`docs/query_agregasi_kas_metrik.sql`](./query_agregasi_kas_metrik.sql), mencakup 5 kelompok query:

1. **Query `1A` — Rekap Kas Masuk & Pemisahan per Metode Bayar (`CASH`, `QRIS`, `BCA_TRANSFER`):**
   Menjamin seluruh metode bayar tetap tampil meski transaksi nihil (*empty state*), menggunakan `JOIN orders` untuk menyaring `o.order_status <> 'CANCELLED'`.
2. **Query `1B` — Ringkasan Operasional Order, Tagihan, Piutang & AOV:**
   Menghitung `orders_count`, `total_weight_kg`, `total_billed`, `outstanding`, dan `avg_order_value_rp`.
3. **Query `2` — Tren Omzet & Kas Masuk (`day` | `week` | `month`):**
   Memakai `date_trunc(:granularity, ...)` pada timestamp WIB (minggu dimulai hari **Senin**) serta `generate_series()` agar periode tanpa transaksi tetap menghasilkan nilai `0` untuk grafik Recharts.
4. **Query `3` — Distribusi Layanan 3-Dimensi DS + Pangsa Omzet (%):**
   Mengelompokkan order berdasarkan `laundry_type`, `clothing_type`, dan `additional_service`, lengkap dengan `revenue_share_pct` untuk memantau kontribusi layanan satuan vs kiloan (`CS042-69`).
5. **Query `4` & `5` — Rincian Laporan Kas PDF (`CS042-84`) & Baseline 4-Minggu (`load-projection`):**
   Menyediakan daftar transaksi kas masuk terurut kronologis untuk ekspor PDF serta fallback rata-rata 4 hari yang sama di minggu sebelumnya saat layanan model FastAPI offline.

---

## 4. Hasil Review Kesesuaian terhadap Backend Express (`jb-laundry-pos` PR #5 & PR #6)

Berdasarkan pemeriksaan kode `backend/src/services/dashboard.service.ts` (PR #5 / `CS042-83`) dan `backend/src/services/report.service.ts` (PR #6 / `CS042-84`):

### Sudah Sesuai Standar DS
- Zona waktu `Asia/Jakarta` diterapkan konsisten melalui helper `dateRange.ts` dan konversi SQL `(col AT TIME ZONE 'UTC') AT TIME ZONE 'Asia/Jakarta'`.
- Periode kosong pada `revenue-trend` sudah di-*zero-fill* (`buildTrendSeries`), dan empty state mengembalikan HTTP `200` dengan nilai `0`.
- `outstanding` sudah menghitung pembayaran yang terkait dengan order pada periode terkait.
- Distribusi layanan sudah memakai standar 3 dimensi DS (`LAUNDRY_TYPE`, `CLOTHING_TYPE`, `ADDITIONAL_SERVICE`).
- Laporan kas PDF (`report.service.ts`) menghitung ringkasan dan tabel rincian dari sumber baris transaksi yang sama dan tidak mengekspos nomor HP pelanggan.

### Catatan Koordinasi untuk Tim Full-Stack (Daffa & Oldy)
1. **Filter `order_status <> 'CANCELLED'` pada query `transactions`:**  
   Pada `getCashSummary`, `getRevenueTrend` (`cashRows`), dan `getCashReport`, query ke tabel `transactions` hanya memfilter `paid_at`. Selama endpoint pembatalan order menolak atau menghapus pembayaran order batal, hasilnya aman; namun sebagai pengaman ekstra (*defense in depth*), disarankan menambahkan kondisi `order: { order_status: { not: 'CANCELLED' } }` (Prisma) / `JOIN orders o ... AND o.order_status <> 'CANCELLED'` (SQL).
2. **Penjelasan Label di UI Dasbor (`CS042-20`):**  
   Pastikan antarmuka frontend membedakan label **"Kas Masuk (Cash In)"** (dari `cash_in.total`, dasar buku kas masuk) dan **"Total Tagihan / Omzet Order"** (dari `orders.total_billed`) agar pemilik outlet tidak bingung jika ada nota `UNPAID` atau pelunasan lintas hari.
3. **Konsistensi Real-Time vs Tabel `daily_cash_recap`:**  
   Pendekatan query langsung ke `orders` dan `transactions` secara *real-time* disepakati oleh DS untuk MVP agar angka dasbor dan PDF selalu sinkron tanpa menunggu *batch job* ke tabel `daily_cash_recap`.

---

## 5. Uji Rekonsiliasi & *Golden Reference* (`dataset_transaksi_clean.csv` vs EDA)

### A. Hasil Rekonsiliasi Dataset Primer (1 Mei – 29 September 2026)
- **Konsistensi antar-dataset DS (`0` selisih):**
  - `data/processed/dataset_transaksi_clean.csv` (`2.068` baris): total **`2.068` transaksi**, berat **`11.120,4 kg`**, omzet tagihan **`Rp112.929.100`**.
  - `data/forecast/dataset_forecasting_daily.csv` (`152` hari): penjumlahan `Total_Transaksi` = **`2.068`**, `Total_Berat_kg` = **`11.120,4 kg`**, `Total_Omzet_Rp` = **`Rp112.929.100`** (`0` selisih).
- **Aturan Rekonsiliasi Metode Pembayaran di PostgreSQL:**
  - `dataset_transaksi_clean.csv` berasal dari buku kas fisik yang belum mencatat pemisahan `CASH` / `QRIS` / `BCA_TRANSFER`. Pada sistem aplikasi (tabel `transactions`), seluruh periode wajib memenuhi identitas:
    `SUM(CASH) + SUM(QRIS) + SUM(BCA_TRANSFER) == Total Kas Masuk (cash_in.total)` dengan selisih **`0`**, dan `SUM(share_pct) == 100%` saat `cash_in.total > 0`.
- **Peak Day Historis (Dataset Primer):**
  - Berdasarkan omzet tertinggi: **`2026-06-14`** (`Rp1.538.000`, `26` order).
  - Berdasarkan berat tertinggi: **`2026-06-13`** (`154,7 kg`).

### B. Sampel *Golden Reference* untuk Verifikasi Backend & Frontend (Daffa & Oldy)

1. **Sampel 1 Hari (`2026-09-29`):**
   - `orders_count`: **`19`** | `total_weight_kg`: **`86,1 kg`** | `total_billed`: **`Rp877.000`** | `avg_order_value_rp`: **`Rp46.157,89`**
   - Rincian `laundry_type`: `Reguler` = `18` order (`Rp841.000`), `Kilat` = `1` order (`Rp36.000`).

2. **Sampel 1 Minggu (`2026-09-23` s/d `2026-09-29`):**
   - `orders_count`: **`100`** | `total_weight_kg`: **`571,3 kg`** | `total_billed`: **`Rp5.293.500`** | `avg_order_value_rp`: **`Rp52.935,00`**
   - Rincian harian:
     - `2026-09-23`: `5` order | `26,4 kg` | `Rp234.500`
     - `2026-09-24`: `10` order | `78,6 kg` | `Rp657.000`
     - `2026-09-25`: `12` order | `84,2 kg` | `Rp660.000`
     - `2026-09-26`: `17` order | `84,1 kg` | `Rp1.046.000`
     - `2026-09-27`: `16` order | `80,8 kg` | `Rp660.000`
     - `2026-09-28`: `21` order | `131,1 kg` | `Rp1.159.000`
     - `2026-09-29`: `19` order | `86,1 kg` | `Rp877.000`
   - Distribusi 1 minggu (`clothing_type`): `Biasa` = `72` (`Rp3.423.500`), `Biasa, Satuan` = `15` (`Rp1.272.000`), `Satuan` = `13` (`Rp598.000`).
   - Distribusi 1 minggu (`laundry_type`): `Reguler` = `86` (`Rp4.591.500`), `Khusus` = `8` (`Rp298.000`), `Kilat` = `4` (`Rp200.000`), `Express` = `2` (`Rp204.000`).

---

## 6. Query Riwayat Harian untuk `POST /api/v1/predict-demand` (`CS042-78`)

**Query `7`** pada [`docs/query_agregasi_kas_metrik.sql`](./query_agregasi_kas_metrik.sql) menghasilkan deret waktu harian kontinu (14–30 hari terakhir) berkolom tepat `Tanggal`, `Total_Berat_kg`, `Total_Transaksi`, dan `Total_Omzet_Rp` (dengan `generate_series` mengisi `0` untuk hari tutup/tanpa order) agar siap diteruskan ke `history[]` pada endpoint `POST /api/v1/predict-demand` di `ai-service`.
