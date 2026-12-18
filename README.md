# Data Science JB Laundry A26-CS042

Repositori Data Science untuk proyek **JB Laundry - POS & Rekap Kas Otomatis MVP** (Tim A26-CS042).

## Struktur Repositori

- [`DATA_DICTIONARY.md`](./DATA_DICTIONARY.md) — Kamus data transaksi, histori *data wrangling*, aturan anti-*leakage*, dan validasi 7 hari tutup operasional.
- `data/` — Dataset primer transaksi harian dan pelanggan (`raw/`, `processed/`, `churn/`, `forecast/`).
- `docs/` — Dokumentasi metrik bisnis, query SQL agregasi kas (`CS042-46`), materi presentasi DS (`CS042-111`), dan Project Brief (`CS042-51`):
  - [`docs/METRIK_BISNIS_DAN_AGREGASI_KAS.md`](./docs/METRIK_BISNIS_DAN_AGREGASI_KAS.md) — Definisi resmi kas masuk (*cash basis*), omzet tagihan (*order basis*), piutang, AOV, distribusi 3-dimensi, dan hasil review backend Express (`CS042-83` / `CS042-84`).
  - [`docs/query_agregasi_kas_metrik.sql`](./docs/query_agregasi_kas_metrik.sql) — Kumpulan query PostgreSQL (`Asia/Jakarta`) sesuai skema `orders`, `transactions`, dan `services`.
  - [`docs/PRESENTASI_FINAL_DEMO_DS_DASBOR.md`](./docs/PRESENTASI_FINAL_DEMO_DS_DASBOR.md) — Outline 6 slide temuan bisnis EDA, arsitektur metrik dasbor, skenario demo live, dan cheat sheet Q&A asesor (`CS042-111`).
  - [`docs/PROJECT_BRIEF_A26_CS042.md`](./docs/PROJECT_BRIEF_A26_CS042.md) — Dokumen kompilasi **Project Brief Capstone Asah 2026** tim `A26-CS042` (`CS042-51` / `CS042-26`).
- `artifacts/` — Grafik visualisasi PNG dan ringkasan CSV hasil eksekusi reproduksibel [`notebooks/EDA_JBLaundry.ipynb`](./notebooks/EDA_JBLaundry.ipynb).
- `notebooks/` — Notebook eksplorasi dan persiapan data (`Cleaning_jbLaundry.ipynb`, `EDA_JBLaundry.ipynb` — terverifikasi *clean run* sel `1..N`).
- `models/forecasting/` — Pengembangan dan artefak model **Demand Forecasting Harian — JB Laundry (A26-CS042)**:
  - [`models/forecasting/README.md`](./models/forecasting/README.md) — Metodologi, ablasi fitur (`CAL` vs `H7` vs `H1`), sensitivitas `TREAT_ZERO_AS_CLOSED`, seleksi model berbasis CV, hasil evaluasi (`MAE`, `RMSE`, `MAPE_%`, `WAPE_%`, `R²`), dan panduan inferensi.
  - [`models/forecasting/forecasting_umkm.ipynb`](./models/forecasting/forecasting_umkm.ipynb) — Notebook lengkap audit → EDA → pemodelan → ekspor model.
  - [`models/forecasting/predict.py`](./models/forecasting/predict.py) — Skrip inferensi mandiri (`load_bundle`, `prepare_history`, `build_features`, `forecast_next_days`) untuk integrasi `ai-service`.
  - [`models/forecasting/demand_forecast_model.joblib`](./models/forecasting/demand_forecast_model.joblib) — Bundle model Ridge H7 multi-target terlatih (`scikit-learn 1.9.1`).
  - [`models/forecasting/forecast_7_hari.csv`](./models/forecasting/forecast_7_hari.csv) — Contoh output ramalan 7 hari ke depan beserta interval ±80%.
  - [`models/forecasting/requirements.txt`](./models/forecasting/requirements.txt) — Dependensi yang selaras dengan `ai-service` (`scikit-learn==1.9.1`).
