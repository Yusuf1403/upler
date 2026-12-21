# tests/test_date_parser.py
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from importlib import import_module

ps = import_module("07_parse_sources")
parse_date = ps.parse_date


def test_usa_7_digit():
    # 6152022 = Jun 15 2022 ; 8202022 = Aug 20 2022
    assert parse_date("6152022", "USA") == "20220615"
    assert parse_date("8202022", "USA") == "20220820"


def test_usa_ambiguous_heuristic():
    # 1052022 = Oct 5 2022 (2-digit month first)
    assert parse_date("1052022", "USA") == "20221005"
    assert parse_date("1152022", "USA") == "20221105"


def test_usa_8_digit():
    assert parse_date("12282021", "USA") == "20211228"
    assert parse_date("12302021", "USA") == "20211230"


def test_ind_slash():
    assert parse_date("6/15/2022", "IND") == "20220615"
    assert parse_date("12/1/1998", "IND") == "19981201"
    assert parse_date("1/1/2022",  "IND") == "20220101"


def test_aus_iso_with_time():
    assert parse_date("2022-05-11 00:00:00", "AUS") == "20220511"
    assert parse_date("2022-05-11",          "AUS") == "20220511"


def test_aus_invalid():
    assert parse_date("2021-13-13", "AUS") is None


def test_null_and_empty():
    assert parse_date(None,   "USA") is None
    assert parse_date("",     "USA") is None
    assert parse_date("NULL", "AUS") is None