-- =============================================================================
-- Query Agregasi Rekapitulasi Kas & Kalkulasi Metrik Bisnis JB Laundry (CS042-46)
-- =============================================================================
-- Target Database : PostgreSQL (mengacu ke backend/prisma/schema.prisma)
-- Zona Waktu      : Asia/Jakarta (WIB)
-- Parameter Uji   : Ganti :from_date dan :to_date dengan tanggal 'YYYY-MM-DD'
--                   (contoh: '2026-11-01' s/d '2026-11-30')
-- =============================================================================


-- -----------------------------------------------------------------------------
-- 1A. Rekap Kas Masuk (Total Debit Harian & Pemisahan per Metode Bayar)
--     Sumber: transactions.paid_at (cash basis = uang benar-benar diterima)
--     Catatan: Ketiga metode (CASH, QRIS, BCA_TRANSFER) selalu muncul walau 0,
--              dan transaksi pada order berstatus CANCELLED dikecualikan.
-- -----------------------------------------------------------------------------
WITH bounds AS (
    SELECT
        (:from_date::date::timestamp AT TIME ZONE 'Asia/Jakarta') AT TIME ZONE 'UTC' AS start_utc,
        ((:to_date::date + 1)::timestamp AT TIME ZONE 'Asia/Jakarta') AT TIME ZONE 'UTC' AS end_utc
),
methods(payment_method) AS (
    VALUES ('CASH'), ('QRIS'), ('BCA_TRANSFER')
),
agg_by_method AS (
    SELECT
        t.payment_method::text AS payment_method,
        COALESCE(SUM(t.amount), 0)::bigint AS amount,
        COUNT(*)::int AS transactions
    FROM transactions t
    JOIN orders o ON o.id = t.order_id
    CROSS JOIN bounds b
    WHERE t.paid_at >= b.start_utc
      AND t.paid_at < b.end_utc
      AND o.order_status <> 'CANCELLED'
    GROUP BY t.payment_method
),
total_cash AS (
    SELECT NULLIF(SUM(amount), 0) AS grand_total
    FROM agg_by_method
)
SELECT
    m.payment_method,
    COALESCE(a.amount, 0)::bigint AS amount,
    COALESCE(a.transactions, 0)::int AS transactions,
    ROUND(COALESCE(a.amount * 100.0 / tc.grand_total, 0)::numeric, 2) AS share_pct
FROM methods m
LEFT JOIN agg_by_method a ON a.payment_method = m.payment_method
CROSS JOIN total_cash tc
ORDER BY CASE m.payment_method
    WHEN 'CASH' THEN 1
    WHEN 'QRIS' THEN 2
    WHEN 'BCA_TRANSFER' THEN 3
END;


-- -----------------------------------------------------------------------------
-- 1B. Ringkasan Operasional Order, Tagihan (Omzet), Piutang & AOV
--     Sumber: orders.created_at (order basis; order CANCELLED dikecualikan)
--     Catatan: Order sah bernilai Rp0 (garansi/gratis) tetap dihitung ke
--              jumlah order dan beban berat (kg), sesuai DATA_DICTIONARY.md.
-- -----------------------------------------------------------------------------
WITH bounds AS (
    SELECT
        (:from_date::date::timestamp AT TIME ZONE 'Asia/Jakarta') AT TIME ZONE 'UTC' AS start_utc,
        ((:to_date::date + 1)::timestamp AT TIME ZONE 'Asia/Jakarta') AT TIME ZONE 'UTC' AS end_utc
),
order_agg AS (
    SELECT
        COUNT(*)::int AS orders_count,
        ROUND(COALESCE(SUM(o.weight_kg), 0)::numeric, 2) AS total_weight_kg,
        COALESCE(SUM(o.total_price), 0)::bigint AS total_billed
    FROM orders o
    CROSS JOIN bounds b
    WHERE o.created_at >= b.start_utc
      AND o.created_at < b.end_utc
      AND o.order_status <> 'CANCELLED'
),
paid_toward_period_orders AS (
    SELECT
        COALESCE(SUM(t.amount), 0)::bigint AS total_paid
    FROM transactions t
    JOIN orders o ON o.id = t.order_id
    CROSS JOIN bounds b
    WHERE o.created_at >= b.start_utc
      AND o.created_at < b.end_utc
      AND o.order_status <> 'CANCELLED'
)
SELECT
    oa.orders_count,
    oa.total_weight_kg,
    oa.total_billed,
    GREATEST(oa.total_billed - p.total_paid, 0)::bigint AS outstanding,
    CASE
        WHEN oa.orders_count > 0
            THEN ROUND((oa.total_billed::numeric / oa.orders_count), 2)
        ELSE 0
    END AS avg_order_value_rp
