-- ============================================================
-- 03_transform_country.sql  —  Latest-wins + country split + move audit
-- Order: last_flight_date DESC, enrollment_date DESC, load_ts DESC, source_row DESC
-- ============================================================

CREATE OR REPLACE TEMP TABLE AFFECTED_MEMBERS AS
SELECT DISTINCT member_id FROM STG_MEMBER
WHERE batch_id = :batch_id AND member_id IS NOT NULL;

CREATE OR REPLACE TEMP TABLE BATCH_LATEST AS
SELECT * FROM (
  SELECT s.*,
         ROW_NUMBER() OVER (
           PARTITION BY member_id
           ORDER BY last_flight_date DESC NULLS LAST,
                    enrollment_date  DESC NULLS LAST,
                    load_ts          DESC,
                    source_row       DESC
         ) AS rn
  FROM STG_MEMBER s
  WHERE batch_id = :batch_id AND member_id IS NOT NULL
) WHERE rn = 1;

-- Capture country moves BEFORE merge
CREATE OR REPLACE TEMP TABLE COUNTRY_CHANGES AS
SELECT b.member_id,
       c.country AS old_country,
       b.country AS new_country
FROM BATCH_LATEST b
LEFT JOIN MEMBER_CURRENT c ON b.member_id = c.member_id
WHERE b.country IS NOT NULL
  AND COALESCE(c.country, '') <> b.country;

-- MERGE latest into MEMBER_CURRENT (only if strictly better)
MERGE INTO MEMBER_CURRENT t
USING BATCH_LATEST s
ON t.member_id = s.member_id
WHEN MATCHED AND (
     COALESCE(s.last_flight_date, '1900-01-01'::DATE)
       > COALESCE(t.last_flight_date, '1900-01-01'::DATE)
  OR (COALESCE(s.last_flight_date, '1900-01-01'::DATE)
        = COALESCE(t.last_flight_date, '1900-01-01'::DATE)
      AND COALESCE(s.enrollment_date, '1900-01-01'::DATE)
         >= COALESCE(t.enrollment_date, '1900-01-01'::DATE))
  OR (COALESCE(s.last_flight_date, '1900-01-01'::DATE)
        = COALESCE(t.last_flight_date, '1900-01-01'::DATE)
      AND COALESCE(s.enrollment_date, '1900-01-01'::DATE)
        = COALESCE(t.enrollment_date, '1900-01-01'::DATE)
      AND s.load_ts >= t.last_load_ts)
)
THEN UPDATE SET
  member_name      = s.member_name,
  enrollment_date  = s.enrollment_date,
  last_flight_date = s.last_flight_date,
  tier_code        = s.tier_code,
  agent_name       = s.agent_name,
  state            = s.state,
  country          = s.country,
  post_code        = s.post_code,
  dob              = s.dob,
  is_active        = s.is_active,
  age              = s.age,
  stale_member     = s.stale_member,
  last_load_ts     = s.load_ts,
  last_batch_id    = s.batch_id
WHEN NOT MATCHED THEN INSERT (
  member_id, member_name, enrollment_date, last_flight_date,
  tier_code, agent_name, state, country, post_code, dob,
  is_active, age, stale_member, last_load_ts, last_batch_id)
VALUES (
  s.member_id, s.member_name, s.enrollment_date, s.last_flight_date,
  s.tier_code, s.agent_name, s.state, s.country, s.post_code, s.dob,
  s.is_active, s.age, s.stale_member, s.load_ts, s.batch_id);

-- Audit country moves
INSERT INTO MEMBER_COUNTRY_HISTORY
SELECT member_id, old_country, new_country, CURRENT_TIMESTAMP(), :batch_id
FROM COUNTRY_CHANGES;

-- Country target refresh (example: USA)
DELETE FROM MEMBER_TARGET_USA
WHERE member_id IN (SELECT member_id FROM COUNTRY_CHANGES WHERE old_country = 'USA');

MERGE INTO MEMBER_TARGET_USA t
USING (
  SELECT * FROM MEMBER_CURRENT
  WHERE country = 'USA'
    AND member_id IN (SELECT member_id FROM AFFECTED_MEMBERS)
) s
ON t.member_id = s.member_id
WHEN MATCHED THEN UPDATE SET
  member_name = s.member_name, enrollment_date = s.enrollment_date,
  last_flight_date = s.last_flight_date, tier_code = s.tier_code,
  agent_name = s.agent_name, state = s.state, country = s.country,
  post_code = s.post_code, dob = s.dob, is_active = s.is_active,
  age = s.age, stale_member = s.stale_member,
  last_load_ts = s.last_load_ts, last_batch_id = s.last_batch_id
WHEN NOT MATCHED THEN INSERT (
  member_id, member_name, enrollment_date, last_flight_date,
  tier_code, agent_name, state, country, post_code, dob,
  is_active, age, stale_member, last_load_ts, last_batch_id)
VALUES (
  s.member_id, s.member_name, s.enrollment_date, s.last_flight_date,
  s.tier_code, s.agent_name, s.state, s.country, s.post_code, s.dob,
  s.is_active, s.age, s.stale_member, s.last_load_ts, s.last_batch_id);

-- Dynamic country target creation
CREATE OR REPLACE PROCEDURE CREATE_COUNTRY_TARGETS()
RETURNS STRING LANGUAGE SQL AS
$$
DECLARE
  c CURSOR FOR
    SELECT DISTINCT UPPER(REGEXP_REPLACE(country, '[^A-Za-z0-9_]', '_')) AS k
    FROM MEMBER_CURRENT WHERE country IS NOT NULL;
  tbl STRING;
BEGIN
  FOR rec IN c DO
    tbl := 'MEMBER_TARGET_' || rec.k;
    EXECUTE IMMEDIATE 'CREATE TABLE IF NOT EXISTS ' || tbl
                      || ' LIKE MEMBER_TARGET_TEMPLATE';
  END FOR;
  RETURN 'ok';
END;
$$;