#!/usr/bin/env python3
"""日本語の期日表現を基準日からカレンダー計算でISO日付に換算する（標準ライブラリのみ）。

使い方:
  python resolve_date.py <基準日 YYYY-MM-DD> "<表現>"
      → ISO日付 or UNRESOLVED
  python resolve_date.py --verify <基準日> "<表現>" <主張日付 YYYY-MM-DD>
      → OK / NG (expected YYYY-MM-DD) / UNVERIFIABLE

設計方針: 換算できる確信がある表現だけを換算し、曖昧な表現（「なるべく早く」等）は
UNRESOLVED を返す。誤った日付を返すくらいなら換算しないほうが安全、という
ガードレールとしての割り切りである。
"""

from __future__ import annotations

import datetime
import re
import sys

WEEKDAYS = {"月": 0, "火": 1, "水": 2, "木": 3, "金": 4, "土": 5, "日": 6}

_ZEN2HAN = str.maketrans("０１２３４５６７８９", "0123456789")


def _normalize(text: str) -> str:
    return text.translate(_ZEN2HAN).replace("曜日", "曜").strip()


def _next_weekday(base: datetime.date, weekday: int, weeks_ahead: int) -> datetime.date:
    """weeks_ahead=0: 今週（基準日を含む週・月曜始まり）のX曜。1: 来週、2: 再来週。"""
    monday = base - datetime.timedelta(days=base.weekday())
    return monday + datetime.timedelta(weeks=weeks_ahead, days=weekday)


def _month_end(year: int, month: int) -> datetime.date:
    if month == 12:
        return datetime.date(year, 12, 31)
    return datetime.date(year, month + 1, 1) - datetime.timedelta(days=1)


def _explicit_date(text: str, base: datetime.date) -> datetime.date | None:
    # 年なしのハイフンは期間とも読める。「3-5日」を 3 月 5 日と決めない。
    m = (
        re.fullmatch(r"(?:(\d{4})年)?(\d{1,2})月(\d{1,2})日", text)
        or re.fullmatch(r"(?:(\d{4})/)?(\d{1,2})/(\d{1,2})", text)
        or re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", text)
    )
    if not m:
        return None
    month, day = int(m[2]), int(m[3])
    if m[1]:
        return datetime.date(int(m[1]), month, day)
    # 60 日前の境界と月日で比較してから、選んだ年で実在日を検証する。
    # 平年の 2/29 を先に構築すると、翌年が閏年でも失敗する。
    year = base.year
    if base.timetuple().tm_yday > 60:
        cutoff = base - datetime.timedelta(days=60)
        if (month, day) < (cutoff.month, cutoff.day):
            year += 1
    return datetime.date(year, month, day)


def resolve(base_str: str, text: str) -> str:
    base = datetime.date.fromisoformat(base_str)
    # 文全体から一部だけを拾わず、抽出済みの単独の期日表現を検証する。
    text = re.sub(r"(?:までに?|締切)$", "", _normalize(text)).strip()
    try:
        return _resolve_date(base, text).isoformat()
    except (ValueError, OverflowError):
        return "UNRESOLVED"


def _resolve_date(base: datetime.date, text: str) -> datetime.date:
    explicit = _explicit_date(text, base)
    if explicit:
        return explicit

    days = {"本日": 0, "今日": 0, "明日": 1, "明後日": 2}
    if text in days:
        return base + datetime.timedelta(days=days[text])

    m = re.fullmatch(r"(\d+)(日|週間)後", text)
    if m:
        return base + datetime.timedelta(days=int(m[1]) * (7 if m[2] == "週間" else 1))

    m = re.fullmatch(r"(今週|来週|再来週)の?([月火水木金土日])曜", text)
    if m:
        weeks = {"今週": 0, "来週": 1, "再来週": 2}[m[1]]
        return _next_weekday(base, WEEKDAYS[m[2]], weeks)

    if text in {"月末", "今月末"}:
        return _month_end(base.year, base.month)
    m = re.fullmatch(r"来月(?:末|の?(\d{1,2})日)", text)
    if m:
        year, month = (base.year + 1, 1) if base.month == 12 else (base.year, base.month + 1)
        return datetime.date(year, month, int(m[1])) if m[1] else _month_end(year, month)
    if text in {"今年度末", "年度末", "来年度末"}:
        year = base.year + int(base.month > 3) + int(text == "来年度末")
        return datetime.date(year, 3, 31)
    if text in {"年末", "今年末", "来年末"}:
        return datetime.date(base.year + int(text == "来年末"), 12, 31)
    raise ValueError("期日を一意に特定できません")


def main() -> None:
    args = sys.argv[1:]
    if args and args[0] == "--verify":
        if len(args) != 4:
            sys.exit("usage: resolve_date.py --verify <基準日> <表現> <主張日付>")
        expected = resolve(args[1], args[2])
        if expected == "UNRESOLVED":
            print("UNVERIFIABLE")
        elif expected == args[3]:
            print("OK")
        else:
            print(f"NG (expected {expected})")
        return
    if len(args) != 2:
        sys.exit("usage: resolve_date.py <基準日 YYYY-MM-DD> <表現>")
    print(resolve(args[0], args[1]))


if __name__ == "__main__":
    main()
