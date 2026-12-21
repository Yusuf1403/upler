-- ============================================================
-- 06_source_config.sql  —  Never guess dates
-- ============================================================

CREATE OR REPLACE TABLE SOURCE_DATE_FORMAT (
  source_pattern STRING,
  date_format    STRING,
  country_hint   STRING,
  notes          STRING
);

INSERT INTO SOURCE_DATE_FORMAT VALUES
  ('%USA%', 'MMDDYYYY',   'USA', 'Variable width: 6152022 = Jun 15 2022, 1052022 = Oct 5 2022'),
  ('%IND%', 'MM/DD/YYYY', 'IND', 'Slash-separated: 6/15/2022'),
  ('%AUS%', 'YYYY-MM-DD', 'AUS', 'ISO with optional HH:MM:SS suffix');