FROM order_agg oa
CROSS JOIN paid_toward_period_orders p;


-- -----------------------------------------------------------------------------
-- 2. Tren Kas Masuk, Order, Berat & Omzet (Harian / Mingguan / Bulanan)
--    Parameter :granularity = 'day' | 'week' | 'month'
--    Catatan:
--      - Konversi timestamp UTC -> Asia/Jakarta sebelum date_trunc().
--      - date_trunc('week', ...) di PostgreSQL dimulai hari Senin (ISO week).
--      - generate_series() memastikan periode tanpa transaksi tetap bernilai 0
--        agar grafik Recharts tidak terputus.
-- -----------------------------------------------------------------------------
WITH bounds AS (
    SELECT
        :from_date::date AS from_dt,
        :to_date::date AS to_dt,
        :granularity::text AS gran,
        (:from_date::date::timestamp AT TIME ZONE 'Asia/Jakarta') AT TIME ZONE 'UTC' AS start_utc,
        ((:to_date::date + 1)::timestamp AT TIME ZONE 'Asia/Jakarta') AT TIME ZONE 'UTC' AS end_utc
),
buckets AS (
    SELECT
        generate_series(
            date_trunc(b.gran, b.from_dt::timestamp),
            date_trunc(b.gran, b.to_dt::timestamp),
            CASE b.gran
                WHEN 'day' THEN INTERVAL '1 day'
                WHEN 'week' THEN INTERVAL '1 week'
                WHEN 'month' THEN INTERVAL '1 month'
            END
        )::date AS period_start
    FROM bounds b
),
cash_rows AS (
    SELECT
        date_trunc(b.gran, (t.paid_at AT TIME ZONE 'UTC') AT TIME ZONE 'Asia/Jakarta')::date AS period_start,
        SUM(CASE WHEN t.payment_method = 'CASH' THEN t.amount ELSE 0 END)::bigint AS cash,
        SUM(CASE WHEN t.payment_method = 'QRIS' THEN t.amount ELSE 0 END)::bigint AS qris,
        SUM(CASE WHEN t.payment_method = 'BCA_TRANSFER' THEN t.amount ELSE 0 END)::bigint AS bca_transfer,
        COALESCE(SUM(t.amount), 0)::bigint AS cash_in_total,
        COUNT(*)::int AS transactions
    FROM transactions t
    JOIN orders o ON o.id = t.order_id
    CROSS JOIN bounds b
    WHERE t.paid_at >= b.start_utc
      AND t.paid_at < b.end_utc
      AND o.order_status <> 'CANCELLED'
    GROUP BY 1
),
order_rows AS (
    SELECT
        date_trunc(b.gran, (o.created_at AT TIME ZONE 'UTC') AT TIME ZONE 'Asia/Jakarta')::date AS period_start,
        COUNT(*)::int AS orders,
        ROUND(COALESCE(SUM(o.weight_kg), 0)::numeric, 2) AS weight_kg,
        COALESCE(SUM(o.total_price), 0)::bigint AS billed
    FROM orders o
    CROSS JOIN bounds b
    WHERE o.created_at >= b.start_utc
      AND o.created_at < b.end_utc
      AND o.order_status <> 'CANCELLED'
    GROUP BY 1
)
SELECT
    TO_CHAR(bk.period_start, 'YYYY-MM-DD') AS period_start,
    COALESCE(c.cash_in_total, 0)::bigint AS cash_in_total,
    COALESCE(c.cash, 0)::bigint AS cash,
    COALESCE(c.qris, 0)::bigint AS qris,
    COALESCE(c.bca_transfer, 0)::bigint AS bca_transfer,
    COALESCE(c.transactions, 0)::int AS transactions,
    COALESCE(ord.orders, 0)::int AS orders,
    COALESCE(ord.weight_kg, 0)::numeric(10, 2) AS weight_kg,
    COALESCE(ord.billed, 0)::bigint AS billed
