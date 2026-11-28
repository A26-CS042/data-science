"""
Inferensi model forecasting permintaan harian JB Laundry (A26-CS042).

Dipakai oleh ai-service:

    from models.forecasting.predict import load_bundle, forecast_next_days
    bundle = load_bundle()                       # demand_forecast_model.joblib
    hasil  = forecast_next_days(riwayat_df, bundle, n_days=7)

CLI (uji cepat):
    python predict.py --history riwayat.csv --days 7

KODE DI BAWAH `# ==== KODE BERSAMA` IDENTIK dengan sel Feature Engineering di
forecasting_umkm.ipynb. Jika salah satu diubah, ubah keduanya.
"""
import argparse
import warnings
from pathlib import Path

import joblib
import sklearn

DEFAULT_MODEL_PATH = Path(__file__).resolve().parent / "demand_forecast_model.joblib"

# ==== KODE BERSAMA (jangan diubah sepihak) ==================================

import numpy as np
import pandas as pd

TARGETS = ["Total_Berat_kg", "Total_Transaksi", "Total_Omzet_Rp"]

# --- paket fitur ---------------------------------------------------------
CAL = ["dow", "is_weekend", "day_of_month", "is_gajian", "dow_sin", "dow_cos"]
H7  = CAL + ["lag_7", "lag_14", "lag_21", "same_dow_mean", "roll7_mean_s7", "roll7_std_s7"]
H1  = H7 + ["lag_1", "lag_2", "roll7_mean_s1"]
MAX_HORIZON = 7   # paket H7 hanya valid sampai 7 hari ke depan


def build_features(frame, target):
    """Bikin fitur dari kolom Tanggal + target (NaN = hari tutup atau hari mendatang).

    Deret harus harian tanpa tanggal bolong karena shift() jalan per baris.
    Kalau datanya dari API, lewatkan dulu ke prepare_history().
    """
    f = frame[["Tanggal"]].copy()
    gaps = f["Tanggal"].diff().dropna().dt.days
    if not (gaps == 1).all():
        raise ValueError("Tanggal harus harian kontinu (selisih 1 hari). Gunakan prepare_history() dulu.")
    y = frame[target]
    d = f.Tanggal.dt

    # kalender (selalu diketahui sebelumnya)
    f["dow"]          = d.weekday
    f["is_weekend"]   = (d.weekday >= 5).astype(int)
    f["day_of_month"] = d.day
    f["is_gajian"]    = ((d.day >= 25) | (d.day <= 3)).astype(int)
    f["dow_sin"]      = np.sin(2 * np.pi * d.weekday / 7)
    f["dow_cos"]      = np.cos(2 * np.pi * d.weekday / 7)

    # paket H7: aman untuk horizon sampai 7 hari
    f["lag_7"]  = y.shift(7)
    f["lag_14"] = y.shift(14)
    f["lag_21"] = y.shift(21)
    f["same_dow_mean"] = f[["lag_7", "lag_14", "lag_21"]].mean(axis=1)
    f["roll7_mean_s7"] = y.shift(7).rolling(7, min_periods=3).mean()
    f["roll7_std_s7"]  = y.shift(7).rolling(7, min_periods=3).std()

    # paket H1: tambahan khusus prediksi besok
    f["lag_1"]         = y.shift(1)
    f["lag_2"]         = y.shift(2)
    f["roll7_mean_s1"] = y.shift(1).rolling(7, min_periods=3).mean()
    return f


