import importlib.util
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "resolve_date",
    Path(__file__).parents[1] / "skills" / "due-guardrail-ja" / "scripts" / "resolve_date.py",
)
rd = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rd)


def test_explicit():
    assert rd.resolve("2026-04-01", "4月22日まで") == "2026-04-22"
    assert rd.resolve("2026-04-01", "2026/4/22") == "2026-04-22"
    assert rd.resolve("2026-12-10", "1月15日まで") == "2027-01-15"  # 年またぎ


def test_relative_weekday():
    # 2026-05-20は水曜。来週月曜=05-25、再来週の月曜=06-01
    assert rd.resolve("2026-05-20", "来週月曜") == "2026-05-25"
    assert rd.resolve("2026-05-20", "再来週の月曜日") == "2026-06-01"
    assert rd.resolve("2026-05-20", "今週金曜") == "2026-05-22"


def test_relative_days_months():
    assert rd.resolve("2026-04-01", "明日") == "2026-04-02"
    assert rd.resolve("2026-04-01", "10日後") == "2026-04-11"
    assert rd.resolve("2026-04-01", "2週間後") == "2026-04-15"
    assert rd.resolve("2026-04-01", "今月末") == "2026-04-30"
    assert rd.resolve("2026-12-05", "来月末") == "2027-01-31"
    assert rd.resolve("2026-04-01", "来月10日") == "2026-05-10"
    assert rd.resolve("2026-06-01", "年度末") == "2027-03-31"
    assert rd.resolve("2026-02-01", "年度末") == "2026-03-31"


def test_unresolved_guardrail():
    for expr in ["なるべく早く", "近日中", "今月中を目処", "月末頃", "追って連絡", "3営業日以内"]:
        assert rd.resolve("2026-04-01", expr) == "UNRESOLVED", expr


def test_qualified_deadlines():
    assert rd.resolve("2026-04-01", "来月末まで") == "2026-05-31"
    assert rd.resolve("2028-01-31", "来月末までに") == "2028-02-29"
    assert rd.resolve("2026-04-01", "来年度末") == "2028-03-31"
    assert rd.resolve("2026-04-01", "来年末") == "2027-12-31"
    assert rd.resolve("2026-04-01", "２０２６年４月２日まで") == "2026-04-02"


def test_no_partial_match():
    for text in [
        "明日または来週金曜",
        "来月末以降",
        "2026年4月1日から3営業日後",
        "4月31日",
        "来月31日",
        "2026年2月29日",
        "明日までではない",
        "999999999999日後",
    ]:
        assert rd.resolve("2026-01-01", text) == "UNRESOLVED", text


def test_range_is_not_a_date():
    for expr in ("3-5日", "３-５日まで", "3-5", "3～5日", "3月5日から7日"):
        assert rd.resolve("2026-01-01", expr) == "UNRESOLVED"
    for expr in ("2026-03-05", "3/5", "3月5日"):
        assert rd.resolve("2026-01-01", expr) == "2026-03-05"


def test_leap_date_with_omitted_year():
    assert rd.resolve("2027-12-01", "2月29日まで") == "2028-02-29"
    assert rd.resolve("2027-01-01", "2月29日") == "UNRESOLVED"
    assert rd.resolve("2027-12-01", "2027年2月29日") == "UNRESOLVED"
    assert rd.resolve("2028-12-01", "2月29日") == "UNRESOLVED"
    assert rd.resolve("2028-04-29", "2月29日") == "2028-02-29"
