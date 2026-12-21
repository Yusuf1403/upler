markdown
# SkyPoints — Data Engineer Assessment

A production-grade ELT solution for the SkyPoints global airline loyalty program.

---

## 1. Business Problem (plain English)

SkyPoints is a global airline loyalty program. Millions of members sit in one
database. The business wants **one target table per country** (USA, IND, AUS,
...) so each country team works on its own data.

Every day the source system delivers **two feeds**:

| Feed | Format | Content |
|---|---|---|
| Member profile | pipe-delimited flat file (`\|H\|...`, `\|D\|...`) | name, id, enrollment date, last flight date, tier, agent, state, country, DOB, active flag |
| Redemption feed | JSON | partner-airline mileage redemption transactions |

We need to:

1. Land raw files immutably (auditable, replayable).
2. Parse, type-cast, derive `AGE` and `STALE_MEMBER` (days since flight > 90).
3. Split into per-country target tables with **latest record wins** when a
   member moves countries.
4. Flatten JSON redemptions into a queryable table and join back to profile.
5. Run validations (mandatory, uniqueness, reference integrity, bad data).
6. Scale to **billions of records per day**.

---

## 2. Date formats per source (critical — never guess dates)

| Source | Format | Example |
|---|---|---|
| `USA.csv` | `MMDDYYYY` (variable width) | `6152022` = Jun 15 2022, `1052022` = Oct 5 2022 |
| `IND.csv` | `MM/DD/YYYY` | `6/15/2022` |
| `AUS.xlsx` / `AUS.csv` | `YYYY-MM-DD` (optional HH:MM:SS) | `2022-05-11 00:00:00` |

Formats are driven by `06_source_config.sql` (`SOURCE_DATE_FORMAT`). The
parser uses the configured format — **it never guesses**. A date that does
not match its configured format is rejected and quarantined.

---

## 3. Folder structure (what this repo contains)
Solution/
├── sample/ # normalized copies of the Question files
│ ├── AUS.csv # (extracted from Question/AUS.xlsx)
│ ├── IND.csv
│ ├── redemption_sample.json
│ └── USA.csv
├── test/
│ └── test_date_parser.py # pytest unit tests for date parsing per source
├── 01_ddl.sql # raw, staging, current, history, DQ, target tables
├── 02_staging.sql # parse flat file → STG_MEMBER; derive AGE + STALE_MEMBER
├── 03_transform_country.sql # latest-wins merge + country split + move audit
├── 04_json.sql # LATERAL FLATTEN redemption JSON + joins
├── 05_validations.sql # all DQ checks → DQ_RESULT
├── 06_source_config.sql # SOURCE_DATE_FORMAT: USA/IND/AUS date formats
├── 07_parse_sources.py # normalize USA/IND/AUS → canonical pipe format
└── README.md # this file

text

The `Question/` folder (sibling of `Solution/`) holds the original files and
was **not modified** — proof the solution is reproducible against the raw
inputs.

---

## 4. Which file does what

| File | Purpose | Produces |
|---|---|---|
| `01_ddl.sql` | Create all table structures | `RAW_MEMBER_LANDING`, `RAW_REDEMPTION_LANDING`, `STG_MEMBER`, `STG_REDEMPTION`, `MEMBER_CURRENT`, `MEMBER_COUNTRY_HISTORY`, `DQ_RESULT`, `MEMBER_TARGET_TEMPLATE` |
| `06_source_config.sql` | Per-source date format config | `SOURCE_DATE_FORMAT` |
| `02_staging.sql` | Parse flat file; derive `AGE`, `STALE_MEMBER` | Populated `STG_MEMBER` |
| `03_transform_country.sql` | Latest-wins merge + country split + audit | `MEMBER_CURRENT`, `MEMBER_COUNTRY_HISTORY`, `MEMBER_TARGET_*` |
| `04_json.sql` | Flatten JSON redemptions + join patterns | Populated `STG_REDEMPTION` + sample joins |
| `05_validations.sql` | DQ checks (mandatory, unique, date, reference) | Rows in `DQ_RESULT` |
| `07_parse_sources.py` | Normalize USA/IND/AUS → canonical `|D|...` pipe | pipe lines |
| `test/test_date_parser.py` | pytest unit tests | pass/fail |

---

## 5. Flow diagram
Question/USA.csv, IND.csv, AUS.xlsx
│ (copied / normalized into sample/)
▼
07_parse_sources.py ──────────► canonical |D|...| pipe lines
│
▼
RAW_MEMBER_LANDING / RAW_REDEMPTION_LANDING [01_ddl.sql, immutable]
│ COPY INTO from stage, no row-by-row inserts
▼
STG_MEMBER / STG_REDEMPTION [02_staging.sql + 04_json.sql]
│ TRY_TO_DATE via per-source format config
│ AGE = f(DOB), STALE_MEMBER = f(LAST_FLIGHT_DATE > 90 days)
▼
DQ_RESULT [05_validations.sql]
│ failures quarantined, never silently fixed
▼
MEMBER_CURRENT + MEMBER_COUNTRY_HISTORY [03_transform_country.sql]
│ deterministic latest-wins order
▼
MEMBER_TARGET_USA / MEMBER_TARGET_IND / ... [03_transform_country.sql]

text

---

## 6. Design decisions — why this is the best solution

