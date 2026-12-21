-- ============================================================
-- 02_staging.sql  —  Parse flat file → STG_MEMBER; derive AGE + STALE_MEMBER
-- Pipe: |D|Name|Id|Enroll|Flight|Tier|Agent|State|Country|DOB|Active
-- ============================================================

INSERT INTO STG_MEMBER (
  batch_id, member_name, member_id, enrollment_date, last_flight_date,
  tier_code, agent_name, state, country, post_code, dob, is_active,
  age, stale_member, source_file, source_row, load_ts, record_hash
)
WITH parsed AS (
  SELECT
    batch_id,
    file_name,
    file_row_number,
    load_ts,
    SPLIT_PART(record_text, '|', 3)  AS member_name,
    SPLIT_PART(record_text, '|', 4)  AS member_id,
    TRY_TO_DATE(SPLIT_PART(record_text, '|', 5), 'YYYYMMDD') AS enrollment_date,
    TRY_TO_DATE(SPLIT_PART(record_text, '|', 6), 'YYYYMMDD') AS last_flight_date,
    NULLIF(SPLIT_PART(record_text, '|', 7),  '') AS tier_code,
    NULLIF(SPLIT_PART(record_text, '|', 8),  '') AS agent_name,
    NULLIF(SPLIT_PART(record_text, '|', 9),  '') AS state,
    NULLIF(SPLIT_PART(record_text, '|', 10), '') AS country,
    NULL::NUMBER AS post_code,
    TRY_TO_DATE(SPLIT_PART(record_text, '|', 11), 'YYYYMMDD') AS dob,
    NULLIF(SPLIT_PART(record_text, '|', 12), '') AS is_active
  FROM RAW_MEMBER_LANDING
  WHERE batch_id = :batch_id
    AND SPLIT_PART(record_text, '|', 2) = 'D'
)
SELECT
  batch_id, member_name, member_id,
  enrollment_date, last_flight_date,
  tier_code, agent_name, state, country, post_code, dob, is_active,
  CASE
    WHEN dob IS NULL THEN NULL
    ELSE DATEDIFF(year, dob, CURRENT_DATE())
         - IFF(DATEADD(year, DATEDIFF(year, dob, CURRENT_DATE()), dob) > CURRENT_DATE(), 1, 0)
  END AS age,
  IFF(last_flight_date IS NULL
      OR DATEDIFF(day, last_flight_date, CURRENT_DATE()) > 90,
      TRUE, FALSE) AS stale_member,
  file_name       AS source_file,
  file_row_number AS source_row,
  load_ts,
  SHA2(CONCAT_WS('|',
    member_name, member_id,
    TO_VARCHAR(enrollment_date), TO_VARCHAR(last_flight_date),
    tier_code, agent_name, state, country,
    TO_VARCHAR(dob), is_active), 256) AS record_hash
FROM parsed;