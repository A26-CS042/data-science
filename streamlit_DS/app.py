"""Forecast permintaan harian - JB Laundry (A26-CS042).

Jalankan: python -m streamlit run app.py
Butuh predict.py dan demand_forecast_model.joblib di folder yang sama.
"""
import warnings
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from predict import TARGETS, load_bundle, forecast_next_days, prepare_history

st.set_page_config(page_title="Forecast Laundry", page_icon="🧺", layout="wide")

INK, WATER, AMBER, MUTED, LINE = "#12304A", "#1F7A8C", "#E8A33D", "#5B6B7A", "#D5E3E8"
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BLN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
LABEL = {"Total_Berat_kg": ("Cucian masuk", "kg"), "Total_Transaksi": ("Transaksi", "transaksi"), "Total_Omzet_Rp": ("Omzet", "")}

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
.stApp, .stApp button, .stApp input, .stApp textarea { font-family: 'Plus Jakarta Sans', sans-serif; }
#MainMenu, footer { visibility: hidden; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 2.2rem; max-width: 1180px; }
.jb-hero h1 { font-size: 2.1rem; font-weight: 700; line-height: 1.25; color: #12304A; max-width: 42ch; margin: 0 0 .4rem 0; padding: 0; }
.jb-hero p { color: #5B6B7A; font-size: 1.02rem; margin: 0 0 1.6rem 0; max-width: 62ch; }
.jb-kpi { border-left: 3px solid #1F7A8C; padding: .15rem 0 .15rem .9rem; margin-bottom: 1.2rem; }
.jb-kl { color: #5B6B7A; font-size: .92rem; }
.jb-kv { color: #12304A; font-size: 1.9rem; font-weight: 700; line-height: 1.2; }
.jb-kv span { font-size: .95rem; font-weight: 500; color: #5B6B7A; }
.jb-kr { color: #5B6B7A; font-size: .88rem; }
.jb-sec { color: #12304A; font-size: 1.15rem; font-weight: 700; margin: 1.4rem 0 .2rem 0; }
.jb-sub { color: #5B6B7A; font-size: .92rem; margin: 0 0 1rem 0; }
.jb-line { position: relative; padding-top: 6px; margin-bottom: 1rem; }
.jb-rope { position: absolute; top: 12px; left: 0; right: 0; height: 2px; background: #8A9BA8; }
.jb-items { display: flex; gap: 12px; align-items: flex-start; position: relative; }
.jb-item { flex: 1; min-width: 0; }
.jb-pin { width: 10px; height: 18px; background: #8A9BA8; border-radius: 2px; margin: 0 auto -8px auto; position: relative; z-index: 2; }
.jb-cloth { border-radius: 5px 5px 18px 18px; padding: 16px 8px 10px 8px; text-align: center; background: #D7ECF0; color: #12304A; }
.jb-cloth.hi { background: #E8A33D; }
.jb-cloth.lo { background: #EAF4F6; border: 1px solid #D5E3E8; }
.jb-v { font-size: 1.25rem; font-weight: 700; }
.jb-d { font-size: .8rem; margin-top: 4px; line-height: 1.35; }
.jb-note { background: #EAF4F6; border-left: 3px solid #E8A33D; padding: .8rem 1rem; border-radius: 4px; color: #12304A; font-size: .95rem; max-width: 80ch; }
.jb-dl dt { color: #5B6B7A; font-size: .9rem; margin-top: .8rem; }
.jb-dl dd { margin: 0; color: #12304A; font-size: 1.25rem; font-weight: 700; }
@media (max-width: 700px) { .jb-items { flex-wrap: wrap; } .jb-item { flex: 0 0 30%; } .jb-hero h1 { font-size: 1.6rem; } }
</style>
""", unsafe_allow_html=True)


def idn(v, dec=1):
    return f"{v:,.{dec}f}".replace(",", "§").replace(".", ",").replace("§", ".")


def fmt(v, t):
    return "Rp" + idn(v, 0) if t == "Total_Omzet_Rp" else idn(v, 1)


def tgl(d):
    return f"{d.day} {BLN[d.month - 1]}"


@st.cache_resource
def get_bundle():
    with warnings.catch_warnings(record=True) as w:
        warnings.simplefilter("always")
        b = load_bundle(Path(__file__).resolve().parent / "demand_forecast_model.joblib")
    return b, [str(x.message) for x in w if issubclass(x.category, RuntimeWarning)]


def sample_path():
    here = Path(__file__).resolve().parent
    for d in [here, here / "data" / "forecast", here.parent.parent / "data" / "forecast", Path("data/forecast")]:
        if (d / "dataset_forecasting_daily.csv").exists():
            return d / "dataset_forecasting_daily.csv"


try:
    bundle, warns = get_bundle()
except Exception as e:
    st.error(f"Model tidak bisa dimuat: {e}. Pastikan demand_forecast_model.joblib ada di folder yang sama dan versi scikit-learn sesuai requirements.txt.")
    st.stop()
for m in warns:
    st.warning(m)

# ---------------- sidebar
st.sidebar.markdown("### Pengaturan")
src = st.sidebar.radio("Riwayat penjualan", ["Data contoh", "Upload CSV"])
n_days = st.sidebar.slider("Ramal berapa hari", 1, 7, 7)
tgt = st.sidebar.selectbox("Tampilkan di grafik", TARGETS, format_func=lambda t: LABEL[t][0])
st.sidebar.caption("JB Laundry (A26-CS042)")

if src == "Upload CSV":
    up = st.sidebar.file_uploader("File CSV riwayat harian", type="csv")
    st.sidebar.caption("Kolom wajib: Tanggal, Total_Berat_kg, Total_Transaksi, Total_Omzet_Rp. Hari tutup boleh tidak dikirim.")
    if up is None:
        st.info("Upload CSV riwayat di sidebar, atau pilih Data contoh.")
        st.stop()
    hist = pd.read_csv(up, parse_dates=["Tanggal"])
else:
    p = sample_path()
    if p is None:
        st.error("Data contoh tidak ditemukan. Pilih Upload CSV.")
        st.stop()
    hist = pd.read_csv(p, parse_dates=["Tanggal"])

miss = [c for c in ["Tanggal"] + TARGETS if c not in hist.columns]
if miss:
    st.error(f"Kolom wajib belum ada: {miss}")
    st.stop()
try:
    fc = forecast_next_days(hist, bundle, n_days=n_days)
    clean = prepare_history(hist, bundle.get("treat_zero_as_closed", True))
except Exception as e:
    st.error(f"Prediksi gagal: {e}")
    st.stop()

# ---------------- hero: satu kalimat biasa
r = fc.iloc[0]
d0 = r.Tanggal
B, T, O = TARGETS
st.markdown(
    f'<div class="jb-hero"><h1>{HARI[d0.weekday()]}, {tgl(d0)}: sekitar {idn(r[B], 0)} kg cucian akan masuk, '
    f'kemungkinan antara {idn(r[B + "_low"], 0)} dan {idn(r[B + "_high"], 0)} kg.</h1>'
    f'<p>Perkiraan untuk {n_days} hari ke depan dihitung dari riwayat {len(clean)} hari '
    f'({tgl(clean.Tanggal.min())} sampai {tgl(clean.Tanggal.max())}).</p></div>', unsafe_allow_html=True)

for c, t in zip(st.columns(3), TARGETS):
    n, u = LABEL[t]
    c.markdown(f'<div class="jb-kpi"><div class="jb-kl">{n}</div><div class="jb-kv">{fmt(r[t], t)} <span>{u}</span></div>'
               f'<div class="jb-kr">kemungkinan {fmt(r[t + "_low"], t)} sampai {fmt(r[t + "_high"], t)}</div></div>', unsafe_allow_html=True)

tab1, tab2, tab3 = st.tabs(["Ramalan", "Tabel dan unduh", "Tentang model"])

with tab1:
    n, u = LABEL[tgt]
    vals = fc[tgt].tolist()
    lo, hi = min(vals), max(vals)
    items = ""
    for i, row in fc.iterrows():
        v = row[tgt]
        h = 110 if hi == lo else 90 + (v - lo) / (hi - lo) * 70
        cls = "hi" if (v == hi and hi != lo) else ("lo" if (v == lo and hi != lo) else "")
        items += (f'<div class="jb-item"><div class="jb-pin"></div><div class="jb-cloth {cls}" style="height:{h:.0f}px">'
                  f'<div class="jb-v">{fmt(v, tgt) if tgt != "Total_Omzet_Rp" else idn(v / 1e6, 2) + " jt"}</div>'
                  f'<div class="jb-d">{HARI[row.Tanggal.weekday()][:3]}<br>{row.Tanggal.day} {BLN[row.Tanggal.month - 1][:3]}</div></div></div>')
    st.markdown(f'<div class="jb-sec">Jemuran {n_days} hari ke depan</div>'
                f'<div class="jb-sub">{n} per hari. Kuning paling ramai, putih paling sepi. Tinggi kain mengikuti besar angkanya.</div>'
                f'<div class="jb-line"><div class="jb-rope"></div><div class="jb-items">{items}</div></div>', unsafe_allow_html=True)

    st.markdown('<div class="jb-sec">Riwayat dan ramalan</div>', unsafe_allow_html=True)
    h = clean.tail(42)[["Tanggal", tgt]].rename(columns={tgt: "v"})
    f = fc[["Tanggal", tgt, f"{tgt}_low", f"{tgt}_high"]].set_axis(["Tanggal", "v", "low", "high"], axis=1)
    ax = alt.Axis(format="%d %b", labelColor=MUTED, titleColor=MUTED, grid=False, domainColor=LINE, tickColor=LINE)
    yt = f"{n} ({u})" if u else n
    ay = alt.Axis(labelColor=MUTED, titleColor=MUTED, gridColor=LINE, domain=False)
    x = alt.X("Tanggal:T", axis=ax, title=None)
    band = alt.Chart(f).mark_area(opacity=0.22, color=AMBER).encode(x=x, y=alt.Y("low:Q", title=yt, axis=ay), y2="high:Q")
    act = alt.Chart(h).mark_line(color=WATER, strokeWidth=2, point=alt.OverlayMarkDef(color=WATER, size=28)).encode(
        x=x, y=alt.Y("v:Q", title=yt, axis=ay), tooltip=[alt.Tooltip("Tanggal:T", format="%d %b %Y"), alt.Tooltip("v:Q", title=n, format=",.1f")])
    prd = alt.Chart(f).mark_line(color=AMBER, strokeWidth=3, point=alt.OverlayMarkDef(color=AMBER, size=60)).encode(
        x=x, y="v:Q", tooltip=[alt.Tooltip("Tanggal:T", format="%d %b %Y"), alt.Tooltip("v:Q", title="Ramalan", format=",.1f")])
    st.altair_chart((band + act + prd).properties(height=360).configure_view(stroke=None))
    st.caption("Biru: data aktual (hari tutup dibiarkan kosong). Kuning: ramalan. Area kuning pucat: rentang sekitar 80%.")

with tab2:
    show = fc.copy()
    show["Tanggal"] = show["Tanggal"].dt.date
    show["Hari"] = [HARI[pd.Timestamp(d).weekday()] for d in show["Tanggal"]]
    st.dataframe(show, hide_index=True)
    st.download_button("Unduh ramalan (CSV)", fc.to_csv(index=False).encode(), "forecast_harian.csv", "text/csv")

with tab3:
    names = ", ".join(f"{LABEL[t][0].lower()}: {nm}" for t, nm in bundle.get("model_names", {}).items())
    st.markdown('<div class="jb-sec">Seberapa bisa dipercaya</div>', unsafe_allow_html=True)
    a, b2, c2, d2 = st.columns(4)
    for col, (k, v) in zip([a, b2, c2, d2], [("Selisih rata-rata (MAE)", "12,3 kg"), ("Selisih relatif (MAPE)", "19,9%"), ("R² di data uji", "0,32"), ("MAE validasi silang", "19,8 kg")]):
        col.markdown(f'<dl class="jb-dl"><dt>{k}</dt><dd>{v}</dd></dl>', unsafe_allow_html=True)
    st.markdown(
        '<div class="jb-note">Angka di atas dari data uji September (berat cucian). Hasilnya setara tebakan rata-rata per hari, '
        'dan September termasuk bulan yang tenang, jadi selisih sebenarnya lebih dekat ke 19-20 kg. '
        'Model menangkap pola hari dalam seminggu, tetapi lonjakan mendadak belum tertangkap.</div>', unsafe_allow_html=True)
    st.markdown('<div class="jb-sec">Cara kerja singkat</div>', unsafe_allow_html=True)
    st.markdown(
        f"- Model: {names}.\n"
        f"- Bahan prediksi: hari dalam seminggu dan data penjualan minimal 7 hari lalu, jadi ramalan valid sampai {bundle.get('max_horizon', 7)} hari.\n"
        f"- Dilatih pada {bundle.get('trained_on', {}).get('from')} sampai {bundle.get('trained_on', {}).get('to')} (scikit-learn {bundle.get('sklearn_version')}).\n"
        "- Hari tutup dianggap kosong, bukan permintaan nol.\n"
        "- Belum memperhitungkan promo, cuaca, atau tanggal merah. Rentang 80% masih kasar karena dihitung dari satu bulan data uji.")
