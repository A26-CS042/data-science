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
