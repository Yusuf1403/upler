# 07_parse_sources.py
# Normalize USA.csv / IND.csv / AUS (csv or xlsx) → canonical pipe format
# Date format per source — never guess.
#   USA: MMDDYYYY (variable width; 6152022 = Jun 15 2022)
#   IND: MM/DD/YYYY
#   AUS: YYYY-MM-DD (with optional HH:MM:SS)

import csv
from datetime import datetime
from pathlib import Path

def parse_date(value, source):
    if value is None:
        return None
    s = str(value).strip()
    if s == "" or s.upper() == "NULL":
        return None
    s = s.split(" ")[0]  # strip time part

    if source == "USA":
        # MMDDYYYY variable width
        if not s.isdigit() or len(s) < 6:
            return None
        year = s[-4:]
        rest = s[:-4]
        if not (1900 <= int(year) <= 2100):
            return None
        if len(rest) == 4:
            m, d = int(rest[:2]), int(rest[2:])
            if 1 <= m <= 12 and 1 <= d <= 31:
                return f"{year}{m:02d}{d:02d}"
            return None
        if len(rest) == 3:
            m, d = int(rest[:2]), int(rest[2])
            if 1 <= m <= 12 and 1 <= d <= 31:
                return f"{year}{m:02d}{d:02d}"
            m, d = int(rest[0]), int(rest[1:])
            if 1 <= m <= 12 and 1 <= d <= 31:
                return f"{year}{m:02d}{d:02d}"
            return None
        if len(rest) == 2:
            m, d = int(rest[0]), int(rest[1])
            if 1 <= m <= 12 and 1 <= d <= 31:
                return f"{year}{m:02d}{d:02d}"
        return None

    if source == "IND":
        try:
            return datetime.strptime(s, "%m/%d/%Y").strftime("%Y%m%d")
        except ValueError:
            return None

    if source == "AUS":
        try:
            return datetime.strptime(s, "%Y-%m-%d").strftime("%Y%m%d")
        except ValueError:
            return None

    return None


def to_pipe(name, mid, enroll, flight, tier, agent, state, country, dob, active):
    return "|D|{n}|{i}|{e}|{f}|{t}|{a}|{s}|{c}|{d}|{x}".format(
        n=(name or "").replace("|", " "),
        i=(str(mid) if mid is not None else ""),
        e=enroll or "", f=flight or "",
        t=tier or "", a=agent or "", s=state or "", c=country or "",
        d=dob or "", x=active or "",
    )


def parse_usa(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            yield to_pipe(
                name=r.get("Name"), mid=r.get("ID"),
                enroll=parse_date(r.get("EnrollmentDate"), "USA"),
                flight=parse_date(r.get("FlightDate"), "USA"),
                tier=r.get("TierCode"), agent="", state="",
                country="USA", dob="", active="A",
            )


def parse_ind(path):
    with Path(path).open(newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            yield to_pipe(
                name=r.get("Name"), mid=r.get("ID"),
                enroll=parse_date(r.get("EnrollmentDate"), "IND"),
                flight=parse_date(r.get("Flight Date"), "IND"),
                tier=r.get("TierCode"), agent="", state="",
                country="IND",
                dob=parse_date(r.get("DOB"), "IND"), active="A",
            )


def parse_aus(path):
    p = Path(path)
    if p.suffix.lower() == ".csv":
        with p.open(newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                yield to_pipe(
                    name=r.get("Member Name"), mid=r.get("Unique ID"),
                    enroll=parse_date(r.get("Date of Enrollment"), "AUS"),
                    flight=parse_date(r.get("Date of Flight"), "AUS"),
                    tier=r.get("Tier Type"), agent="", state="",
                    country="AUS",
                    dob=parse_date(r.get("Date of Birth"), "AUS"), active="A",
                )
        return
    from openpyxl import load_workbook
    wb = load_workbook(p, read_only=True, data_only=True)
    ws = wb.active
    rows = ws.iter_rows(values_only=True)
    hdr = [str(h).strip() for h in next(rows)]
    idx = {h: i for i, h in enumerate(hdr)}
    for r in rows:
        yield to_pipe(
            name=r[idx["Member Name"]], mid=r[idx["Unique ID"]],
            enroll=parse_date(r[idx["Date of Enrollment"]], "AUS"),
            flight=parse_date(r[idx["Date of Flight"]], "AUS"),
            tier=r[idx["Tier Type"]], agent="", state="",
            country="AUS",
            dob=parse_date(r[idx["Date of Birth"]], "AUS"), active="A",
        )