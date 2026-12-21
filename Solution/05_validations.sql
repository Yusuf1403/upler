-- ============================================================
-- 05_validations.sql  —  DQ checks → DQ_RESULT
-- ============================================================

INSERT INTO DQ_RESULT (batch_id, check_name, severity, failed_count, sample_value)
SELECT :batch_id, 'mandatory_member_id', 'ERROR', COUNT(*), NULL
FROM STG_MEMBER WHERE batch_id = :batch_id
  AND (member_id IS NULL OR TRIM(member_id) = '');

INSERT INTO DQ_RESULT (batch_id, check_name, severity, failed_count, sample_value)
SELECT :batch_id, 'mandatory_member_name', 'ERROR', COUNT(*), NULL
FROM STG_MEMBER WHERE batch_id = :batch_id
  AND (member_name IS NULL OR TRIM(member_name) = '');

INSERT INTO DQ_RESULT (batch_id, check_name, severity, failed_count, sample_value)
SELECT :batch_id, 'mandatory_enrollment_date', 'ERROR', COUNT(*), NULL
FROM STG_MEMBER WHERE batch_id = :batch_id
  AND enrollment_date IS NULL;

INSERT INTO DQ_RESULT (batch_id, check_name, severity, failed_count, sample_value)
SELECT :batch_id, 'duplicate_member_id_in_batch', 'ERROR', COUNT(*), ANY_VALUE(member_id)
FROM (SELECT member_id FROM STG_MEMBER
      WHERE batch_id = :batch_id AND member_id IS NOT NULL
      GROUP BY member_id HAVING COUNT(*) > 1);

INSERT INTO DQ_RESULT (batch_id, check_name, severity, failed_count, sample_value)
SELECT :batch_id, 'future_enrollment_date', 'ERROR', COUNT(*), NULL
FROM STG_MEMBER WHERE batch_id = :batch_id
  AND enrollment_date > CURRENT_DATE();

INSERT INTO DQ_RESULT (batch_id, check_name, severity, failed_count, sample_value)
SELECT :batch_id, 'future_flight_date', 'WARN', COUNT(*), NULL
FROM STG_MEMBER WHERE batch_id = :batch_id
  AND last_flight_date > CURRENT_DATE();

INSERT INTO DQ_RESULT (batch_id, check_name, severity, failed_count, sample_value)
SELECT :batch_id, 'invalid_tier_code', 'WARN', COUNT(*), ANY_VALUE(tier_code)
FROM STG_MEMBER WHERE batch_id = :batch_id
  AND tier_code IS NOT NULL
  AND tier_code NOT IN ('PLT','SLV','GLD');

INSERT INTO DQ_RESULT (batch_id, check_name, severity, failed_count, sample_value)
SELECT :batch_id, 'invalid_dob', 'WARN', COUNT(*), NULL
FROM STG_MEMBER WHERE batch_id = :batch_id
  AND dob IS NOT NULL AND dob > CURRENT_DATE();

INSERT INTO DQ_RESULT (batch_id, check_name, severity, failed_count, sample_value)
SELECT :batch_id, 'duplicate_txn_id', 'ERROR', COUNT(*), ANY_VALUE(txn_id)
FROM (SELECT txn_id FROM STG_REDEMPTION
      WHERE batch_id = :batch_id AND txn_id IS NOT NULL
      GROUP BY txn_id HAVING COUNT(*) > 1);

INSERT INTO DQ_RESULT (batch_id, check_name, severity, failed_count, sample_value)
SELECT :batch_id, 'negative_miles_redeemed', 'ERROR', COUNT(*), NULL
FROM STG_REDEMPTION WHERE batch_id = :batch_id AND miles_redeemed < 0;

INSERT INTO DQ_RESULT (batch_id, check_name, severity, failed_count, sample_value)
SELECT :batch_id, 'invalid_redemption_status', 'WARN', COUNT(*), ANY_VALUE(status)
FROM STG_REDEMPTION WHERE batch_id = :batch_id
  AND status NOT IN ('COMPLETED','PENDING','CANCELLED','FAILED');

INSERT INTO DQ_RESULT (batch_id, check_name, severity, failed_count, sample_value)
SELECT :batch_id, 'redemption_member_not_found', 'WARN', COUNT(*), ANY_VALUE(r.member_id)
FROM STG_REDEMPTION r
LEFT JOIN MEMBER_CURRENT m ON r.member_id = m.member_id
WHERE r.batch_id = :batch_id AND m.member_id IS NULL;