-- ============================================================
-- 04_json.sql  —  Flatten redemption JSON + joins
-- ============================================================

INSERT INTO STG_REDEMPTION (
  batch_id, member_id, feed_date, txn_id, txn_date,
  partner, miles_redeemed, status, source_file, load_ts, record_hash
)
SELECT
  r.batch_id,
  r.payload:member_id::STRING                            AS member_id,
  TRY_TO_DATE(r.payload:feed_date::STRING, 'YYYYMMDD')   AS feed_date,
  f.value:txn_id::STRING                                 AS txn_id,
  TRY_TO_DATE(f.value:txn_date::STRING, 'YYYYMMDD')      AS txn_date,
  f.value:partner::STRING                                AS partner,
  TRY_TO_NUMBER(f.value:miles_redeemed::STRING)          AS miles_redeemed,
  f.value:status::STRING                                 AS status,
  r.file_name, r.load_ts,
  SHA2(CONCAT_WS('|',
    r.payload:member_id::STRING, r.payload:feed_date::STRING,
    f.value:txn_id::STRING, f.value:txn_date::STRING,
    f.value:partner::STRING, f.value:miles_redeemed::STRING,
    f.value:status::STRING), 256) AS record_hash
FROM RAW_REDEMPTION_LANDING r,
LATERAL FLATTEN(input => r.payload:redemptions) f
WHERE r.batch_id = :batch_id
  AND r.payload:member_id IS NOT NULL;

-- Join pattern 1: current profile
SELECT r.member_id, m.member_name, m.country, m.tier_code,
       r.txn_id, r.txn_date, r.partner, r.miles_redeemed, r.status
FROM STG_REDEMPTION r
JOIN MEMBER_CURRENT m ON r.member_id = m.member_id;