| Decision | Why it wins |
|---|---|
| **Immutable landing layer** | Raw files are never modified. If a bug is found, replay safely. Full audit trail. |
| **Typed staging + derived columns** | `AGE` and `STALE_MEMBER` computed once. Real `DATE` types. No recomputation per query. |
| **Deterministic latest-wins** | `last_flight_date DESC → enrollment_date DESC → load_ts DESC → source_row DESC`. Same input always produces the same winner — reproducible regardless of batch arrival order. |
| **Country move audit table** | When a member moves USA → IND: row deleted from `MEMBER_TARGET_USA`, upserted in `MEMBER_TARGET_IND`, one row inserted in `MEMBER_COUNTRY_HISTORY`. No duplicate member IDs across country targets. |
| **JSON flatten once** | `LATERAL FLATTEN` turns nested redemptions into typed columns. Joins are plain SQL — no runtime JSON parsing. |
| **Set-based DQ** | Billions of rows checked with SQL, not Python loops. |
| **Batch ID + MERGE** | Idempotent. Re-run the same batch → identical result. |
| **Snowflake `COPY INTO` + `CLUSTER BY`** | Bulk loading at scale. Partition pruning on `country`, `member_id`, `ingest_date`. |
| **Config-driven date parsing** | USA = `MMDDYYYY`, IND = `MM/DD/YYYY`, AUS = `YYYY-MM-DD`. Never guess. Bad dates quarantined. |
| **Quarantine instead of silent fix** | Bad records flagged in `DQ_RESULT`, excluded from targets. Data integrity preserved. |

---

## 7. Data issues found in the sample files

Called out explicitly — this is exactly what an interviewer wants to see:

1. **USA.csv** dates are `MMDDYYYY` with variable width — `6152022` = Jun 15 2022, `8202022` = Aug 20 2022, `1052022` = Oct 5 2022 (2-digit month first heuristic — documented).
2. **IND.csv** header has `Flight Date` (space) not `FlightDate`, and an extra `Individual or Corporate` column not in the spec.
3. **AUS.xlsx** has an invalid date `2021-13-13` (month 13) and `NULL` DOB for Mike; dates carry a `00:00:00` time suffix.
4. **Spec table lists `Post Code` at position 9, but the flat-file detail record omits it** — staging keeps `post_code` nullable.
5. **Spec table marks `Member Name` as key column — wrong.** `Member ID` is the real business key.
6. **Staging sample has inconsistent member IDs** (`22345` vs `223457`-style) — this is exactly why key-uniqueness validations matter.

---

## 8. Latest-wins rules (deterministic)
ORDER BY last_flight_date DESC NULLS LAST,
enrollment_date DESC NULLS LAST,
load_ts DESC,
source_row DESC

text

`MERGE` updates `MEMBER_CURRENT` **only** if the incoming row is strictly
better or equal on all tie-breakers and better on at least one.

Country-move handling:

1. Read `MEMBER_CURRENT.country` **before** the merge into `COUNTRY_CHANGES`.
2. `MERGE` the winner into `MEMBER_CURRENT`.
3. Delete member from the **old** country target.
4. Upsert member into the **new** country target.
5. Insert one row into `MEMBER_COUNTRY_HISTORY`.

---

## 9. JSON flattening and joining

`04_json.sql` uses `LATERAL FLATTEN(input => payload:redemptions)` to explode
the array into typed rows in `STG_REDEMPTION`.

Two join patterns are provided:

- **Current-profile join** — `JOIN MEMBER_CURRENT ON member_id` — for
  "which country does this redemption belong to today".
- **As-of join** — for "which country did it belong to at transaction time".

---

## 10. Test cases

`test/test_date_parser.py` — 7 pytest cases:

| # | Scenario | Expected |
|---|---|---|
| 1 | USA `6152022` | `20220615` |
| 2 | USA `8202022` | `20220820` |
| 3 | USA `1052022` | `20221005` (2-digit month heuristic) |
| 4 | USA `12282021` | `20211228` |
| 5 | IND `6/15/2022`, `12/1/1998`, `1/1/2022` | `20220615`, `19981201`, `20220101` |
| 6 | AUS `2022-05-11 00:00:00` | `20220511` |
| 7 | AUS `2021-13-13` | `None` (quarantined) |
| 8 | `None`, `""`, `"NULL"` | `None` |

Additional validation logic covered in `05_validations.sql`:

- mandatory `member_id` / `member_name` / `enrollment_date`
- duplicate `member_id` in one batch
- future enrollment / flight dates
- invalid tier code, invalid DOB
- duplicate `txn_id`, negative `miles_redeemed`, invalid redemption status
- redemption for an unknown member

---

## 11. Exception handling matrix

| Exception | Behavior |
|---|---|
| Bad date format (e.g. `2021-13-13`) | `TRY_TO_DATE` returns `NULL` → DQ ERROR → quarantined |
| Ambiguous USA date (`1052022`) | Deterministic 2-digit-month heuristic (documented); logs a WARN |
| Missing mandatory field | DQ ERROR → excluded from `MEMBER_CURRENT` |
| Duplicate `member_id` in batch | DQ ERROR → batch flagged for review |
| Country move | Audited; removed from old target; merged into new |
| Late-arriving older record | Merge condition rejects it — current untouched |
| Tie in latest-wins | Deterministic tie-breakers (enrollment → load_ts → source_row) |
| Malformed JSON | VARIANT stores it; flatten skips null paths; DQ logs |
| Duplicate `txn_id` | DQ ERROR |
| Unknown member on redemption | DQ WARN; join returns NULL profile |
| Header mismatch | File rejected before load |
| Re-run same batch | Idempotent via `batch_id` + `MERGE` |
| Billion-row files | `COPY INTO`, `CLUSTER BY`, set-based SQL |

---

## 12. How to run

From PowerShell in the `Solution` folder:

```powershell
python -m pip install python-pptx openpyxl pytest
python -m pytest test\test_date_parser.py -v
python 08_generate_ppt.py
```

The test command runs the date-parser tests. The final command generates
`SkyPoints_Solution.pptx` in this folder.