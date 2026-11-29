#!/usr/bin/env python3
"""Rebuild the MVP map data from the vendored yearbook text, PCI workbook and defence files.

Reads web/data/world.json (the dissolved 34-province hex map) and writes lenses, defence, province
kinds and source citations. Does not download anything.
"""

from __future__ import annotations

import csv
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from pipeline.build.lenses import DOMAIN_NOTE, PCI_COLORS, R, percentile_domain  # noqa: E402
from pipeline.mvp_lenses import NOTES, PCI_SUBS, SPECS, province_values  # noqa: E402
from pipeline.sources._xlsx import read_xlsx  # noqa: E402
from pipeline.sources.vn_vcci_pci import GROUPS, SUBINDICES  # noqa: E402
from pipeline.sources.yearbook_text import load  # noqa: E402
from pipeline.sources import vn_admin_units as U  # noqa: E402

WEB = ROOT / "web" / "data"
FIX = ROOT / "tests" / "fixtures"
YB = "vn_nso_yearbook"
PCI = "vn_vcci_pci"

# NQ 30, 36 and 39 of 2026: these three units are centrally run cities. Short names stay the yearbook names.
CITY_NOW = {
    "22": ("NQ 36/2026/QH16, 24 August 2026", "Nghị quyết 36/2026/QH16, ngày 24/8/2026"),
    "24": ("NQ 39/2026/QH16, 24 August 2026", "Nghị quyết 39/2026/QH16, ngày 24/8/2026"),
    "75": ("NQ 30/2026/QH16, 24 April 2026", "Nghị quyết 30/2026/QH16, ngày 24/4/2026"),
}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def nice_domain(values, log: bool):
    dom = percentile_domain([v for v in values if v is not None], log)
    if not dom:
        return [0, 1]
    if log and dom[0] <= 0:
        pos = [v for v in values if v is not None and v > 0]
        dom = percentile_domain(pos, True) or [min(pos), max(pos)]
    if dom[0] >= dom[1]:
        dom = [dom[0], dom[0] + 1]
    return dom


def lens_shell(lid, group, name, unit, fmt, ramp, higher, source, desc, note, scale, level, values, **extra):
    body = {
        "id": lid, "group": group, "name": name, "short_name": extra.get("short") or name,
        "unit": unit, "format": fmt, "scale": scale, "ramp": ramp, "higher_is": higher,
        "source": source, "description": desc, "note": note, "level": level,
        "icon": extra.get("icon", "l-people"), "emoji": extra.get("emoji", ""),
        "values": values,
    }
    if fmt == "category":
        body["categories"] = extra["categories"]
        body["domain"] = [0, len(extra["categories"]) - 1]
        body["ramp"] = [c["color"] for c in extra["categories"]]
    else:
        log = scale == "log"
        if log and any(v is not None and v <= 0 for v in values):
            body["scale"] = "linear"
            log = False
        body["domain"] = nice_domain(values, log)
        if ramp == R["div"]:
            m = max(abs(body["domain"][0]), abs(body["domain"][1])) or 1
            body["domain"] = [-m, m]
        body["scale_note"] = DOMAIN_NOTE
    return body


def paint(by_code, cells, owner, states):
    out = []
    for c in cells:
        o = owner[c]
        out.append(None if o < 0 else by_code.get(states[o]["fips"]))
    return out