FROM buckets bk
LEFT JOIN cash_rows c ON c.period_start = bk.period_start
LEFT JOIN order_rows ord ON ord.period_start = bk.period_start
ORDER BY bk.period_start;


-- -----------------------------------------------------------------------------
-- 3. Distribusi Layanan 3-Dimensi DS (Jenis Laundry, Pakaian, Layanan Tambahan)
--    Menghitung jumlah order, total berat, omzet tagihan, serta pangsa (%) omzet.
-- -----------------------------------------------------------------------------
WITH bounds AS (
    SELECT
        (:from_date::date::timestamp AT TIME ZONE 'Asia/Jakarta') AT TIME ZONE 'UTC' AS start_utc,
        ((:to_date::date + 1)::timestamp AT TIME ZONE 'Asia/Jakarta') AT TIME ZONE 'UTC' AS end_utc
),
filtered_orders AS (
    SELECT o.*
    FROM orders o
    CROSS JOIN bounds b
    WHERE o.created_at >= b.start_utc
      AND o.created_at < b.end_utc
      AND o.order_status <> 'CANCELLED'
),
grand_total AS (
    SELECT
        NULLIF(COUNT(*), 0) AS total_orders,
        NULLIF(SUM(total_price), 0) AS total_billed
    FROM filtered_orders
)
-- 3A. Per Jenis Laundry (REGULER, EXPRESS, KILAT, KHUSUS)
SELECT
    'LAUNDRY_TYPE' AS dimension,
    fo.laundry_type::text AS code,
    COALESCE(s.name, fo.laundry_type::text) AS name,
    COUNT(*)::int AS orders,
    ROUND(COALESCE(SUM(fo.weight_kg), 0)::numeric, 2) AS weight_kg,
    COALESCE(SUM(fo.total_price), 0)::bigint AS billed,
    ROUND(COALESCE(SUM(fo.total_price) * 100.0 / gt.total_billed, 0)::numeric, 2) AS revenue_share_pct
FROM filtered_orders fo
LEFT JOIN services s
       ON s.dimension = 'LAUNDRY_TYPE' AND s.code = fo.laundry_type::text
CROSS JOIN grand_total gt
GROUP BY fo.laundry_type, s.name, gt.total_billed

UNION ALL

-- 3B. Per Jenis Pakaian (BIASA, SATUAN, BIASA_SATUAN)
SELECT
    'CLOTHING_TYPE' AS dimension,
    fo.clothing_type::text AS code,
    CASE fo.clothing_type
        WHEN 'BIASA' THEN 'Kiloan'
        WHEN 'SATUAN' THEN 'Satuan'
        WHEN 'BIASA_SATUAN' THEN 'Kiloan + Satuan'
    END AS name,
    COUNT(*)::int AS orders,
    ROUND(COALESCE(SUM(fo.weight_kg), 0)::numeric, 2) AS weight_kg,
    COALESCE(SUM(fo.total_price), 0)::bigint AS billed,
    ROUND(COALESCE(SUM(fo.total_price) * 100.0 / gt.total_billed, 0)::numeric, 2) AS revenue_share_pct
FROM filtered_orders fo
CROSS JOIN grand_total gt
GROUP BY fo.clothing_type, gt.total_billed

UNION ALL