def prepare_history(history, treat_zero_as_closed=True, as_of=None):
    """Rapikan riwayat (dari CSV atau API) jadi deret harian tanpa tanggal bolong.

    Urutannya: buang tanggal duplikat (ambil yang terakhir), urutkan, ubah hari tutup
    (Total_Transaksi == 0) jadi NaN kalau treat_zero_as_closed, lalu asfreq("D") supaya
    tanggal yang tidak dikirim muncul sebagai NaN dan shift(7/14/21) tetap kena tanggal yang benar.
    as_of dipakai kalau baris terakhir (mis. hari ini) belum dikirim.
    """
    hist = history[["Tanggal"] + TARGETS].copy()
    hist["Tanggal"] = pd.to_datetime(hist["Tanggal"]).dt.normalize()
    hist = hist.drop_duplicates("Tanggal", keep="last").sort_values("Tanggal")
    if treat_zero_as_closed:
        hist.loc[hist["Total_Transaksi"] == 0, TARGETS] = np.nan
    hist = hist.set_index("Tanggal").asfreq("D")
    if as_of is not None:
        end = pd.Timestamp(as_of).normalize()
        if end < hist.index.max():
            raise ValueError("as_of lebih awal dari tanggal terakhir riwayat.")
        hist = hist.reindex(pd.date_range(hist.index.min(), end, name="Tanggal"))
    return hist.reset_index()


def forecast_next_days(history, bundle, n_days=7, as_of=None):
    """Ramal 1-7 hari ke depan untuk semua target di bundle.

    history: DataFrame dengan Tanggal, Total_Berat_kg, Total_Transaksi, Total_Omzet_Rp
    bundle : hasil joblib.load("demand_forecast_model.joblib")
    Kolom hasil per target: X, X_low, X_high (rentang sekitar 80%).
    """
    if not 1 <= n_days <= MAX_HORIZON:
        raise ValueError(f"n_days harus 1..{MAX_HORIZON} (paket H7 memakai lag minimal 7 hari).")
    hist = prepare_history(history, bundle.get("treat_zero_as_closed", True), as_of)
    if len(hist) < 14:
        raise ValueError("Riwayat minimal 14 hari.")
    future_dates = pd.date_range(hist.Tanggal.max() + pd.Timedelta(days=1), periods=n_days)
    ext = pd.concat([hist, pd.DataFrame({"Tanggal": future_dates})], ignore_index=True)

    out = pd.DataFrame({"Tanggal": future_dates})
    for tgt in bundle["targets"]:
        feat = build_features(ext[["Tanggal", tgt]], tgt).iloc[-n_days:]
        pred = bundle["models"][tgt].predict(feat[bundle["features"]])
        lo, hi = bundle["resid_q"][tgt]
        out[tgt]            = np.round(np.clip(pred, 0, None), 1)
        out[f"{tgt}_low"]   = np.round(np.clip(pred + lo, 0, None), 1)
        out[f"{tgt}_high"]  = np.round(np.clip(pred + hi, 0, None), 1)
    out.insert(1, "Hari", out.Tanggal.dt.day_name())
    return out
# ==== AKHIR KODE BERSAMA ====================================================


def load_bundle(path=DEFAULT_MODEL_PATH):
    """Muat model + metadata. Beri peringatan jika versi scikit-learn berbeda dari saat training."""
    bundle = joblib.load(path)
    trained_with = bundle.get("sklearn_version")
    if trained_with and trained_with != sklearn.__version__:
        warnings.warn(
            f"Model dilatih dengan scikit-learn {trained_with}, runtime memakai {sklearn.__version__}. "
            "Samakan versi atau latih ulang lewat forecasting_umkm.ipynb.",
            RuntimeWarning,
        )
    return bundle


def _main():
    ap = argparse.ArgumentParser(description="Forecast permintaan harian 1-7 hari ke depan")
    ap.add_argument("--history", required=True, help="CSV riwayat: Tanggal, Total_Berat_kg, Total_Transaksi, Total_Omzet_Rp")
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--model", default=str(DEFAULT_MODEL_PATH))
    ap.add_argument("--as-of", default=None, help="paksa riwayat berakhir di tanggal ini (YYYY-MM-DD)")
    a = ap.parse_args()
    hist = pd.read_csv(a.history, parse_dates=["Tanggal"])
    print(forecast_next_days(hist, load_bundle(a.model), a.days, a.as_of).to_string(index=False))


if __name__ == "__main__":
    _main()
