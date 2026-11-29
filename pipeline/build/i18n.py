"""Check of the Vietnamese catalogue (web/i18n/vi.json): every English string the page shows must have a Vietnamese entry.

Not a builder (no build()): pipeline check discovers check() and runs it after the contract checks. The keys come
from pipeline/core/i18n.py: t("...") and t.plural() calls in web/js, the DATA_TEXT fields of web/data and the visible
text of web/index.html. scripts/i18n-extract.py prints the same list with where each key is used.
"""

from __future__ import annotations

from pathlib import Path

from ..core import i18n


def _missing(web: Path, cat: dict) -> dict:
    return i18n.missing(web, cat)


def check(web_dir: Path) -> list[tuple[str, str]]:
    web = Path(web_dir).parent  # web_dir is web/data
    vi_path = web / "i18n" / "vi.json"
    en_path = web / "i18n" / "en.json"
    if not vi_path.exists():
        # A synthetic dataset (tests) has no site around it; the real site always ships the catalogues.
        return [("NOTE", "no web/i18n/vi.json next to this data folder; translation check skipped")]
    out: list[tuple[str, str]] = []
    keys = i18n.all_keys(web)
    vi = i18n.load_catalogue(vi_path)
    miss = _missing(web, vi)
    if miss:
        sample = "; ".join(f"{k!r} ({v['where'][0]})" for k, v in sorted(miss.items())[:8])
        out.append(("FAIL", f"{len(miss)} of {len(keys)} strings have no Vietnamese entry "
                            f"(scripts/i18n-extract.py lists them): {sample}"))
    else:
        out.append(("PASS", f"all {len(keys)} strings have a Vietnamese entry"))
    if not en_path.exists():
        out.append(("FAIL", "web/i18n/en.json is missing; every string needs an English entry too"))
    else:
        en = i18n.load_catalogue(en_path)
        miss_en = _missing(web, en)
        if miss_en:
            sample = "; ".join(repr(k) for k in sorted(miss_en)[:8])
            out.append(("FAIL", f"{len(miss_en)} strings have no English entry in en.json: {sample}"))
        else:
            out.append(("PASS", f"all {len(keys)} strings have an English entry"))
    probs = i18n.placeholder_problems(vi)
    if probs:
        out.append(("FAIL", f"{len(probs)} Vietnamese entries break placeholders or add HTML: {'; '.join(probs[:5])}"))
    unused = [k for k in vi if not k.startswith("_") and k not in keys]
    if unused:
        out.append(("NOTE", f"{len(unused)} catalogue entries are not used any more (e.g. {unused[0]!r})"))
    return out
