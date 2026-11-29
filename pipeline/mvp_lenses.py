"""The MVP province lenses: published NSO appendix figures and PCI 2025 sub-indices.

Values are the yearbook's own numbers (2025 preliminary where the table says so). A ratio is computed only when
lens_sources.csv names the formula. Nothing here is filled in by hand.
"""

from __future__ import annotations

from .sources.yearbook_text import last

# id, group, English name, unit, table, column index, format, higher_is, ramp, scale hint
# column index -1 is the last printed column (the 2025 figure on a year table).
SPECS = [
    ("pop_density", "people", "Population density", "persons/km²", 5, 2, "float", "neutral", "teal", "log"),
    ("urban_share", "people", "Urban population share", "%", 9, -1, "float", "neutral", "built", "linear"),
    ("pop_growth", "people", "Population growth rate", "%", 19, -1, "float", "neutral", "teal", "linear"),
    ("tfr", "people", "Total fertility rate", "children per woman", 16, -1, "float", "neutral", "rose", "linear"),
    ("life_exp", "people", "Life expectancy at birth", "years", 24, -1, "float", "good", "mako", "linear"),
    ("net_migration", "people", "Net migration rate", "per 1,000 residents", 22, -1, "float", "neutral", "div", "linear"),
    ("grdp_pc", "prosperity", "GRDP per capita", "million VND", 43, -1, "float", "good", "gold", "linear"),
    ("income_pc", "prosperity", "Monthly income per capita", "thousand VND", 158, 0, "float", "good", "gold", "linear"),
    ("poverty", "prosperity", "Multidimensional poverty rate", "%", 173, -1, "float", "bad", "rust", "linear"),
    ("hdi", "prosperity", "Human Development Index", "index", 164, -1, "float", "good", "mako", "linear"),
    ("unemployment", "prosperity", "Unemployment rate", "%", 38, -1, "float", "bad", "rust", "linear"),
    ("trained_labour", "prosperity", "Trained workers with a certificate", "%", 34, -1, "float", "good", "violet", "linear"),
    ("labour_productivity", "prosperity", "Labour productivity", "million VND per worker", 35, -1, "float", "good", "gold", "log"),
    ("fdi_capital", "enterprise", "FDI registered capital, projects in effect", "million USD", 48, 1, "float", "neutral", "gold", "log"),
    ("firms_per_1000", "enterprise", "Active enterprises per 1,000 people", "enterprises per 1,000 people", 53, -1, "float", "good", "violet", "log"),
    ("rice", "environment", "Rice production", "thousand tonnes", 79, -1, "float", "neutral", "farm", "log"),
    ("fishery", "environment", "Fishery production", "tonnes", 117, -1, "float", "neutral", "sea", "log"),
    ("forest_cover", "environment", "Forest coverage", "%", 110, 3, "float", "neutral", "forest", "linear"),
    ("pupils_per_teacher", "living", "Pupils per teacher, general education", "pupils per teacher", 147, 0, "float", "bad", "violet", "linear"),
    ("doctors_per_10k", "living", "Public-sector doctors per 10,000 people", "doctors per 10,000 people", 149, 0, "float", "good", "teal", "linear"),
    ("health_insurance", "living", "Health insurance coverage", "%", 45, -1, "float", "good", "teal", "linear"),
    ("clean_water", "living", "Households using hygienic water", "%", 175, -1, "float", "good", "blue", "linear"),
    ("heritage", "culture", "National-level cultural heritages", "heritages", 155, 0, "float", "neutral", "dusk", "log"),
    ("tour_revenue", "culture", "Travel agency revenue", "billion VND", 127, -1, "float", "neutral", "olive", "log"),
    ("internet", "living", "Internet users", "%", 186, -1, "float", "neutral", "violet", "linear"),
]

# Tables whose 2025 column (or the named column) adds across provinces to the national row.
ADDITIVE = {
    6: -1,    # average population, thousand persons
    53: -1,   # active enterprises
    79: -1,   # rice, thousand tonnes
    117: -1,  # fishery, tonnes
    149: 0,   # public-sector doctors
    155: 0,  # national heritages
}

