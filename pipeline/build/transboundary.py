"""Generalized cross-border river courses from the pinned Natural Earth source."""

from ..core.geo import MapProjection
from ..core.store import load_interim, load_interim_payload, write_web
from .world import douglas_peucker

REQUIRES = ["vn_geo_ne", "_world"]
PRODUCES = ["transboundary-rivers.json"]

RIVERS = {"red": ("Hong", "Da"), "mekong": ("Lancang", "Mekong")}


def courses(rivers, projection):
    proj = MapProjection(**{key: projection[key] for key in ("min_x", "max_y", "margin")})
    result = {}
    for basin, names in RIVERS.items():
        traces = []
        for name in names:
            lines = [river["line"] for river in rivers if river["name_en"] == name]
            if not lines:
                raise ValueError(f"Natural Earth has no line for {name}")
            for line in lines:
                points = douglas_peucker([proj(*point[:2]) for point in line], 1.0)
                if name == "Hong":  # The source orders the Red River from its mouth to its headwaters.
                    points.reverse()
                traces.append([[round(x, 2), round(y, 2)] for x, y in points])
        result[basin] = traces
    return result


def build():
    natural_earth = load_interim_payload("vn_geo_ne")
    write_web(PRODUCES[0], {
        "source": natural_earth["vintage"],
        "courses": courses(natural_earth["data"]["rivers"], load_interim("_world")["projection"]),
    })
