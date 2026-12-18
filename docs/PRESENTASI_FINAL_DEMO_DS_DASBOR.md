# Materi Presentasi Final & Skenario Demo Dasbor Analitik DS (`CS042-111`)

* **Program:** Capstone Asah 2026 (Dicoding Indonesia x GoTo) — Tim **A26-CS042** (Mitra UMKM: **JB Laundry**, Duren Sawit, Jakarta Timur)
* **Tiket Linear:** [CS042-111](https://linear.app/factiven/issue/CS042-111/ds-nabil-finalisasi-notebook-edavisualisasi-repo-data-science-and) (Parent: [CS042-27](https://linear.app/factiven/issue/CS042-27/all-finalisasi-repositori-github-and-persiapan-presentasi-final))
* **Presenter (Bagian Data Science & Dasbor):** Nabil Muhammad Ramadhan (DS — `DS009B6Y1302`)
* **Aset Visual Pendukung Slide:**
  * [`artifacts/eda_fluktuasi_harian_senin_minggu.png`](../artifacts/eda_fluktuasi_harian_senin_minggu.png)
  * [`artifacts/eda_adopsi_layanan_tambahan.png`](../artifacts/eda_adopsi_layanan_tambahan.png)
  * [`artifacts/hasil_analisis_harian_senin_minggu.csv`](../artifacts/hasil_analisis_harian_senin_minggu.csv) · [`artifacts/hasil_analisis_layanan_tambahan.csv`](../artifacts/hasil_analisis_layanan_tambahan.csv)
* **Acuan Teknis Terkait:** [`DATA_DICTIONARY.md`](../DATA_DICTIONARY.md) · [`docs/METRIK_BISNIS_DAN_AGREGASI_KAS.md`](./METRIK_BISNIS_DAN_AGREGASI_KAS.md) · [`models/forecasting/README.md`](../models/forecasting/README.md)

---

## 1. Outline Pemaparan Temuan Bisnis & Dasbor (6 Slide)

### Slide 1 — Peran Data Science pada Masalah JB Laundry
* **Masalah UMKM:** Pencatatan nota & rekap kas manual menyita 30–60 menit/hari, tidak ada pemisahan analitik layanan kiloan vs satuan, dan belum ada visibilitas hari sibuk maupun risiko pelanggan berhenti berlangganan (*churn*).
* **Sumber Data Primer:** **2.072** baris buku kas asli (1 Mei – 29 September 2026) → **2.068 transaksi bersih** pada **145 hari operasional aktif** (`253` pelanggan unik, total omzet **Rp112.929.100**, total berat **11.120,4 kg**), lengkap dengan audit buku fisik (koreksi `No. 1106`, validasi 2 order garansi Rp0 `No. 1764` & `No. 2049`, serta validasi 7 hari tutup operasional).
* **Speaker Notes:**
  > "Seluruh analisis dan model Data Science kami dibangun dari 100% data primer buku kas fisik JB Laundry periode Mei–September 2026, bukan data dummy. Dari 2.072 catatan mentah, kami lakukan audit ketepatan data bersama mitra hingga diperoleh 2.068 transaksi bersih sebagai fondasi dasbor kasir, model Demand Forecasting, dan model Customer Churn."

### Slide 2 — Temuan Bisnis 1: Siklus Mingguan Berbentuk U & Puncak Beban Kerja
* **Visual:** [`artifacts/eda_fluktuasi_harian_senin_minggu.png`](../artifacts/eda_fluktuasi_harian_senin_minggu.png)
* **Angka Kunci (`n = 145 hari aktif`):**
  * **Puncak Antrean — Senin:** rata-rata **17,00 transaksi/hari**, beban **94,71 kg/hari**, omzet **Rp920.357/hari** (`total Rp19.327.500` dari 21 hari Senin).
  * **Lonjakan Akhir Pekan (Jumat–Minggu):** Jumat (**14,43** trx; **82,03 kg**), Sabtu (**15,52** trx; **82,99 kg**), Minggu (**16,10** trx; **85,42 kg**).
  * **Titik Terlengang — Rabu & Kamis:** Rabu (**10,60** trx; **56,23 kg**; **Rp647.080/hari**) dan Kamis (**11,95** trx; **61,05 kg**; **Rp647.025/hari**). Beban cucian hari Senin **68,44% lebih berat** daripada hari Rabu.
* **Speaker Notes:**
  > "Analisis harian menunjukkan pola berbentuk huruf U: permintaan mulai menanjak Jumat hingga Minggu dan mencapai puncaknya pada hari Senin akibat akumulasi cucian akhir pekan—dengan beban cucian 68,44% lebih berat dibanding hari Rabu. Temuan ini menjadi dasar penjadwalan staf kasir serta fitur utama pada model prediksi beban harian."

### Slide 3 — Temuan Bisnis 2: Adopsi Layanan Tambahan & Nilai Layanan 3-Dimensi
* **Visual:** [`artifacts/eda_adopsi_layanan_tambahan.png`](../artifacts/eda_adopsi_layanan_tambahan.png)
* **Angka Kunci (`n = 2.068 transaksi`):**
  * **Tingkat Adopsi Add-On:** **221 transaksi (10,69%)** memakai layanan tambahan (kontribusi **9,16%** omzet / **Rp10.342.000**), didominasi **Setrika** (`169` trx / `8,17%`), **Treatment** (`32` trx / `1,55%`, rata-rata **Rp55.250**), dan **Setrika Express** (`11` trx / `0,53%`).
  * **Insight Perbandingan Nilai Transaksi:** Rata-rata nilai transaksi *Dengan Layanan Tambahan* (**Rp46.796**) tampak lebih rendah daripada *Tanpa Layanan Tambahan* (**Rp55.543**) karena 76,47% pesanan ber-add-on adalah jasa **Setrika kiloan saja** (~Rp6.084/kg), sedangkan kelompok tanpa add-on memuat item **Satuan** & **Biasa, Satuan** (34,71%) yang bernilai nominal tinggi per nota.
  * **Rekomendasi Bisnis:** Menggantikan 9 kode layanan lama menjadi **standar 3-dimensi DS** (`Jenis_Pakaian` × `Jenis_Laundry` × `Layanan_Tambahan`), mendorong *upselling* **Treatment** pada order satuan dan promo bundling **Setrika** di hari sepi (Rabu–Kamis).
* **Speaker Notes:**
  > "Dari sisi portofolio layanan, kami membakukan skema 3-dimensi agar selaras antara kasir POS, parser WhatsApp AI, dan analitik DS. Kami juga menemukan peluang upselling: add-on Treatment memiliki rata-rata nilai transaksi Rp55.250, sementara hari sepi Rabu–Kamis cocok untuk promo bundling setrika."

### Slide 4 — Arsitektur Metrik Keuangan Dasbor (`CS042-46` & `CS042-20`)
* **Poin Slide:**
  * **Pemisahan Tegas *Cash Basis* vs *Order Basis*:**
    * **Kas Masuk / Debit (`transactions.paid_at`, WIB):** dipisah per metode bayar (**Cash**, **QRIS**, **Transfer BCA** — selalu tampil meski 0).
    * **Total Tagihan / Omzet Order (`orders.created_at`, WIB):** mengecualikan `CANCELLED` (namun mempertahankan order garansi Rp0), plus perhitungan **Piutang (`outstanding`)** dan **AOV**.
  * **Konsistensi Grafik Dasbor & PDF:** Tren `day` / `week` (mulai Senin) / `month` di-*zero-fill* agar grafik tidak bolong, dan laporan cetak PDF A4 memakai baris transaksi yang sama tanpa mengekspos PII nomor HP.
  * **Uji Rekonsiliasi Dataset:** `2.068` order, `11.120,4 kg`, `Rp112.929.100` (`0` selisih antara tabel transaksi bersih & seri harian).
* **Speaker Notes:**
  > "Agar angka dasbor cocok 100% dengan buku kas fisik saat UAT, kami memisahkan kas masuk aktual berdasarkan tanggal bayar (`paid_at`) per metode Cash, QRIS, dan Transfer BCA dari total tagihan order berdasarkan tanggal nota dibuat (`created_at`). Seluruh pengelompokan tanggal memakai zona waktu Asia/Jakarta dan mengecualikan order batal."

### Slide 5 — Prediksi Beban Harian (Demand Forecasting) & Integrasi Aplikasi
* **Poin Slide:**
  * **Model Produksi:** **Ridge Regression (`alpha = 5`)** paket fitur **H7** (fitur kalender, sinus/kosinus hari, efek tanggal gajian `>= 25 | <= 3`, serta lag & rolling 7/14/21 hari) pada 3 target sekaligus (`Total_Berat_kg`, `Total_Transaksi`, `Total_Omzet_Rp`) + interval ±80%.
  * **Performa Uji (September 2026, `29` hari):** MAE berat **12,29 kg** (RMSE **18,07 kg**, WAPE **16,32%**, MAPE **19,89%**; `CV_MAE` **19,81 kg** / rentang performa realistis **~12–20 kg**), lebih akurat daripada Random Forest (`13,80 kg`) dan Gradient Boosting (`15,00 kg`).
  * **Integrasi Cloud (`CS042-78` & `CS042-89`):** Di-serve pada endpoint `POST https://jb-laundry-ai-service.onrender.com/api/v1/predict-demand` (`demand_loaded: true`, warm latency **~200–273 ms** `< SLA 2.000 ms`), lengkap dengan fallback baseline rata-rata 4 hari yang sama di Express Gateway jika server AI offline.
* **Speaker Notes:**
  > "Untuk membantu pemilik usaha menyiapkan kapasitas mesin dan staf, model Demand Forecasting memprediksi berat cucian, jumlah transaksi, dan omzet hingga 7 hari ke depan lengkap dengan rentang ketidakpastian 80%. Model Ridge H7 ini sudah berjalan live di cloud Render dengan latensi warm di bawah 275 milidetik."

### Slide 6 — Skenario Demo Live Dasbor & Ringkasan Dampak UMKM
* **4 Poin Demo Live:**
  1. Filter rentang tanggal (`Harian` / `Mingguan` / `Bulanan`) & kartu KPI (**Kas Masuk per Metode Bayar** vs **Total Tagihan & Piutang**).
  2. Grafik interaktif **Tren Omzet & Kas Masuk** + **Distribusi Layanan 3-Dimensi**.
  3. Panel **Proyeksi Beban 7 Hari (`forecasts[]`)** & **Indikator Risiko Churn Pelanggan**.
  4. Tombol **Unduh Laporan Kas PDF A4** siap cetak tanpa PII nomor HP.
* **Dampak Solusi:** Menggantikan rekap manual 30–60 menit/hari menjadi otomatis *real-time*, memberi peringatan hari puncak (Jumat–Senin), serta menyediakan daftar prioritas retensi pelanggan.

---

## 2. Runbook Demo Live Dasbor & Endpoint Prediksi (2–3 Menit)

### A. Demo Sisi Aplikasi Web (Halaman `/rekap-kas` — Role `OWNER`)
1. **Login sebagai `OWNER`** di aplikasi web POS, lalu buka menu **Rekap Kas / Dasbor**.
2. **Tunjukkan Kartu KPI Ringkasan Kas:**
   - Sorot pemisahan **Kas Masuk (Cash, QRIS, Transfer BCA)** vs **Total Tagihan** & **Piutang (`outstanding`)**.
   - Jelaskan bahwa transaksi pukul `00:10 WIB` otomatis masuk ke hari kalender WIB outlet tersebut.
3. **Ubah Filter Rentang Tanggal & Granularity:**
   - Ganti rentang (mis. 7 hari / 30 hari terakhir) dan granularity (`day` / `week` / `month`), lalu arahkan kursor (*hover*) pada titik grafik **Tren Omzet & Kas Masuk** serta **Distribusi Layanan 3-Dimensi**.
4. **Tunjukkan Panel Analitik DS:**
   - **Proyeksi Beban Harian (`forecasts[]`):** menampilkan prediksi berat cucian (`kg`) dan jumlah transaksi beserta batas bawah/atas kuantil untuk persiapan operasional minggu depan.
   - **Risiko Churn Pelanggan:** menunjukkan pelanggan prioritas retensi dan rekomendasi tindakan.
5. **Klik Tombol Unduh Laporan Kas PDF:**
   - Tunjukkan pratinjau cetak A4 dengan kop JB Laundry, ringkasan per metode bayar, dan tabel transaksi tanpa nomor HP pelanggan.

### B. Demo Langsung Endpoint Cloud Demand Forecasting (`Render`)
Pre-flight warm-up 1 menit sebelum demo agar Render free-tier tidak *cold start*:
```powershell
Invoke-RestMethod -Uri "https://jb-laundry-ai-service.onrender.com/health"
```
Demo request `POST /api/v1/predict-demand` (via Swagger UI `https://jb-laundry-ai-service.onrender.com/docs` atau PowerShell):
```powershell
$body = @{ n_days = 7 } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri "https://jb-laundry-ai-service.onrender.com/api/v1/predict-demand" -ContentType "application/json" -Body $body
```
* **Poin yang disorot pada respons JSON:** `status: "success"`, `data_source: "default_csv"`, `is_fallback: false`, dan 7 objek harian `forecasts[]` berisi `Total_Berat_kg` (`65.6 kg` pada hari ke-1), `Total_Transaksi` (`13.2`), dan `Total_Omzet_Rp` (`Rp732.145`) beserta rentang kuantil `*_low` dan `*_high`.

---

## 3. Antisipasi Pertanyaan Asesor (Q&A Data Science & Dasbor)

1. **Mengapa `Kas Masuk` dan `Total Tagihan (Omzet Order)` dipisahkan di dasbor?**
   * Di usaha laundry, pelanggan sering menitipkan cucian hari ini (`orders.created_at`) tetapi baru membayar lunas saat pengambilan beberapa hari kemudian (`transactions.paid_at`). Pemisahan ini memastikan uang tunai/QRIS/BCA di laci kasir (*cash basis*) cocok 100% dengan buku kas fisik, sementara piutang (*outstanding*) tetap terpantau.
2. **Bagaimana perlakuan untuk hari tutup operasional dan order Rp0?**
   * Sesuai verifikasi buku kas fisik JB Laundry, terdapat **7 hari tutup** (`27 Mei` & `18–23 Juni`) dan **2 order garansi gratis (`Rp0`)**. Pada model Demand Forecasting, hari tutup (`Total_Transaksi = 0`) diubah menjadi `NaN` agar tidak menarik prediksi hari buka turun. Pada dasbor transaksi, order sah `Rp0` tetap dihitung ke jumlah order dan berat kerja, sedangkan order `CANCELLED` dikecualikan.
3. **Mengapa memilih model linear `Ridge` untuk Demand Forecasting dibanding Random Forest atau Gradient Boosting?**
   * Dengan cakupan data 5 bulan (`152` hari), pola yang paling kuat adalah siklus mingguan (Senin puncak, Rabu terendah). Model berbasis pohon (*Random Forest* / *Gradient Boosting*) cenderung *overfit* pada fluktuasi kecil di data latih (MAE uji `13,80 kg` dan `15,00 kg`), sedangkan `Ridge(alpha=5)` paling stabil di *TimeSeriesSplit CV* (`CV_MAE 19,81 kg`, rentang performa `~12–20 kg`) dan meraih MAE uji terbaik (`12,29 kg`, WAPE `16,32%`, MAPE `19,89%`).
4. **Apa yang terjadi jika layanan Render AI/DS sedang *sleep* atau offline saat kasir membuka dasbor?**
   * Backend Express memanggil FastAPI dengan timeout `2000 ms`. Jika FastAPI tidak merespons atau mengembalikan `HTTP 503`, Express otomatis mengaktifkan **baseline fallback** rata-rata 4 hari yang sama pada minggu-minggu sebelumnya dari database PostgreSQL (`is_fallback: true`, `source: "BASELINE"`), sehingga dasbor tetap tampil tanpa error.