PCI_SUBS = [
    ("pci_entry", "PCI market entry", "Score for how easy it is to register and start a firm."),
    ("pci_land", "PCI access to land", "Score for access to land."),
    ("pci_transparency", "PCI transparency", "Score for access to plans and documents."),
    ("pci_compliance", "PCI administrative compliance cost", "Score for the cost of following administrative rules."),
    ("pci_informal", "PCI informal charges", "Score for how rarely firms pay informal charges. Higher means fewer charges."),
    ("pci_competition", "PCI equal competition", "Score for equal treatment of firms."),
    ("pci_support", "PCI business support", "Score for business support and labour training."),
    ("pci_legal", "PCI legal institutions", "Score for legal institutions."),
    ("pci_proactive", "PCI proactive government", "Score for how actively the province solves problems for firms."),
]

NOTES = {
    "pop_density": "Table PL 5, Statistical Yearbook 2025. Persons per km². 2025 is preliminary. Area is at 31 December 2024.",
    "urban_share": "Tables PL 9 and PL 6. Urban residents as a share of the average population, percent. 2025 is preliminary.",
    "pop_growth": "Table PL 19. Population growth rate, percent. 2025 is preliminary.",
    "tfr": "Table PL 16. Children per woman. 2025 is preliminary.",
    "life_exp": "Table PL 24. Years. 2025 is preliminary.",
    "net_migration": "Table PL 22. In-migrants minus out-migrants per 1,000 residents. 2025 is preliminary.",
    "grdp_pc": "Table PL 43. Million VND, current prices. 2025 is an estimate.",
    "income_pc": "Table PL 158, total column. Thousand VND per person per month, 2025.",
    "poverty": "Table PL 173. Share of households below the multidimensional poverty line, percent. 2025 is preliminary.",
    "hdi": "Table PL 164. Human Development Index. 2025 is preliminary.",
    "unemployment": "Table PL 38. Percent of the labour force at working age. 2025 is preliminary.",
    "trained_labour": "Table PL 34. Percent of the labour force aged 15 and over with a degree or certificate. 2025 is preliminary.",
    "labour_productivity": "Table PL 35. Million VND per worker, current prices. 2025 is preliminary.",
    "fdi_capital": "Table PL 48, registered capital column. Million USD of projects still in effect on 31 December 2025.",
    "firms_per_1000": "Table PL 53 divided by table PL 6. Active enterprises per 1,000 residents. 2025 is preliminary.",
    "rice": "Table PL 79. Thousand tonnes of paddy. 2025 is preliminary.",
    "fishery": "Table PL 117. Tonnes, caught and farmed. 2025 is preliminary.",
    "forest_cover": "Table PL 110, coverage column. Percent of the province on 31 December 2025.",
    "pupils_per_teacher": "Table PL 147, general education. Pupils per teacher on 30 September 2025.",
    "doctors_per_10k": "Table PL 149 divided by table PL 6. Public-sector doctors per 10,000 residents. 2025 is preliminary.",
    "health_insurance": "Table PL 45. Percent of people covered by health insurance. 2025 is preliminary.",
    "clean_water": "Table PL 175. Percent of households using a hygienic water source. 2025 is preliminary.",
    "heritage": "Table PL 155. Count of national-level cultural heritages. 2025 is preliminary.",
    "tour_revenue": "Table PL 127. Billion VND of travel-agency turnover. 2025 is preliminary.",
    "internet": "Table PL 186. Percent of people who used the internet. 2025 is preliminary.",
}


def _round(v: float | None) -> float | None:
    if v is None:
        return None
    return round(float(v), 4)


def province_values(tables: dict[int, dict]) -> dict[str, dict[str, float | None]]:
    """{lens id: {province code: value}} for the 25 yearbook lenses."""
    pop = tables[6]
    out: dict[str, dict[str, float | None]] = {}
    for lid, _g, _n, _u, table, col, *_rest in SPECS:
        block = tables[table]
        codes = block["provinces"]
        vals = {}
        for code, row in codes.items():
            raw = last(row, col)
            # Table PL 110 prints a blank where natural forest is zero. The coverage rate stays the
            # rightmost number, so a 3-figure row is total, planted, coverage — not a missing rate.
            if lid == "forest_cover" and raw is None and row and len(row) >= 3:
                raw = row[-1]
            if lid == "urban_share":
                p = last(pop["provinces"].get(code), -1)
                raw = None if raw is None or not p else raw / p * 100
            elif lid == "firms_per_1000":
                p = last(pop["provinces"].get(code), -1)
                raw = None if raw is None or not p else raw / p
            elif lid == "doctors_per_10k":
                p = last(pop["provinces"].get(code), -1)
                raw = None if raw is None or not p else raw / p * 10
            vals[code] = _round(raw)
        out[lid] = vals
    return out


def national_value(tables: dict[int, dict], table: int, col: int) -> float | None:
    return last(tables[table]["national"], col)
