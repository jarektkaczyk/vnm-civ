"""Build failures that are about the product, not the shape of one JSON file.

Feudal court language is rejected anywhere under web/. A missing translation in either language is rejected
by pipeline/build/i18n.py. A single file over 25 MiB, or more than 20,000 files under web/, is rejected
because that is the Workers Static Assets limit this site targets.
"""

from __future__ import annotations

import re
from pathlib import Path

# The owner's list, on decoded text so a Unicode escape cannot hide a term.
# "Đông Triều" is a place name on a power plant, and "công suất" contains the same
# letters as "Bộ Công" only by accident. Those two are not court language.
FEUDAL = re.compile(
    r"Thượng thư|(?<!Đông )(?<!đông )triều|Bộ Hộ|Bộ Lễ|Bộ Binh|Bộ Công(?! suất)|Bộ Hình|Bộ Lại|Văn Miếu|trống đồng",
    re.IGNORECASE,
)
_ESCAPE = re.compile(r"\\u([0-9a-fA-F]{4})")
MAX_FILES = 20_000
MAX_BYTES = 25 * 1024 * 1024
TEXT = {".js", ".json", ".css", ".html", ".md", ".svg", ".txt"}


def _decode(text: str) -> str:
    return _ESCAPE.sub(lambda m: chr(int(m.group(1), 16)), text)


def check(web_dir: Path) -> list[tuple[str, str]]:
    web = Path(web_dir).parent
    if not (web / "index.html").exists():
        return [("NOTE", "no site next to this data folder; product guardrails skipped")]
    out: list[tuple[str, str]] = []
    files = [p for p in web.rglob("*") if p.is_file()]
    if len(files) > MAX_FILES:
        out.append(("FAIL", f"web/ has {len(files)} files; Workers Static Assets allows {MAX_FILES}"))
    else:
        out.append(("PASS", f"web/ has {len(files)} files (limit {MAX_FILES})"))
    huge = [p for p in files if p.stat().st_size > MAX_BYTES]
    if huge:
        out.append(("FAIL", "files over 25 MiB: " + ", ".join(str(p.relative_to(web)) for p in huge[:5])))
    else:
        out.append(("PASS", "no file in web/ is over 25 MiB"))
    hits = []
    for p in files:
        if p.suffix.lower() not in TEXT:
            continue
        try:
            text = _decode(p.read_text(encoding="utf-8"))
        except (UnicodeError, OSError):
            continue
        for i, line in enumerate(text.splitlines(), 1):
            if FEUDAL.search(line):
                hits.append(f"{p.relative_to(web)}:{i}")
                break
    if hits:
        out.append(("FAIL", f"feudal court language in web/: {', '.join(hits[:8])}"))
    else:
        out.append(("PASS", "no feudal court language in web/"))
    return out
