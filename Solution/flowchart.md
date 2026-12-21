# SkyPoints — Solution Flowchart

## 1. Mermaid flowchart (renders in GitHub / VS Code / mermaid.live)

```mermaid
flowchart TD
    Q["Question/<br/>USA.csv · IND.csv · AUS.xlsx<br/>(date formats differ)"] --> P["07_parse_sources.py<br/>Normalize → canonical pipe<br/>USA=MMDDYYYY · IND=MM/DD/YYYY · AUS=YYYY-MM-DD"]
    P --> L1["01_ddl.sql → RAW_MEMBER_LANDING<br/>immutable · append-only · batch_id"]
    Q --> J["Redemption JSON feed"] --> L2["RAW_REDEMPTION_LANDING<br/>VARIANT · immutable"]
    L1 --> S["02_staging.sql → STG_MEMBER<br/>TRY_TO_DATE · AGE · STALE_MEMBER (>90d)"]
    L2 --> JF["04_json.sql → LATERAL FLATTEN<br/>STG_REDEMPTION"]
    S --> DQ["05_validations.sql → DQ_RESULT<br/>mandatory · unique · date · reference"]
    S --> CW["03_transform_country.sql<br/>Latest wins:<br/>flight_date ↓ · enroll ↓ · load_ts ↓ · row ↓"]
    CW --> MC["MEMBER_CURRENT<br/>(one row per member)"]
    CW --> CH["MEMBER_COUNTRY_HISTORY<br/>(move audit)"]
    CW --> CT["MEMBER_TARGET_USA<br/>MEMBER_TARGET_IND<br/>MEMBER_TARGET_AUS<br/>…"]
    JF --> JOIN["Join to MEMBER_CURRENT<br/>on member_id"]
    CT --> JOIN
    DQ --> QN["Quarantine bad rows<br/>never silently fix"]
    style Q fill:#e3f2fd
    style DQ fill:#ffebee
    style QN fill:#ffebee
    style CT fill:#e8f5e9
    style MC fill:#e8f5e9