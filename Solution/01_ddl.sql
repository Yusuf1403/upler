-- ============================================================
-- 01_ddl.sql  —  SkyPoints tables (Snowflake)
-- ============================================================

-- 1. RAW landing (immutable)
CREATE OR REPLACE TABLE RAW_MEMBER_LANDING (
  batch_id        STRING,
  file_name       STRING,
  file_row_number NUMBER,
  record_type     STRING,
  record_text     STRING,
  load_ts         TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
  ingest_date     DATE DEFAULT CURRENT_DATE()
) CLUSTER BY (ingest_date, file_name);

CREATE OR REPLACE TABLE RAW_REDEMPTION_LANDING (
  batch_id    STRING,
  file_name   STRING,
  payload     VARIANT,
  load_ts     TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP(),
  ingest_date DATE DEFAULT CURRENT_DATE()
) CLUSTER BY (ingest_date, file_name);

-- 2. STAGING
CREATE OR REPLACE TABLE STG_MEMBER (
  batch_id         STRING,
  member_name      STRING,
  member_id        STRING,
  enrollment_date  DATE,
  last_flight_date DATE,
  tier_code        STRING,
  agent_name       STRING,
  state            STRING,
  country          STRING,
  post_code        NUMBER,
  dob              DATE,
  is_active        STRING,
  age              NUMBER,
  stale_member     BOOLEAN,
  source_file      STRING,
  source_row       NUMBER,
  load_ts          TIMESTAMP_NTZ,
  record_hash      STRING
) CLUSTER BY (country, member_id);

CREATE OR REPLACE TABLE STG_REDEMPTION (
  batch_id       STRING,
  member_id      STRING,
  feed_date      DATE,
  txn_id         STRING,
  txn_date       DATE,
  partner        STRING,
  miles_redeemed NUMBER,
  status         STRING,
  source_file    STRING,
  load_ts        TIMESTAMP_NTZ,
  record_hash    STRING
) CLUSTER BY (member_id, txn_date);

-- 3. CURRENT (latest-wins snapshot)
CREATE OR REPLACE TABLE MEMBER_CURRENT (
  member_id        STRING PRIMARY KEY,
  member_name      STRING,
  enrollment_date  DATE,
  last_flight_date DATE,
  tier_code        STRING,
  agent_name       STRING,
  state            STRING,
  country          STRING,
  post_code        NUMBER,
  dob              DATE,
  is_active        STRING,
  age              NUMBER,
  stale_member     BOOLEAN,
  last_load_ts     TIMESTAMP_NTZ,
  last_batch_id    STRING
) CLUSTER BY (country, member_id);

-- 4. Country move audit
CREATE OR REPLACE TABLE MEMBER_COUNTRY_HISTORY (
  member_id   STRING,
  old_country STRING,
  new_country STRING,
  changed_at  TIMESTAMP_NTZ,
  batch_id    STRING
) CLUSTER BY (member_id);

-- 5. DQ
CREATE OR REPLACE TABLE DQ_RESULT (
  batch_id     STRING,
  check_name   STRING,
  severity     STRING,
  failed_count NUMBER,
  sample_value STRING,
  created_at   TIMESTAMP_NTZ DEFAULT CURRENT_TIMESTAMP()
);

-- 6. Country target template
CREATE OR REPLACE TABLE MEMBER_TARGET_TEMPLATE (
  member_id        STRING,
  member_name      STRING,
  enrollment_date  DATE,
  last_flight_date DATE,
  tier_code        STRING,
  agent_name       STRING,
  state            STRING,
  country          STRING,
  post_code        NUMBER,
  dob              DATE,
  is_active        STRING,
  age              NUMBER,
  stale_member     BOOLEAN,
  last_load_ts     TIMESTAMP_NTZ,
  last_batch_id    STRING
) CLUSTER BY (member_id);