"""Parse the NSO Statistical Yearbook 2025 appendix (34 provinces) from a pdftotext -layout dump.

The published PDF is cited in sources.json. This reader is the one the tests and the MVP lens build use, because it
sees the same text the P0 extraction checked. "-" is the yearbook's mark for a real zero; ".." is no data (None).
"""

from __future__ import annotations

import re
from pathlib import Path

from . import vn_admin_units as U

# Yearbook row labels, in the order the appendix prints them.
PROVINCE_LABELS = [
    "Hà Nội", "Bắc Ninh", "Quảng Ninh", "Hải Phòng", "Hưng Yên", "Ninh Bình", "Cao Bằng", "Tuyên Quang",
    "Lào Cai", "Thái Nguyên", "Lạng Sơn", "Phú Thọ", "Điện Biên", "Lai Châu", "Sơn La", "Thanh Hóa",
    "Nghệ An", "Hà Tĩnh", "Quảng Trị", "Huế", "Đà Nẵng", "Quảng Ngãi", "Gia Lai", "Khánh Hòa", "Đắk Lắk",
    "Lâm Đồng", "TP. Hồ Chí Minh", "Đồng Nai", "Tây Ninh", "Cần Thơ", "Vĩnh Long", "Đồng Tháp", "Cà Mau",
    "An Giang",
]
NATIONAL = "CẢ NƯỚC - WHOLE COUNTRY"
_NUM = r"-?\d[\d.]*(?:,\d+)?|-|\.\."


def to_float(token: str) -> float | None:
    if token == "..":
        return None
    if token == "-":
        return 0.0
    return float(token.replace(".", "").replace(",", "."))


def parse_tables(text: str, numbers: list[int]) -> dict[int, dict]:
    """{table number: {years, national, provinces: {code: [values]}, labels}} for each requested appendix table."""
    lines = text.split("\n")
    # The appendix body starts once the contents have been passed. The first real table 5 sits after line 48,000
    # in the 2025 dump; scanning the whole file is still cheap.
    start = 0
    for i, line in enumerate(lines):
        if re.match(r"^\s{0,8}5\s{2,}\S", line) and "CẢ NƯỚC" in "\n".join(lines[i:i + 40]):
            start = i
            break
    out = {}
    label_re = re.compile(r"^\s*(%s|%s)\s{2,}(.*)$" % (re.escape(NATIONAL), "|".join(map(re.escape, PROVINCE_LABELS))))
    for n in numbers:
        starts = []
        for i in range(start, len(lines)):
            if re.match(r"^\s{0,8}%d\s{2,}\S" % n, lines[i]) or re.match(
                    r"^\s{0,8}%d\s{3,}(?:phân|by|năm|theo)" % n, lines[i]):
                window = "\n".join(lines[i:i + 45])
                if "CẢ NƯỚC" in window or any(p in window for p in PROVINCE_LABELS):
                    starts.append(i)
        years = None
        rows: dict[str, list[float | None]] = {}
        for s in starts:
            block = lines[s:s + 80]
            hdr: list[str] = []
            for j, line in enumerate(block):
                if j > 0 and re.match(r"^\s{0,8}(?:\(Tiếp theo\)\s*)?\d{1,3}\s{2,}\S", line) and not re.match(
                        r"^\s{0,8}%d\s" % n, line):
                    break
                if years is None and "CẢ NƯỚC" not in line and j > 1:
                    ys = re.findall(r"\b(20[12]\d)\b", line)
                    stripped = re.sub(r"Sơ bộ|Prel\.", "", line)
                    if ys and (len(ys) >= 2 or re.fullmatch(r"20[12]\d", line.strip())) and not re.search(
                            r"[A-Za-zà-ỹ]{5}", stripped):
                        hdr.extend(ys)
                if NATIONAL in line and years is None:
                    years = hdr[:] or None
                m = label_re.match(line)
                if not m:
                    continue
                name, rest = m.group(1), m.group(2)
                vals = [to_float(v) for v in re.findall(r"(?<![\w])(" + _NUM + r")(?![\w])", rest)]
                if name not in rows and vals:
                    rows[name] = vals
        provinces = {}
        for label, vals in rows.items():
            if label == NATIONAL:
                continue
            code = U.province_code(label)
            if code is None:
                raise ValueError(f"table {n}: no province code for {label!r}")
            provinces[code] = vals
        out[n] = {"years": years, "national": rows.get(NATIONAL), "provinces": provinces, "labels": {
            code: label for label, code in ((lb, U.province_code(lb)) for lb in rows if lb != NATIONAL)}}
    return out


def load(path: str | Path, numbers: list[int]) -> dict[int, dict]:
    return parse_tables(Path(path).read_text(encoding="utf-8"), numbers)


def last(values: list[float | None] | None, index: int) -> float | None:
    if not values:
        return None
    if index < 0:
        index = len(values) + index
    if index < 0 or index >= len(values):
        return None
    return values[index]


def series(table: dict, index: int) -> dict[str, list[dict]]:
    """{province code: [{year, value}, ...]} when the table header lists years. A fixed column has no series."""
    years = table.get("years") or []
    if not years:
        return {}
    out = {}
    for code, vals in table["provinces"].items():
        pts = []
        for k, year in enumerate(years):
            if k < len(vals):
                pts.append({"year": int(year), "value": vals[k]})
        if pts:
            out[code] = pts
    return out
