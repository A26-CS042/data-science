# Project Brief Capstone Asah 2026 — Tim A26-CS042 (JB Laundry)

* **Program:** Capstone Project Asah 2026 (*led by Dicoding, supported by GoTo*)
* **ID Tim Capstone:** `A26-CS042`
* **Mitra UMKM:** JB Laundry (*Jasa Penatu Kiloan & Satuan*, Duren Sawit, Jakarta Timur)
* **PIC Mitra UMKM:** Bapak Mujahidin
* **Judul Use Case:** Digitalisasi Pencatatan Transaksi dan Pembukuan Kas untuk Mengurangi Waktu Rekapitulasi Manual pada JB Laundry
* **Tautan Dokumen Use Case:** https://docs.google.com/document/d/1Gb9s2oh9XTNvz_xx5jXS7DOGgBwW-fCTspF0Fmbu4xY/edit?tab=t.zd0fojid3xfk
* **Tiket Referensi:** [CS042-51](https://linear.app/factiven/issue/CS042-51/all-nabil-penyusunan-dokumen-project-brief-capstone-asah-2026) (Parent: [CS042-26](https://linear.app/factiven/issue/CS042-26/all-penyusunan-dokumen-project-brief-and-panduan-pengguna-user-manual))
* **Penyusun & Koordinator Dokumentasi:** Nabil Muhammad Ramadhan (`DS009B6Y1302`) — mengintegrasikan kontribusi tim Full-Stack (`jb-laundry-pos`), Artificial Intelligence ([`CS042-107`](https://github.com/A26-CS042/ai-service/blob/development/docs/PROJECT_BRIEF_EVALUASI_MODEL_AI.md)), dan Data Science (`data-science`).

> **Catatan Kolaborasi Tim:** Dokumen ini disusun mengacu pada rubrik penilaian resmi **Project Brief Asah 2026** dan **Checklist Tech Stack 3 Learning Path**. Bagian Arsitektur AI/API (`CS042-106`, Devano) serta pendalaman narasi Metodologi Forecasting & UAT UMKM (`CS042-108`, Khamim; `CS042-24`) siap ditinjau dan disempurnakan bersama sebelum ekspor PDF final `[Asah 2026] Project Brief - A26-CS042.pdf`.

---

## 1. Profil Tim & Tautan Deliverable Utama

### 1.1 Daftar Anggota Tim (`A26-CS042`)

| ID Peserta | Nama Lengkap | Learning Path | Peran Utama pada Proyek | Status |
|---|---|---|---|---|
| `FS009B6Y0396` | Daffa Ramadhia Nova | Full-Stack Developer | Project Leader, Backend Express.js, Prisma/PostgreSQL, Cloud Deployment, User Manual | Aktif |
| `FS009B6Y1413` | Oldy Hamonangan | Full-Stack Developer | Frontend React + TypeScript + Tailwind CSS, UI/UX Figma, Integrasi API, Ekspor PDF | Aktif |
| `DS009B6Y0942` | M. Khamim Ma'ruf | Data Science | Data Wrangling, Feature Engineering 11 Fitur RFM Churn, Model Demand Forecasting | Aktif |
| `DS009B6Y1302` | Nabil Muhammad Ramadhan | Data Science | EDA Pola Transaksi, Kamus Data 3-Dimensi, Spesifikasi Metrik Dasbor, Validasi & Project Brief | Aktif |
| `AE009B6Y0429` | Devano Abinaya Fathan | Artificial Intelligence | Arsitektur FastAPI Microservice, Hybrid FAISS RAG, LLM Integration, Manajemen Linear | Aktif |
| `AE009B6Y1183` | Muhammad Ilham Fadly | Artificial Intelligence | Korpus Chat WA, Pelatihan Model Intent NLP & Customer Churn, Pengujian Guardrail OOD | Aktif |

### 1.2 Tautan Produksi, Repositori & Artefak Wajib

| Jenis Deliverable | Tautan / Alamat Akses | Keterangan |
|---|---|---|
| **Aplikasi Web Live (Frontend POS)** | https://jblaundry.com | React + Vite + TypeScript di Vercel (responsif Desktop & Mobile) |
| **Backend API Gateway** | https://backend.jblaundry.com | Express.js + Prisma + PostgreSQL Neon di Vercel (`GET /api/v1/health`) |
| **AI & DS Service (FastAPI)** | https://ai-ds.jblaundry.com *(dan https://jb-laundry-ai-service.onrender.com)* | FastAPI microservice di Render (`GET /health`, Swagger UI `/docs`) |
| **Repositori Full-Stack** | https://github.com/A26-CS042/jb-laundry-pos | Frontend, Backend Express Gateway, Prisma migrations, dan kontrak API |
| **Repositori AI Microservice** | https://github.com/A26-CS042/ai-service | Model Intent NLP, Churn, Serving Forecasting, Hybrid RAG, dan Chatbot |
| **Repositori Data Science** | https://github.com/A26-CS042/data-science | Data primer, notebook cleaning & EDA, kamus data, metrik SQL, dan model forecasting |
| **Bobot Model ML (Google Drive)** | https://drive.google.com/drive/folders/1BSNUySDBWcM1BOaeoI5jhpW7mOwHipid | Akses `reader` dibuka untuk `capstone@student.devacademy.id` (4 berkas `.joblib`) |

---

## 2. Ringkasan Eksekutif & Inovasi Solusi

### 2.1 Latar Belakang Masalah UMKM
**JB Laundry** adalah usaha jasa penatu kiloan dan satuan di Duren Sawit, Jakarta Timur, dengan komposisi sekitar **60% pelanggan walk-in** di outlet dan **40% pemesanan antar-jemput melalui WhatsApp**. Sebelum sistem dibangun, seluruh pencatatan transaksi dan pembukuan kas bergantung pada buku nota kertas manual:
1. **Pencatatan lambat & rawan salah hitung:** staf membutuhkan `3–5 menit` per pesanan WhatsApp untuk membaca chat lalu menyalin ke buku nota, berisiko salah tulis tangan maupun salah kalkulasi tarif.
2. **Rekap kas sore menyita waktu:** pemilik harus menjumlahkan nota dan memisahkan pembayaran tunai, QRIS, maupun Transfer BCA secara manual selama `30–60 menit` setiap hari.
3. **Minim visibilitas analitik:** belum ada pemantauan otomatis terhadap hari puncak antrean, performa per kategori layanan, proyeksi beban kerja mingguan, maupun daftar pelanggan lama yang berisiko berhenti berlangganan (*churn*).

### 2.2 Solusi yang Dikembangkan & Nilai Inovasi
Tim `A26-CS042` membangun aplikasi web **JB Laundry - POS & Rekap Kas Otomatis MVP** berbasis **arsitektur terpisah (decoupled)** dengan inovasi lintas tiga disiplin ilmu:
1. **Standarisasi Layanan 3-Dimensi Data Science:** menggantikan enum kode lama yang kaku dengan standar hasil audit data primer (`Jenis_Pakaian` × `Jenis_Laundry` × `Layanan_Tambahan`) beserta aturan pembulatan harga dinamis dan manajemen tarif oleh pemilik.
2. **Otomatisasi Kasir, Nota Publik Bebas PII & Buku Kas Real-Time:** kasir menghitung tagihan otomatis, mencatat pembayaran multi-metode (`Tunai`, `QRIS`, `Transfer BCA` termasuk DP/cicilan idempoten), menerbitkan nota digital publik dengan **kode lacak 8 karakter (`JBLXXXXX`)** dan tautan kirim `wa.me`, serta mengekspor **Laporan Kas PDF A4** siap cetak via `jsPDF`.
3. **Pemisahan Tegas *Cash Basis* vs *Order Basis* pada Dasbor Pemilik:** memisahkan kas masuk aktual berdasarkan tanggal bayar (`transactions.paid_at`) dari omzet tagihan order (`orders.created_at`) serta sisa piutang sehingga cocok 100% dengan laci kas dan buku fisik UMKM.
4. **Kecerdasan Buatan & Analitik Prediktif Terintegrasi:**
   - **Asisten Chatbot Pelanggan & Parser WA:** mengklasifikasikan intensi (`PEMESANAN`, `TANYA_STATUS`, `TANYA_TARIF`, `KELUHAN`, `OUT_OF_DOMAIN`), menjawab katalog tarif melalui **Hybrid FAISS RAG**, mengekstrak entitas pesanan dengan LLM berstruktur + *fallback* regex, membuat draf pesan WA kontekstual, dan melindungi percakapan dengan *guardrail* OOD berlapis.
   - **Prediksi Beban Kerja 7 Hari (*Demand Forecasting*):** memproyeksikan berat cucian harian (`kg`), jumlah order, dan estimasi omzet untuk 1–7 hari ke depan dari histori PostgreSQL 21 hari terakhir.
   - **Deteksi Risiko *Customer Churn*:** menghitung 11 fitur perilaku pelanggan RFM secara otomatis dari transaksi di PostgreSQL untuk memprioritaskan pelanggan yang perlu disapa ulang via WhatsApp.

---

## 3. Arsitektur Sistem, Keamanan & Kontrak Integrasi

### 3.1 Arsitektur Terintegrasi (Backend Gateway Pattern)

```mermaid
flowchart LR
    FE["Frontend Web POS\nReact + Vite + TS (Vercel)"] -->|"HTTPS REST JSON (/api/v1)\nHttpOnly Cookie JWT"| BE["Backend API Gateway\nExpress.js + TS + Prisma (Vercel)"]
    BE -->|"PostgreSQL Queries\nZona Waktu Asia/Jakarta"| DB[("PostgreSQL Cloud\n(Neon)")]
    BE -->|"Server-to-Server (Axios)\nTimeout & Graceful Fallback"| AI["AI & DS Microservice\nFastAPI + Scikit-Learn + FAISS + LLM (Render)"]
```

Seluruh komunikasi antara peramban pengguna dan layanan AI/DS **wajib melalui Backend Express (`https://backend.jblaundry.com/api/v1`)** — antarmuka frontend tidak pernah memanggil FastAPI secara langsung:
- **Autentikasi & Otorisasi:** JWT disimpan pada cookie `HttpOnly` (dengan fallback `Authorization: Bearer`) dan dibatasi per peran: `STAFF` (Kasir, Antrean Pick-Up, Chat Pelanggan, Pesanan, Riwayat Pembayaran) dan `OWNER` (seluruh fitur staf + Rekap Kas & Tarif/Pengaturan), sementara pelanggan mengakses beranda `/`, pelacakan `/pickup`, nota publik `/nota/:orderId`, dan widget asisten tanpa login.
- **Keamanan & Privasi Data:** validasi input ketat menggunakan skema **Joi**, *rate limiting* khusus endpoint login/chat/API, penghapusan PII (nomor HP dan alamat pelanggan) pada nota publik, pelacakan kode `JBLXXXXX`, serta laporan kas PDF.
- **Persistensi & Keandalan Layanan AI:** seluruh hasil ekstraksi chat WhatsApp dicatat pada tabel `ai_parsing_logs`; pemanggilan ke FastAPI dilengkapi batas waktu (`FASTAPI_TIMEOUT_MS` default `2000 ms` untuk `parse-chat`/`predict-demand`, `FASTAPI_LLM_TIMEOUT_MS` default `6000 ms` / maks `7000 ms` untuk pemanggilan LLM, dan `FASTAPI_CHAT_TIMEOUT_MS` default `9000 ms` untuk `chat`) serta **fallback otomatis** di Express (parser regex lokal, *baseline* rata-rata 4 hari yang sama pada minggu sebelumnya, serta jawaban katalog dinamis).

### 3.2 Standar Model Layanan 3-Dimensi & Rumus Bisnis

| Dimensi | Nilai Enum API / DB | Aturan Tarif & Operasional Resmi |
|---|---|---|
| **`clothing_type`** (`Jenis_Pakaian`) | `BIASA`, `SATUAN`, `BIASA_SATUAN` | `BIASA`: wajib berat > 0 kg (maks. `50 kg`), pembulatan ke aturan `/settings` (`Rp500` terdekat). `SATUAN`: `weight_kg = 0`, nominal sesuai item katalog / input manual kasir. `BIASA_SATUAN`: gabungan biaya kiloan + satuan. |
| **`laundry_type`** (`Jenis_Laundry`) | `REGULER`, `EXPRESS`, `KILAT`, `KHUSUS` | `REGULER`: `Rp7.000/kg` (SLA 72 jam / 3 hari) · `EXPRESS`: `Rp10.000/kg` (SLA 24 jam) · `KILAT`: `Rp12.000/kg` (SLA 12 jam) · `KHUSUS`: `Rp0` dasar cuci, khusus jasa setrika saja. |
| **`additional_service`** (`Layanan_Tambahan`) | `TIDAK_ADA`, `SETRIKA`, `SETRIKA_EXPRESS`, `SETRIKA_KILAT`, `TREATMENT`, `LAINNYA` | `SETRIKA`: `Rp6.000/kg` · `SETRIKA_EXPRESS`: `Rp8.000/kg` · `SETRIKA_KILAT`: `Rp10.000/kg` · `TREATMENT`: `+Rp10.000/nota` · `LAINNYA`: mis. *Cuci Kering / Cuci Saja* (`Rp5.000/kg`, SLA 48 jam). |

---

## 4. Pemenuhan Indikator Teknis (`Checklist Tech Stack` Asah 2026)

Tabel berikut memetakan pemenuhan **seluruh item wajib (Main Quest)** dan **item nilai tambah (Side Quest)** pada dokumen resmi `[Asah 2026] Checklist Tech Stack.xlsx` oleh tim `A26-CS042`:

### 4.1 Learning Path Full-Stack (Front End & Back End)

| Kategori | Checklist Teknis Asah 2026 | Status | Bukti Implementasi & Repositori (`jb-laundry-pos`) |
|---|---|---|---|
| **Main Quest** | Menyelesaikan masalah UMKM yang jelas untuk pengguna spesifik | Terpenuhi | Digitalisasi kasir & rekap kas otomatis untuk staf kasir dan pemilik JB Laundry (Duren Sawit). |
| **Main Quest** | Memiliki minimal 2 fitur utama | Terpenuhi | Memiliki >5 modul utama: Kasir POS 3D, Antrean Pick-Up & Kode Lacak `JBLXXXXX`, Nota Digital + `wa.me`, Dasbor Rekap Kas + PDF A4, Manajemen Tarif, Buku Kas Ledger, dan Asisten Chat. |
| **Main Quest** | Hasil sesuai aksi/input pengguna & feedback jelas (sukses/gagal/loading) | Terpenuhi | Validasi Joi di backend + validasi inline di UI + `FeedbackToast` + skeleton/empty state (`CS042-48`, `CS042-131`). |
| **Main Quest** | Mudah digunakan UMKM dengan panduan jelas | Terpenuhi | Alur kasir terstruktur dengan chip catatan cepat, preset pembayaran, dan User Manual PDF (`CS042-52`/`109`). |
| **Main Quest** | Dapat diakses publik secara online termasuk di ponsel | Terpenuhi | Live di https://jblaundry.com (Vercel), responsif Desktop `1440×900` dan Mobile `390×844` (`CS042-50`). |
| **Main Quest** | REST API serving model AI bersama tim AE/DS via FastAPI | Terpenuhi | Gateway `/api/v1/ai/*`, `/api/v1/chat`, `/api/v1/customers/churn-risk`, `/api/v1/dashboard/load-projection` terhubung ke `ai-service`. |
| **Side Quest** | Arsitektur decoupled (Vite React + Express + Axios + Tailwind) | Terpenuhi | Frontend (`frontend/`) dan Backend (`backend/`) terpisah penuh dengan TypeScript, Axios, Tailwind CSS, Recharts, dan `jsPDF`. |
| **Side Quest** | Persistensi DB, Gateway AI, log AI tersimpan, hasil DS tampil, validasi Joi | Terpenuhi | PostgreSQL (Neon) + Prisma ORM (`9` tabel: `users`, `services`, `settings`, `orders`, `transactions`, `ai_parsing_logs`, `pickup_requests`, `chat_threads`, `chat_messages`); riwayat AI tersimpan; hasil DS forecast & churn tampil di `/rekap-kas` & `/kasir`. |
| **Side Quest** | Mockup Figma, Git/GitHub, Kontrak API disepakati, Cloud Free-Tier | Terpenuhi | `docs/api-contract.md`, 3 repo GitHub terorganisir dengan CI (`ci-fullstack.yml`) & auto-deploy (`Vercel`, `Render`, `Neon`). |

### 4.2 Learning Path Artificial Intelligence (Gen AI)

| Kategori | Checklist Teknis Asah 2026 | Status | Bukti Implementasi & Repositori (`ai-service`) |
|---|---|---|---|
| **Main Quest** | Penjelasan masalah, sumber data/library, preprocessing, perbandingan >= 2 model & model terbaik di README | Terpenuhi | `README.md` (`CS042-115`), `app/services/preprocessor.py`, komparasi 5 konfigurasi Intent (`TF-IDF + LogReg`, `LinearSVC`, `IndoBERT`) & 3 model Churn (`CS042-15`, `CS042-42`). |
| **Main Quest** | Model AI disesuaikan data tim DS & fitur generatif LLM | Terpenuhi | Model Churn dilatih pada 226 profil pelanggan 11 fitur RFM dari DS (`CS042-41`); fitur generatif LLM menggunakan **Instructor + DeepSeek** (`parse-chat`, `chat`, `draft-message`). |
| **Main Quest** | Cek & penanganan ketepatan data sebelum solusi akhir | Terpenuhi | Audit kebocoran data (`template-group disjoint split` & `0 overlap` pelanggan), penanganan sentinel `-1.0`, dan re-export bobot `scikit-learn 1.9.1` (`CS042-88`). |
| **Side Quest** | Penanganan class imbalance, tuning hyperparameter, held-out test set | Terpenuhi | Penanganan *mild imbalance* 58:42 dengan `class_weight='balanced'`, 5-fold `GridSearchCV`, dan evaluasi pada *held-out test set* (`250` chat & `46` pelanggan). |
| **Side Quest** | Hybrid RAG (Embedding + FAISS), >= 4 Intent, few-shot prompt, >= 10 OOD diuji | Terpenuhi | Hybrid Voyage AI + FAISS RAG (`POST /api/v1/chat`, `/rag/sync`), 5 kelas intensi + 3-zone UDRIL, **10/10 OOD resmi lulus**, dan **20/20** guardrail adversarial (`CS042-55`, `CS042-94`). |
| **Side Quest** | Kontrak API disepakati, error/kuota handling, integrasi WhatsApp, Swagger/OpenAPI | Terpenuhi | Swagger aktif di `/docs`, fallback regex & static template saat kuota/API gagal (`CS042-18`), normalisasi tautan `wa.me`, serta bobot model di Google Drive (`CS042-116`). |

### 4.3 Learning Path Data Science

| Kategori | Checklist Teknis Asah 2026 | Status | Bukti Implementasi & Repositori (`data-science`) |
|---|---|---|---|
| **Main Quest** | Identifikasi masalah bersama tim, rumusan pertanyaan bisnis, wrangling lengkap | Terpenuhi | `notebooks/Cleaning_jbLaundry.ipynb` (`2.072` → `2.068` transaksi bersih), audit ke buku fisik (`No. 1106`, `No. 1764`, `No. 2049`, `7` hari tutup), & `CS042-8` / `CS042-69`. |
| **Main Quest** | Analisis menjawab pertanyaan bisnis, temuan & rekomendasi relevan, artefak untuk tim lain, cek ketepatan data | Terpenuhi | `notebooks/EDA_JBLaundry.ipynb`, `artifacts/*.png` & `*.csv`, `DATA_DICTIONARY.md`, `METRIK_BISNIS_DAN_AGREGASI_KAS.md`, dan `dataset_churn_customer/` untuk AI & FS. |
| **Side Quest** | Kamus data, anti-leakage split, feature engineering & evaluasi dampak ablasi | Terpenuhi | `DATA_DICTIONARY.md`, pemisahan temporal Mei–Ags vs Sep (Churn) dan `TimeSeriesSplit` (Forecast), ablasi fitur `CAL` vs `H7` vs `H1` serta sensitivitas hari tutup. |
| **Side Quest** | Model prediksi/forecasting dibandingkan, keterbatasan dijelaskan, integrasi ke web & dasbor interaktif | Terpenuhi | Komparasi 5 model ML + baseline + Holt-Winters (`models/forecasting/README.md`), endpoint `/predict-demand`, dan integrasi dasbor interaktif Rekap Kas di Web POS (`CS042-20`, `CS042-82`, `CS042-90`). |

---

## 5. Metodologi Data Science, Temuan EDA & Evaluasi Demand Forecasting (`CS042-108` / `CS042-111`)

### 5.1 Pengolahan Data Primer & Audit Kualitas Data
Seluruh analitik DS bersumber dari **100% data primer buku kas fisik JB Laundry** periode **`2026-05-01` s.d. `2026-09-29`** (`152` hari kalender, `145` hari operasional aktif, `7` hari tutup resmi):
* **Pembersihan (`notebooks/Cleaning_jbLaundry.ipynb`):** `2.072` baris mentah → menghapus `4` baris rusak tanpa informasi transaksi inti → **`2.068` transaksi bersih** (`0` duplikat, `0` missing values, `253` pelanggan unik, total omzet **`Rp112.929.100`**, total berat **`11.120,4 kg`**).
* **Audit ke Buku Fisik:** mengoreksi `No. 1106` (`Tri`, `Rp95.000`, `0 kg`) menjadi kategori `Satuan`, memvalidasi `2` transaksi gratis/garansi sah (`No. 1764` & `No. 2049`, `Rp0`), serta mengonfirmasi `7` hari bernilai `0` (`27 Mei` & `18–23 Juni`) sebagai hari tutup operasional.
* **Uji Rekonsiliasi Dataset (`0` Selisih):** penjumlahan `dataset_transaksi_clean.csv` (`2.068` baris) identik 100% dengan agregasi harian `dataset_forecasting_daily.csv` (`152` hari): `2.068` transaksi, `11.120,4 kg`, dan `Rp112.929.100`.

### 5.2 Temuan EDA Pola Bisnis & Metrik Dasbor
1. **Pola Mingguan Berbentuk Huruf U (`n = 145` hari aktif):**
   - **Puncak Beban Kerja — Hari Senin:** rata-rata **`17,00` transaksi/hari**, berat **`94,71 kg/hari`**, omzet **`Rp920.357/hari`** (`total Rp19.327.500` dari `21` hari Senin).
   - **Lonjakan Akhir Pekan:** **Jumat** (`14,43` trx; `82,03 kg`), **Sabtu** (`15,52` trx; `82,99 kg`), **Minggu** (`16,10` trx; `85,42 kg`).
   - **Hari Terlengang — Rabu & Kamis:** **Rabu** (`10,60` trx; `56,23 kg`; `Rp647.080/hari`) dan **Kamis** (`11,95` trx; `61,05 kg`; `Rp647.025/hari`). Beban cucian hari Senin tercatat **68,44% lebih berat** daripada hari Rabu.
2. **Adopsi Layanan Tambahan & Segmentasi Layanan 3-Dimensi (`n = 2.068`):**
   - **221 transaksi (`10,69%`)** menggunakan layanan tambahan (menyumbang **`9,16%`** omzet / **`Rp10.342.000`**), didominasi **Setrika** (`169` trx / `8,17%`), **Treatment** (`32` trx / `1,55%`, rata-rata nota **`Rp55.250`**), dan **Setrika Express** (`11` trx / `0,53%`).
   - **Rekomendasi Bisnis:** memprioritaskan penjadwalan staf kasir/operasional di hari **Jumat–Senin**, mendorong *upselling* **Treatment** pada item satuan bernilai tinggi, dan menawarkan bundling **Setrika** pada hari sepi **Rabu–Kamis**.
3. **Spesifikasi Metrik Dasbor (`docs/METRIK_BISNIS_DAN_AGREGASI_KAS.md`):** memisahkan **Kas Masuk (`transactions.paid_at`, WIB)** per metode (`CASH`, `QRIS`, `BCA_TRANSFER`), **Total Tagihan (`orders.created_at`, WIB)** non-`CANCELLED`, **Piutang (`outstanding`)**, dan **AOV**.

### 5.3 Pengembangan & Evaluasi Model Demand Forecasting (`models/forecasting/`)
* **Skema Data & Pencegahan Kebocoran:** `forecast_train.csv` (`8 Mei–31 Agu`, `116` hari → `109` hari aktif efektif setelah 7 hari tutup) dan `forecast_test.csv` (`1–29 Sep`, `29` hari). Kolom hari-yang-sama dilarang masuk fitur; hari tutup (`Total_Transaksi = 0`) diubah menjadi `NaN` (`TREAT_ZERO_AS_CLOSED=True`), dan validasi memakai `TimeSeriesSplit(n_splits=4, test_size=14)` + aturan *one-standard-error*.
* **Evaluasi Ablasi Fitur & Seleksi Model (Target Utama: Berat Cucian, kg):**

| Kandidat Model (Paket `H7`) | CV MAE (4-Fold ± SE) | Test MAE Sep (kg) | Test RMSE (kg) | MAPE (%) | WAPE (%) | R² | Keputusan |
|---|---:|---:|---:|---:|---:|---:|---|
| **Ridge (`alpha = 5`)** | `19,81 ± 1,26` | **12,29** | 18,07 | 19,89% | **16,32%** | 0,32 | **Dipilih (Produksi)** |
| Extra Trees (Tuned) | **19,64** ± 1,19 | 14,46 | — | — | — | — | Setara di CV, lebih kompleks |
| Random Forest (Tuned) | `20,29 ± 1,01` | 13,80 | — | — | — | — | Setara di CV, lebih kompleks |
| Gradient Boosting (Tuned) | `22,23 ± 0,55` | 15,00 | — | — | — | — | Kalah di CV & Test |
| LightGBM | `23,49 ± 2,88` | 15,49 | — | — | — | — | Kalah di CV & Test |
| Baseline Rata-Rata per Hari | — | 12,34 | **16,49** | **19,49%** | 16,39% | **0,44** | Pembanding baseline |
| Holt-Winters | — | 12,39 | 16,48 | 19,80% | 16,46% | 0,44 | Pembanding statistik |

* **Dampak Ablasi & Hari Tutup:** pada Ridge, paket `H7` (`CAL` + `lag_7`, `lag_14`, `lag_21`, `same_dow_mean`, `roll7_mean_s7`, `roll7_std_s7`) memperoleh Test MAE terbaik **`12,29 kg`** (dibanding `CAL` `13,20 kg` dan `H1` `12,84 kg`), sementara `TREAT_ZERO_AS_CLOSED=True` menurunkan error Ridge dari `14,29 kg` menjadi **`12,29 kg`**.
* **Performa Multi-Target Uji September (`Ridge alpha=5`, `H7`):**
  * **Berat (`Total_Berat_kg`):** MAE `12,29 kg` (WAPE `16,32%`) · interval ±80% `-20,7 s/d +12,1 kg`
  * **Jumlah Transaksi (`Total_Transaksi`):** MAE `2,88` order (WAPE `20,72%`) · interval ±80% `-4,3 s/d +4,1`
  * **Omzet (`Total_Omzet_Rp`):** MAE `Rp151.582` (WAPE `20,11%`) · interval ±80% `-Rp229.355 s/d +Rp292.151`
* **Interpretasi Jujur:** Model menangkap pola mingguan dengan baik pada rentang `12–20 kg` (`±16–25%`), namun karena data baru mencakup 5 bulan tanpa faktor eksternal (promo, libur, cuaca), fluktuasi harian mendadak (mis. `12 Sep` aktual `121 kg` vs perkiraan `±81 kg`) belum dapat diprediksi secara presisi dan kinerja nyata di luar September lebih dekat ke `CV_MAE` (`18–20 kg`).

---

## 6. Evaluasi Model AI, Customer Churn & Guardrail (`CS042-107`, Terverifikasi)

Ringkasan lengkap tersedia pada [`ai-service/docs/PROJECT_BRIEF_EVALUASI_MODEL_AI.md`](https://github.com/A26-CS042/ai-service/blob/development/docs/PROJECT_BRIEF_EVALUASI_MODEL_AI.md):

1. **Model 1 — Klasifikasi Intensi Chat WhatsApp (5 Kelas, `CS042-15`):**
   - **Dataset:** **2.500 sampel** korpus sintetis seimbang (500/kelas: `PEMESANAN`, `TANYA_STATUS`, `TANYA_TARIF`, `KELUHAN`, `OUT_OF_DOMAIN`) dari `230` grup template dengan *strict template-group disjoint split* `80:10:10` (`2.000` latih, `250` val, `250` uji; **0 PII** dan **0 overlap**).
   - **Hasil Uji (`250` sampel `test.csv`):** **`TF-IDF + Logistic Regression (Tuned)`** dipilih untuk produksi karena mencapai **Macro F1 = `94,05%`** (melampaui target `>= 85%`), Akurasi **`94,00%`**, latensi **`0,81 ms/sample`**, dan bobot **`88,4 KB`** (`Calibrated LinearSVC Tuned` mencapai `94,44%` / `5,83 ms`; eksperimen *Deep Learning* **Fine-Tuned IndoBERT `indobert-base-p1`** mencapai **`95,99%`** dengan latensi `13,99 ms` di GPU T4).

2. **Model 2 — Prediksi *Customer Churn* (Kolaborasi DS & AI, `CS042-41`, `CS042-59`, `CS042-42`):**
   - **Dataset Anti-Leakage:** **226 profil pelanggan** (11 fitur numerik perilaku RFM dari jendela observasi Mei–Agustus 2026 terhadap label target September 2026), dibagi *stratified split* `80:20` (`churn_train.csv` `180` baris, `churn_test.csv` `46` baris, `0 NaN`, `0 overlap`).
   - **Penanganan Mild Imbalance (`58% Churn` vs `42% Aktif`) & Sentinel:** memilih **`class_weight='balanced'`** (meningkatkan recall `Aktif=0` tanpa sampel sintetis) serta pipeline **`indicator_median` + `StandardScaler`** (`is_single_visit` untuk sentinel `Rata_Jeda_Hari = -1.0` + imputasi median `9,80 hari`).
   - **Hasil Uji (`46` sampel `churn_test.csv`):** **`Logistic Regression (C=0.01, class_weight='balanced')`** terpilih dengan **F1 (`Churn=1`) = `0,8235`** (target `>= 0,75`), **Recall (`Churn=1`) = `0,7778`**, Recall (`Aktif=0`) = **`0,8421`**, ROC-AUC = **`0,8343`**, stabilitas CV `0,8503 ± 0,0186`, latensi **`0,25 ms/sample`**, bobot `2,3 KB` — mengungguli `Random Forest` (`F1 = 0,7917`) dan `Gradient Boosting` (`F1 = 0,8000`).

3. **Fitur Generatif LLM, Hybrid RAG & Guardrail 10 OOD (`CS042-16`, `CS042-55`, `CS042-94`, `CS042-126`):**
   - **Chatbot Multi-Turn & RAG (`POST /api/v1/chat`, `/rag/sync`):** mengombinasikan 3-Zone UDRIL Cascade + Hybrid FAISS (`voyage-4-lite` / TF-IDF) + `Instructor` (DeepSeek) + server actions (`OPEN_PICKUP_FORM`, `LOOKUP_ORDER` kode lacak `JBLXXXXX`, `CREATE_COMPLAINT`).
   - **Generator Draf Balasan WA (`POST /api/v1/draft-message`):** menghasilkan draf pesan konfirmasi pesanan bebas emoji & tautan `wa.me`.
   - **Pengujian Guardrail:** **`10/10` (`100%`)** pertanyaan OOD resmi lulus pada `/parse-chat` (`0,93–2,27 ms`) dan `/chat`; audit deterministik **`52/53` (`98,1%`)** (`1` temuan `OOD-EXT-01` dicatat pada `CS042-105`); serta **`20/20` (`100%`)** skenario *adversarial* multi-turn chatbot (termasuk *prompt injection* dan *persona hijack*) lulus.

---

## 7. Panduan Singkat Penggunaan & Hasil Pengujian Sistem

### 7.1 Alur Penggunaan Solusi oleh Pengguna Sasaran
1. **Staf Kasir (`STAFF`):** login pada `https://jblaundry.com/login` → catat transaksi kiloan/satuan atau proses permintaan dari tab `Antrean Pick-Up` & `Chat Pelanggan` (`/ai-intent`) → sistem menghitung tagihan otomatis, mencatat pembayaran (`Tunai`, `QRIS`, `Transfer BCA`), mencetak/membagikan nota digital publik (`/nota/:orderId`) ber-kode lacak `JBLXXXXX` melalui tombol `wa.me`, dan memperbarui status progres order hingga selesai.
2. **Pemilik UMKM (`OWNER`):** membuka **`Rekap Kas`** (`https://jblaundry.com/rekap-kas`) dengan filter `Hari Ini`, `7 Hari`, `30 Hari`, atau `Kustom` untuk memantau KPI *Cash In*, *Total Tagihan Order*, *Piutang*, grafik tren interaktif, distribusi layanan terlaris, **Perkiraan Beban Cucian 7 Hari**, daftar **Pelanggan Berisiko Berhenti Langganan** (lengkap tombol *Sapa via WA*), mengunduh **Laporan PDF A4**, memantau `Riwayat Pembayaran`, serta mengatur tarif/pembulatan di `Tarif & Pengaturan`.
3. **Pelanggan Publik (Tanpa Login):** membuka `https://jblaundry.com` untuk melacak status cucian memakai kode 8 digit `JBLXXXXX`, mengajukan permintaan penjemputan (`/pickup`), melihat nota digital tanpa PII, atau bertanya lewat widget asisten chatbot.

### 7.2 Hasil Pengujian Sistem Terverifikasi (per 17 Desember 2026)

| Jenis Pengujian | Cakupan & Lingkungan Uji | Hasil Aktual | Status | Tiket / Bukti |
|---|---|---|---|---|
| **Validasi Data Live Dasbor Cloud** | `https://jblaundry.com/rekap-kas` vs `/pesanan` (`20` order aktif, `25` pembayaran) pada akun `Pemilik Demo` | **Cocok 100% (0 selisih):** Filter `Hari Ini` (`Rp220.000` kas masuk / `Rp4.610.000` tagihan / `Rp4.390.000` piutang) & `30 Hari` (`Rp5.361.500` kas masuk / `Rp10.281.500` tagihan / `Rp4.920.000` piutang / `793 kg`); Perkiraan `7` hari tampil penuh (`Fri 18 Des–Thu 24 Des`, `56–97,4 kg`); Churn `Terhubung`; Unduh PDF A4 berhasil (`122.857 bytes`). | **Lulus** | `CS042-90` (`Done`) |
| **Blackbox Form Kasir & Kalkulasi Tagihan** | Input valid kiloan (`5 kg`, `4,3 kg`, batas `3,25`/`3,26 kg`), `Express + Treatment`, `Setrika Saja`, `Satuan`, dan input invalid di `/kasir` | Seluruh kalkulasi & pembulatan Rp500 akurat; No. WA bukan `08...`, berat kosong/`0`/`> 50 kg`, dan `Satuan` nominal `0`/kosong ditolak jelas (`0` POST order invalid ke API); tanda `-` otomatis disanitasi. | **Lulus** | `CS042-48` (`Done`) |
| **Blackbox Inferensi Chat WA & OOD** | `POST /api/v1/chat` & `/ai-intent` (order lengkap, ambigu, keluhan, tanya tarif, dan `3` variasi OOD termasuk *keyword-overlap* `"cuci mobil"`) | Order lengkap mengekstrak `ui_block.prefill` lengkap; chat ambigu mengembalikan `prefill: null` tanpa halusinasi; keluhan memicu `CREATE_COMPLAINT`; seluruh `3/3` OOD ditolak sopan oleh Guardrail. | **Lulus** | `CS042-49` (`Done`) |
| **Blackbox Responsivitas Desktop & Mobile** | Viewport Desktop (`1440×900`) & Mobile (`390×844`) pada `/kasir`, `/rekap-kas`, `/nota/cd05ac7e-0442-4f7d-a9dc-11acebe53b7f`, dan `/` | `0` horizontal overflow di seluruh halaman; bottom navigation & sticky checkout kasir tidak tumpang tindih; tabel harian punya container scroll terpisah; nomor HP pelanggan tidak tampil di nota publik. | **Lulus** | `CS042-50` (`Done`) |
| **Automated Unit & Integration Tests** | Suite uji otomatis Backend Express (`38` berkas uji di `main` per PR #46: `25` berkas unit test `*.test.ts` + `13` berkas integration test `*.integration.test.ts`) dan FastAPI (`pytest` + audit 53 skenario) | CI `Full-Stack CI Pipeline` hijau pada `main` (PR #46, `run 50101999591`); `202/202` kasus unit test backend lulus pada PR #43; audit deterministik AI `52/53` (`98,1%`) & live guardrail `20/20` (`100%`). | **Lulus** | `jb-laundry-pos` & `ai-service` |
| **UAT Bersama Mitra UMKM** | Demonstrasi & lembar feedback bersama Bapak Mujahidin | Sedang berjalan (`In Progress`); hasil pencocokan buku kas fisik dan umpan balik mitra akan dicatat pada `CS042-98` dan perbaikan pasca-UAT pada `CS042-25` / `CS042-103`. | **Berjalan** | `CS042-24` |

---

## 8. Penyelesaian Proyek, Perubahan dari Project Plan & Keterbatasan

### 8.1 Perubahan dari Dokumen Project Plan Awal
Ruang lingkup inti use case (**digitalisasi kasir, nota digital, dan rekap kas otomatis**) tetap berjalan utuh tanpa perubahan tujuan. Penyesuaian teknis yang dilakukan untuk meningkatkan kegunaan nyata bagi mitra UMKM adalah:
1. **Evolusi Model Prediksi DS:** *Turnaround Time Prediction* pada rencana awal disesuaikan menjadi dua model bernilai operasional lebih tinggi bagi pemilik usaha, yakni **Demand Forecasting Harian 1–7 Hari (`Ridge H7`)** untuk perencanaan kapasitas kerja dan **Prediksi Risiko *Customer Churn* (`Logistic Regression`)** bersama tim AI; sementara estimasi tanggal/jam selesai pada nota POS dihitung secara deterministik sesuai SLA resmi paket (`Reguler 72 jam`, `Express 24 jam`, `Kilat 12 jam`, `Cuci Saja 48 jam`) agar tidak meleset dari janji ke pelanggan.
2. **Perluasan Fitur Layanan Pelanggan & Keuangan:** penambahan **Chatbot Multi-Turn berbasis Hybrid FAISS RAG**, **Generator Draf Balasan WA**, **Kode Lacak Publik 8 Karakter (`JBLXXXXX`)**, **Manajemen Tarif & Pembulatan Dinamis**, serta **Buku Kas / Ledger Pembayaran**.
3. **Agregasi *Real-Time* Menggantikan Tabel Recap Batch:** tabel `daily_cash_recap` dihapus pada migrasi akhir (`PR #33` / `#37`) dan digantikan query PostgreSQL *real-time* (`Asia/Jakarta`) agar angka dasbor dan PDF selalu sinkron 100% saat kasir menginput atau membatalkan transaksi.
4. **Dasbor Utama Terpadu di Web POS:** rencana opsional dasbor terpisah Streamlit di-waive (`CS042-90`) karena seluruh visualisasi kas, distribusi layanan, prediksi 7 hari, dan daftar churn sudah terintegrasi penuh pada satu dasbor `OWNER` di `https://jblaundry.com/rekap-kas`.

### 8.2 Keterbatasan Saat Ini & Rencana Tindak Lanjut
1. **Keterbatasan Cakupan Data Historis Model Forecasting:** dataset primer mencakup 5 bulan (`Mei–September 2026`) tanpa variabel eksternal (cuaca, hari libur nasional, promo), sehingga lonjakan permintaan mendadak di luar pola mingguan belum dapat diprediksi secara presisi. *Rencana lanjutan:* pelatihan ulang berkala tiap 2–4 minggu setelah transaksi produksi terkumpul >= 12 bulan.
2. **Celah Klasifikasi Edge-Case Topik Non-Layanan (`OOD-EXT-01`):** kalimat bertema rekrutmen (*"lowongan kerja admin"*) terdeteksi tipis di atas ambang (`0,3555`), serta penyempurnaan pasca-UAT yang akan dirapikan pada `CS042-105` dan `CS042-25`.
3. **Cold-Start Server Free-Tier & Catatan Minor UI:** layanan Render AI *free-tier* membutuhkan `~30–60 detik` saat bangun dari kondisi *sleep* (termitigasi oleh *fallback* otomatis Express), serta dua catatan teks minor UI dasbor pada `CS042-90` (jumlah nota piutang global pada filter `Hari Ini` dan penyebut total pelanggan pada tab filter churn `Sedang`).
4. **Batasan Operasional Non-Scope:** verifikasi pembayaran QRIS/Transfer BCA dan pengiriman pesan WhatsApp tetap membutuhkan konfirmasi manual kasir melalui tautan `wa.me` tanpa integrasi *payment gateway* berbayar atau WhatsApp Business API resmi agar tidak membebani biaya langganan bulanan bagi mitra UMKM.