def build_lenses():
    world = json.loads((WEB / "world.json").read_text(encoding="utf-8"))
    old = json.loads((WEB / "lenses.json").read_text(encoding="utf-8"))
    cells, owner, states = old["cells"], world["owner"], world["states"]
    numbers = sorted({spec[4] for spec in SPECS} | {6})
    tables = load(FIX / "nso" / "NG2025.txt", numbers)
    values = province_values(tables)

    groups = [
        {"id": "people", "name": "People"},
        {"id": "prosperity", "name": "Prosperity"},
        {"id": "enterprise", "name": "Enterprise", "icon": "i-manufacturing"},
        {"id": "business", "name": "Business climate", "icon": "i-public_admin"},
        {"id": "living", "name": "Daily life"},
        {"id": "culture", "name": "Culture and tourism"},
        {"id": "environment", "name": "Environment", "icon": "g-hazards"},
        {"id": "place", "name": "Place", "icon": "l-forest"},
    ]
    icons = {
        "pop_density": "l-density", "urban_share": "l-developed", "pop_growth": "l-people",
        "tfr": "l-age", "life_exp": "l-uninsured", "net_migration": "l-commute",
        "grdp_pc": "l-income", "income_pc": "l-income", "poverty": "l-poverty", "hdi": "l-degrees",
        "unemployment": "l-poverty", "trained_labour": "l-degrees", "labour_productivity": "i-manufacturing",
        "fdi_capital": "i-finance", "firms_per_1000": "i-manufacturing", "rice": "i-agriculture",
        "fishery": "i-agriculture", "forest_cover": "l-forest", "pupils_per_teacher": "l-degrees",
        "doctors_per_10k": "l-uninsured", "health_insurance": "l-uninsured", "clean_water": "l-amenities",
        "heritage": "l-degrees", "tour_revenue": "i-accommodation", "internet": "l-broadband",
    }
    emoji = {
        "pop_density": "👥", "urban_share": "🏙️", "pop_growth": "📈", "tfr": "👶", "life_exp": "❤️",
        "net_migration": "🧳", "grdp_pc": "💰", "income_pc": "💵", "poverty": "📉", "hdi": "🎓",
        "unemployment": "😐", "trained_labour": "🎓", "labour_productivity": "⚙️", "fdi_capital": "🏗️",
        "firms_per_1000": "🏢", "rice": "🌾", "fishery": "🐟", "forest_cover": "🌳",
        "pupils_per_teacher": "📚", "doctors_per_10k": "🩺", "health_insurance": "🏥",
        "clean_water": "🚰", "heritage": "🏛️", "tour_revenue": "🧳", "internet": "📶",
    }
    lenses = []
    for lid, group, name, unit, _table, _col, fmt, higher, ramp, scale in SPECS:
        per = values[lid]
        lenses.append(lens_shell(
            lid, group, name, unit, fmt, R[ramp], higher, YB,
            f"{name}. {NOTES[lid]} Source: National Statistics Office, Statistical Yearbook of Viet Nam 2025.",
            "2025 is preliminary." if "2025" in NOTES[lid] else None,
            scale, "province", paint(per, cells, owner, states),
            icon=icons[lid], emoji=emoji[lid],
        ))

    pci_rows = {}
    for r in read_xlsx(FIX / "pci" / "PCI-2025.xlsx", "PCI")[1:]:
        if not r or not isinstance(r[0], str):
            continue
        code = U.province_code(r[0])
        if code is None:
            continue
        pci_rows[code] = r
    if len(pci_rows) != 34:
        raise SystemExit(f"PCI rows: {len(pci_rows)}")
    pos = {g: k for k, (g, _vi, _en) in enumerate(GROUPS)}
    for (lid, name, desc), (key, _label) in zip(PCI_SUBS, SUBINDICES):
        per = {}
        for code, r in pci_rows.items():
            col = SUBINDICES.index((key, _label)) + 1
            v = r[col]
            per[code] = round(float(v), 2) if isinstance(v, (int, float)) else None
        lenses.append(lens_shell(
            lid, "business", name, "score, 1 to 10", "float", R["teal"], "good", PCI,
            f"{desc} PCI 2025 sub-index, sheet PCI, column {SUBINDICES.index((key, _label)) + 1}. "
            "The workbook has no overall PCI score, so none is shown. Source: VCCI, PCI 2025.",
            "There is no overall PCI score in the published workbook.",
            "linear", "province", paint(per, cells, owner, states),
            icon="i-public_admin", emoji="📋",
        ))
    group_per = {}
    for code, r in pci_rows.items():
        gid = next((g for g, vi, _en in GROUPS if U.fold(vi) == U.fold(str(r[10] or ""))), None)
        group_per[code] = pos.get(gid)
    cats = [{"id": g, "name": en, "color": PCI_COLORS[k]} for k, (g, _vi, en) in enumerate(GROUPS)]
    lenses.append(lens_shell(
        "pci_group", "business", "PCI 2025 ranking group", "", "category", [], "good", PCI,
        "The ranking group VCCI published for the province in PCI 2025 (sheet PCI, column Nhom xep hang). "
        "This is not an overall score.",
        "Groups are the publisher's, not a score computed here.",
        "linear", "province", paint(group_per, cells, owner, states),
        icon="i-public_admin", emoji="📋", categories=cats,
    ))

    by_id = {l["id"]: l for l in old["lenses"]}
    pop = by_id.get("density") or by_id["hex_pop"]
    if "typhoons" not in by_id:
        raise SystemExit("lenses.json has no typhoons lens to keep")
    lenses.append(lens_shell(
        "hex_pop", "place", "Population per km² (hex)", "people per km²", "int", pop["ramp"], "neutral",
        "vn_worldpop",
        "Residents per km² of land in the hex, 2025. WorldPop Global2 R2025A, Viet Nam, 1 km, constrained, "
        "UN-adjusted. This is a grid, not the province density in table PL 5.",
        "A hex average. It will not match the province figure in table PL 5.",
        pop["scale"], "hex", pop["values"], icon="l-density", emoji="👥",
    ))
    ty = by_id["typhoons"]
    lenses.append({**ty, "group": "environment",
                   "name": "Typhoons since 1981",
                   "short_name": "Typhoons",
                   "description": "Typhoons of 64 knots or more whose track passed within 50 km, 1981-2026. "
                                  "NOAA IBTrACS v04r01, Western Pacific list. Source: NOAA IBTrACS.",
                   "note": "Counts storms, not damage."})
    cover = world["cover"]
    cats_c = []
    for row in world["tables"]["cover"]:
        if row["id"] <= 0:
            continue
        cats_c.append({"id": row["key"], "name": row["name"], "color": row.get("color") or "#888888"})
    cover_vals = []
    for c in cells:
        cid = cover[c]
        cover_vals.append(cid - 1 if isinstance(cid, int) and cid > 0 else None)
    lenses.append(lens_shell(
        "land_cover", "place", "Land cover", "", "category", [], "neutral", "vn_geo_worldcover",
        "The largest land-cover group inside the hex, ESA WorldCover 2021 (10 m), with forest type from "
        "Copernicus where the hex is trees. Source: ESA WorldCover 2021.",
        "One class per hex, the largest share, not a mix.",
        "linear", "hex", cover_vals, icon="l-forest", emoji="🛰️", categories=cats_c,
    ))
    elev = world["elev"]
    elev_vals = [elev[c] if isinstance(elev[c], (int, float)) else None for c in cells]
    lenses.append(lens_shell(
        "terrain", "place", "Elevation", "metres", "int", R["heat"], "neutral", "vn_geo_etopo",
        "Mean elevation of the hex, metres. NOAA ETOPO 2022, 15 arc-second grid. Sea hexes are not coloured "
        "by this lens. Source: NOAA ETOPO 2022.",
        "Height of the hex, not a province average.",
        "linear", "hex", elev_vals, icon="l-forest", emoji="⛰️",
    ))

    doc = {
        "vintage": "NSO Statistical Yearbook 2025 (published 2026-07; 2025 preliminary) and PCI 2025",
        "groups": groups,
        "cells": cells,
        "lenses": lenses,
    }
    (WEB / "lenses.json").write_text(json.dumps(doc, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"lenses: {len(lenses)}")
    return tables


def patch_units():
    rows = json.loads((WEB / "states.json").read_text(encoding="utf-8"))
    for row in rows:
        if row["fips"] in CITY_NOW:
            en, vi = CITY_NOW[row["fips"]]
            row["type"] = "city"
            row["legal_basis_en"] = en
            row["legal_basis_vi"] = vi
    (WEB / "states.json").write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    # Edit the three state records in place. world.json stores names as ASCII escapes and no spaces.
    text = (WEB / "world.json").read_text(encoding="utf-8")
    for row in rows:
        if row["fips"] not in CITY_NOW:
            continue
        old = json.dumps(
            {"fips": row["fips"], "abbr": row["abbr"], "name": row["name"], "type": "province"},
            ensure_ascii=True, separators=(",", ":"))
        new = old.replace('"type":"province"', '"type":"city"')
        if old not in text:
            raise SystemExit(f"world.json state record not found: {old}")
        text = text.replace(old, new, 1)
    (WEB / "world.json").write_text(text, encoding="utf-8")
    print("units: 3 cities updated")


def _wb(path: Path):
    doc = json.loads(path.read_text(encoding="utf-8"))
    rows = [r for r in doc[1] if r.get("value") is not None]
    rows.sort(key=lambda r: r["date"])
    return [{"year": int(r["date"]), "value": r["value"]} for r in rows]


def _sipri(path: Path, sheet: str, scale: float = 1.0):
    rows = read_xlsx(path, sheet)
    header = next(r for r in rows if r and r[0] == "Country")
    vn = next(r for r in rows if r and r[0] == "Viet Nam")
    out = []
    for j, year in enumerate(header):
        if not isinstance(year, (int, float)) or isinstance(year, bool):
            continue
        raw = vn[j] if j < len(vn) else None
        value = round(float(raw) * scale, 6) if isinstance(raw, (int, float)) and not isinstance(raw, bool) else None
        out.append({"year": int(year), "value": value})
    return out


def build_defense():
    gdp = _wb(FIX / "defense" / "wb_gdp.json")
    usd = _wb(FIX / "defense" / "wb_usd.json")
    pers = _wb(FIX / "defense" / "wb_pers.json")
    share = _sipri(FIX / "defense" / "sipri.xlsx", "Share of GDP", 100)
    current = _sipri(FIX / "defense" / "sipri.xlsx", "Current US$", 1)
    doc = {
        "vintage": "World Bank WDI API and SIPRI Military Expenditure Database 1949-2025 v1.2, retrieved 2026-11-29",
        "indicators": [
            {
                "id": "mil_spend_gdp",
                "name_en": "Military expenditure",
                "name_vi": "Chi tiêu quân sự",
                "year": gdp[-1]["year"],
                "value": gdp[-1]["value"],
                "unit_en": "% of GDP",
                "unit_vi": "% GDP",
                "indicator": "MS.MIL.XPND.GD.ZS",
                "source": "wb_milex",
                "series": gdp,
            },
            {
                "id": "mil_spend_usd",
                "name_en": "Military expenditure",
                "name_vi": "Chi tiêu quân sự",
                "year": usd[-1]["year"],
                "value": usd[-1]["value"],
                "unit_en": "current US dollars",
                "unit_vi": "USD hiện hành",
                "indicator": "MS.MIL.XPND.CD",
                "source": "wb_milex",
                "series": usd,
            },
            {
                "id": "mil_personnel",
                "name_en": "Armed forces personnel",
                "name_vi": "Quân số lực lượng vũ trang",
                "year": pers[-1]["year"],
                "value": pers[-1]["value"],
                "unit_en": "people",
                "unit_vi": "người",
                "indicator": "MS.MIL.TOTL.P1",
                "source": "wb_personnel",
                "series": pers,
                "note_en": "Latest year published by the World Bank for this indicator is 2020. The source is IISS, The Military Balance, via the World Bank.",
                "note_vi": "Năm mới nhất Ngân hàng Thế giới công bố cho chỉ tiêu này là 2020. Nguồn gốc là IISS, The Military Balance, qua Ngân hàng Thế giới.",
            },
        ],
        "sipri": {
            "id": "mil_sipri",
            "name_en": "Military expenditure, SIPRI",
            "name_vi": "Chi tiêu quân sự, SIPRI",
            "source": "sipri_milex",
            "share_of_gdp_pct": share,
            "current_usd_million": current,
            "note_en": "SIPRI Military Expenditure Database, Viet Nam row, 1949-2025 v1.2. The workbook leaves 1995-2002 blank. Share of GDP is stored here as a percent (the sheet stores a fraction).",
            "note_vi": "Cơ sở dữ liệu chi tiêu quân sự SIPRI, dòng Việt Nam, bản 1949-2025 v1.2. File để trống các năm 1995-2002. Tỷ lệ GDP được ghi ở đây theo phần trăm (sheet gốc ghi phân số).",
        },
        "peacekeeping": {
            "id": "peacekeeping",
            "name_en": "UN peacekeeping personnel",
            "name_vi": "Lực lượng gìn giữ hòa bình Liên Hợp Quốc",
            "value": None,
            "source": "un_peacekeeping",
            "note_en": "No headcount is shown. The UN dataset page is a script shell, and the monthly country PDF sits behind a browser check, so this build did not read a figure. The official pages are linked in the encyclopedia.",
            "note_vi": "Không hiển thị quân số. Trang dữ liệu của Liên Hợp Quốc là một lớp script, và PDF theo tháng nằm sau bước kiểm tra trình duyệt, nên bản dựng này không đọc được một con số. Trang chính thức được dẫn trong Bách khoa.",
        },
        "white_paper": {
            "id": "white_paper_2019",
            "name_en": "Viet Nam National Defence (2019)",
            "name_vi": "Quốc phòng Việt Nam (2019)",
            "year": 2019,
            "url": "https://mod.gov.vn/en/intro/vnd/sa-en-dod-dp/sa-en-dv-mf-stqp/17493317-e8da-4830-ba9d-75d7b39df332",
            "note_en": "The 2019 defence white paper is the Ministry of National Defence's public statement of policy. This map does not quote it: the full text was not read into the build. Open the official page.",
            "note_vi": "Sách trắng quốc phòng 2019 là văn bản công khai của Bộ Quốc phòng về chính sách. Bản đồ này không trích dẫn vì toàn văn chưa được đọc vào bản dựng. Mở trang chính thức.",
        },
    }
    (WEB / "defense.json").write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print("defense: gdp", gdp[-1], "usd", usd[-1], "personnel", pers[-1])


def file_rec(path: Path, url: str) -> dict:
    return {
        "file": path.name,
        "url": url,
        "retrieved": "2026-11-29T08:00:00+00:00",
        "sha256": sha256(path),
        "bytes": path.stat().st_size,
    }


def patch_sources():
    sources = json.loads((WEB / "sources.json").read_text(encoding="utf-8"))
    for src in sources:
        if src["id"] == "vn_geo_admin":
            src["files"] = [f for f in src["files"] if "humdata.org" not in f.get("url", "")]
            src["description"] = (
                "Province outlines are geoBoundaries gbOpen Viet Nam ADM1 (63 provinces plus Con Dao), "
                "dissolved to the 34 units of 1 July 2025 with the NSO old-to-new code list. "
                "Hoang Sa is kept with Da Nang and Truong Sa with Khanh Hoa. "
                "The HDX COD-AB file returned 403 and is not a dependency."
            )
    extra = [
        {
            "id": "wb_milex",
            "title": "Military expenditure of Viet Nam",
            "publisher": "World Bank, World Development Indicators (series originated by SIPRI)",
            "homepage": "https://api.worldbank.org/v2/country/VNM/indicator/MS.MIL.XPND.GD.ZS?format=json",
            "license": "CC BY 4.0",
            "description": "National military expenditure as a share of GDP (MS.MIL.XPND.GD.ZS) and in current US dollars (MS.MIL.XPND.CD). Not a province figure.",
            "used_for": ["National defence panel"],
            "vintage": "World Bank API, latest value 2025, retrieved 2026-11-29",
            "files": [
                file_rec(FIX / "defense" / "wb_gdp.json",
                         "https://api.worldbank.org/v2/country/VNM/indicator/MS.MIL.XPND.GD.ZS?format=json&per_page=100"),
                file_rec(FIX / "defense" / "wb_usd.json",
                         "https://api.worldbank.org/v2/country/VNM/indicator/MS.MIL.XPND.CD?format=json&per_page=100"),
            ],
        },
        {
            "id": "wb_personnel",
            "title": "Armed forces personnel of Viet Nam",
            "publisher": "World Bank, World Development Indicators (series originated by IISS)",
            "homepage": "https://api.worldbank.org/v2/country/VNM/indicator/MS.MIL.TOTL.P1?format=json",
            "license": "CC BY 4.0",
            "description": "Armed forces personnel, MS.MIL.TOTL.P1. The latest published year is 2020. Not a province figure and not a ranking.",
            "used_for": ["National defence panel"],
            "vintage": "World Bank API, latest value 2020, retrieved 2026-11-29",
            "files": [
                file_rec(FIX / "defense" / "wb_pers.json",
                         "https://api.worldbank.org/v2/country/VNM/indicator/MS.MIL.TOTL.P1?format=json&per_page=100"),
            ],
        },
        {
            "id": "sipri_milex",
            "title": "SIPRI Military Expenditure Database, 1949-2025",
            "publisher": "Stockholm International Peace Research Institute (SIPRI)",
            "homepage": "https://www.sipri.org/databases/milex",
            "license": "Cite SIPRI Military Expenditure Database. No open licence is named.",
            "description": "The Viet Nam row of SIPRI-Milex-data-1949-2025 v1.2: share of GDP and current US dollars. Years 1995-2002 are blank in the file.",
            "used_for": ["National defence panel"],
            "vintage": "SIPRI Milex 1949-2025 v1.2, retrieved 2026-11-29",
            "files": [
                file_rec(FIX / "defense" / "sipri.xlsx",
                         "https://www.sipri.org/sites/default/files/SIPRI-Milex-data-1949-2025_v1.2.xlsx"),
            ],
        },
        {
            "id": "un_peacekeeping",
            "title": "United Nations peacekeeping contributions",
            "publisher": "United Nations Department of Peace Operations",
            "homepage": "https://peacekeeping.un.org/en/troop-and-police-contributors",
            "license": "United Nations. Cite UN DPO.",
            "description": "National contribution to UN peacekeeping. The dataset is DPO-UCHISTORICAL. This build does not display a headcount because the monthly country file was not readable here.",
            "used_for": ["National defence panel"],
            "vintage": "UN peacekeeping contributors page, retrieved 2026-11-29",
            "files": [
                file_rec(FIX / "defense" / "contributors.html",
                         "https://peacekeeping.un.org/en/troop-and-police-contributors"),
            ],
        },
    ]
    # Drop a previous run's copies, then append.
    drop = {s["id"] for s in extra}
    sources = [s for s in sources if s["id"] not in drop] + extra
    (WEB / "sources.json").write_text(json.dumps(sources, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("sources", len(sources))


def main():
    build_lenses()
    patch_units()
    build_defense()
    patch_sources()


if __name__ == "__main__":
    main()
