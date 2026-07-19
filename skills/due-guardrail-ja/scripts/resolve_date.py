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
    m = re.search(r"(?:(\d{4})[-/年])?(\d{1,2})[-/月](\d{1,2})日?", text)
    if not m:
        return None
    month, day = int(m.group(2)), int(m.group(3))
    try:
        if m.group(1):
            return datetime.date(int(m.group(1)), month, day)
        # 年省略: 基準日の年。基準日より2ヶ月以上過去になる場合は翌年と解釈する
        candidate = datetime.date(base.year, month, day)
        if (base - candidate).days > 60:
            candidate = datetime.date(base.year + 1, month, day)
        return candidate
    except ValueError:
        return None


def resolve(base_str: str, text: str) -> str:
    base = datetime.date.fromisoformat(base_str)
    text = _normalize(text)

    # 曖昧表現は換算しない（ガードレールの本体）
    if re.search(r"なるべく|できるだけ|早め|近日|追って|目処|めど|頃|ごろ|あたり|以降|未定", text):
        return "UNRESOLVED"

    explicit = _explicit_date(text, base)
    if explicit:
        return explicit.isoformat()

    if re.search(r"本日|今日", text):
        return base.isoformat()
    if "明後日" in text:
        return (base + datetime.timedelta(days=2)).isoformat()
    if "明日" in text:
        return (base + datetime.timedelta(days=1)).isoformat()

    m = re.search(r"(\d+)営業日", text)
    if m:  # 営業日: 土日のみ考慮（祝日は環境依存のため扱わない → 保守的にUNRESOLVED）
        return "UNRESOLVED"
    m = re.search(r"(\d+)日後", text)
    if m:
        return (base + datetime.timedelta(days=int(m.group(1)))).isoformat()
    m = re.search(r"(\d+)週間後", text)
    if m:
        return (base + datetime.timedelta(weeks=int(m.group(1)))).isoformat()

    m = re.search(r"(今週|来週|再来週)の?([月火水木金土日])曜", text)
    if m:
        weeks = {"今週": 0, "来週": 1, "再来週": 2}[m.group(1)]
        return _next_weekday(base, WEEKDAYS[m.group(2)], weeks).isoformat()

    if re.search(r"今月末|月末まで", text) or text == "月末":
        return _month_end(base.year, base.month).isoformat()
    if "来月末" in text:
        y, mo = (base.year + 1, 1) if base.month == 12 else (base.year, base.month + 1)
        return _month_end(y, mo).isoformat()
    m = re.search(r"来月(\d{1,2})日", text)
    if m:
        y, mo = (base.year + 1, 1) if base.month == 12 else (base.year, base.month + 1)
        try:
            return datetime.date(y, mo, int(m.group(1))).isoformat()
        except ValueError:
            return "UNRESOLVED"
    if re.search(r"今年度末|年度末", text):  # 日本の年度: 3月末
        year = base.year if base.month <= 3 else base.year + 1
        return datetime.date(year, 3, 31).isoformat()
    if "年末" in text:
        return datetime.date(base.year, 12, 31).isoformat()

    return "UNRESOLVED"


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