-- 3C. Per Layanan Tambahan (TIDAK_ADA, SETRIKA, SETRIKA_EXPRESS, SETRIKA_KILAT, TREATMENT, LAINNYA)
SELECT
    'ADDITIONAL_SERVICE' AS dimension,
    fo.additional_service::text AS code,
    COALESCE(s.name, fo.additional_service::text) AS name,
    COUNT(*)::int AS orders,
    ROUND(COALESCE(SUM(fo.weight_kg), 0)::numeric, 2) AS weight_kg,
    COALESCE(SUM(fo.total_price), 0)::bigint AS billed,
    ROUND(COALESCE(SUM(fo.total_price) * 100.0 / gt.total_billed, 0)::numeric, 2) AS revenue_share_pct
FROM filtered_orders fo
LEFT JOIN services s
       ON s.dimension = 'ADDITIONAL_SERVICE' AND s.code = fo.additional_service::text
CROSS JOIN grand_total gt
GROUP BY fo.additional_service, s.name, gt.total_billed
ORDER BY dimension, orders DESC, billed DESC;


-- -----------------------------------------------------------------------------
-- 4. Rincian Transaksi Kas Masuk untuk Laporan PDF & Audit Buku Kas Fisik (UAT)
--    Catatan: Tidak menyertakan customer_phone (PII) sesuai kebijakan privasi.
-- -----------------------------------------------------------------------------
WITH bounds AS (
    SELECT
        (:from_date::date::timestamp AT TIME ZONE 'Asia/Jakarta') AT TIME ZONE 'UTC' AS start_utc,
        ((:to_date::date + 1)::timestamp AT TIME ZONE 'Asia/Jakarta') AT TIME ZONE 'UTC' AS end_utc
)
SELECT
    TO_CHAR((t.paid_at AT TIME ZONE 'UTC') AT TIME ZONE 'Asia/Jakarta', 'YYYY-MM-DD HH24:MI') AS paid_at_wib,
    o.order_code,
    o.customer_name,
    o.clothing_type::text AS clothing_type,
    o.laundry_type::text AS laundry_type,
    o.additional_service::text AS additional_service,
    o.weight_kg,
    t.payment_method::text AS payment_method,
    t.amount
FROM transactions t
JOIN orders o ON o.id = t.order_id
CROSS JOIN bounds b
WHERE t.paid_at >= b.start_utc
  AND t.paid_at < b.end_utc
  AND o.order_status <> 'CANCELLED'
ORDER BY t.paid_at ASC, t.created_at ASC;


-- -----------------------------------------------------------------------------
-- 5. Baseline Proyeksi Beban Harian (4 Hari yang Sama di Minggu Sebelumnya)
--    Digunakan sebagai baseline fallback ketika layanan model FastAPI offline.
--    Parameter :target_date = 'YYYY-MM-DD'
-- -----------------------------------------------------------------------------
WITH sample_dates AS (
    SELECT (:target_date::date - (n * 7))::date AS biz_date
    FROM generate_series(1, 4) AS n
),
daily_orders AS (
    SELECT
        ((o.created_at AT TIME ZONE 'UTC') AT TIME ZONE 'Asia/Jakarta')::date AS biz_date,
        COUNT(*)::int AS orders,
        COALESCE(SUM(o.weight_kg), 0)::float8 AS weight_kg
    FROM orders o
    WHERE o.created_at >= (((:target_date::date - 28)::timestamp AT TIME ZONE 'Asia/Jakarta') AT TIME ZONE 'UTC')
      AND o.created_at < (((:target_date::date - 6)::timestamp AT TIME ZONE 'Asia/Jakarta') AT TIME ZONE 'UTC')
      AND o.order_status <> 'CANCELLED'
    GROUP BY 1
)
SELECT
    ROUND(AVG(COALESCE(d.orders, 0))::numeric, 1) AS baseline_predicted_orders,
    ROUND(AVG(COALESCE(d.weight_kg, 0))::numeric, 2) AS baseline_predicted_weight_kg,
    COUNT(d.biz_date)::int AS active_days_found
FROM sample_dates sd
LEFT JOIN daily_orders d ON d.biz_date = sd.biz_date;


-- -----------------------------------------------------------------------------
-- 6. Peak Day (Hari Tersibuk dalam Rentang Tanggal)
--    Menghasilkan hari dengan total tagihan (omzet) tertinggi, beserta jumlah
--    order dan total berat pada hari tersebut.
-- -----------------------------------------------------------------------------
WITH bounds AS (
    SELECT
        (:from_date::date::timestamp AT TIME ZONE 'Asia/Jakarta') AT TIME ZONE 'UTC' AS start_utc,
        ((:to_date::date + 1)::timestamp AT TIME ZONE 'Asia/Jakarta') AT TIME ZONE 'UTC' AS end_utc
),
daily_summary AS (
    SELECT
        ((o.created_at AT TIME ZONE 'UTC') AT TIME ZONE 'Asia/Jakarta')::date AS biz_date,
        COUNT(*)::int AS orders_count,
        ROUND(COALESCE(SUM(o.weight_kg), 0)::numeric, 2) AS total_weight_kg,
        COALESCE(SUM(o.total_price), 0)::bigint AS total_billed
    FROM orders o
    CROSS JOIN bounds b
    WHERE o.created_at >= b.start_utc
      AND o.created_at < b.end_utc
      AND o.order_status <> 'CANCELLED'
    GROUP BY 1
)
SELECT
    TO_CHAR(biz_date, 'YYYY-MM-DD') AS peak_date,
    TRIM(TO_CHAR(biz_date, 'Day')) AS day_name,
    orders_count,
    total_weight_kg,
    total_billed
FROM daily_summary
ORDER BY total_billed DESC, orders_count DESC, total_weight_kg DESC
LIMIT 1;


-- -----------------------------------------------------------------------------
-- 7. Agregasi Riwayat Harian (14-30 Hari Terakhir) untuk Payload Demand Forecast
--    Menyuplai field history[] pada POST /api/v1/predict-demand (CS042-78).
--    Parameter :lookback_days = 14..30 (disarankan 21 atau 30), :end_date = 'YYYY-MM-DD'
--    Catatan: Hari tanpa order tetap muncul bernilai 0 agar deret harian
--             kontinu (model forecast menandai Total_Transaksi = 0 sebagai tutup).
-- -----------------------------------------------------------------------------
WITH params AS (
    SELECT
        (:end_date::date - (:lookback_days::int - 1))::date AS from_dt,
        :end_date::date AS to_dt,
        (((:end_date::date - (:lookback_days::int - 1))::timestamp AT TIME ZONE 'Asia/Jakarta') AT TIME ZONE 'UTC') AS start_utc,
        (((:end_date::date + 1)::timestamp AT TIME ZONE 'Asia/Jakarta') AT TIME ZONE 'UTC') AS end_utc
),
calendar_days AS (
    SELECT generate_series(p.from_dt, p.to_dt, INTERVAL '1 day')::date AS biz_date
    FROM params p
),
daily_orders AS (
    SELECT
        ((o.created_at AT TIME ZONE 'UTC') AT TIME ZONE 'Asia/Jakarta')::date AS biz_date,
        ROUND(COALESCE(SUM(o.weight_kg), 0)::numeric, 1)::float8 AS total_berat_kg,
        COUNT(*)::int AS total_transaksi,
        COALESCE(SUM(o.total_price), 0)::bigint::float8 AS total_omzet_rp
    FROM orders o
    CROSS JOIN params p
    WHERE o.created_at >= p.start_utc
      AND o.created_at < p.end_utc
      AND o.order_status <> 'CANCELLED'
    GROUP BY 1
)
SELECT
    TO_CHAR(cd.biz_date, 'YYYY-MM-DD') AS "Tanggal",
    COALESCE(d.total_berat_kg, 0.0) AS "Total_Berat_kg",
    COALESCE(d.total_transaksi, 0) AS "Total_Transaksi",
    COALESCE(d.total_omzet_rp, 0.0) AS "Total_Omzet_Rp"
FROM calendar_days cd
LEFT JOIN daily_orders d ON d.biz_date = cd.biz_date
ORDER BY cd.biz_date ASC;
