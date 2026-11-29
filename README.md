# VNciv

**Fork of [vnm-civ](https://github.com/jarektkaczyk/vnm-civ) (MIT), itself derived from [usaciv](https://karpathy.ai/usaciv/) by Andrej Karpathy (MIT).**

The code stays MIT. See [LICENSE](LICENSE). What this map changes, in Vietnamese and English, is [web/CHANGES-FROM-UPSTREAM.md](web/CHANGES-FROM-UPSTREAM.md).

**Live map (after deploy):** [https://vnciv.orangecloud.vn](https://vnciv.orangecloud.vn) · [English](https://vnciv.orangecloud.vn/en/)

VNciv is a visualizer, not a game. It draws today's Vietnam as a hex map: 34 provinces and centrally run cities, public statistics with a citation on every figure, and a national defence panel that does not colour the provinces. Vietnamese is the default. English is at `/en/`.

## What is on the map

- **34 units** in their current names. Đồng Nai, Quảng Ninh and Bắc Ninh are centrally run cities under the 2026 resolutions. Hoàng Sa is shown with Đà Nẵng and Trường Sa with Khánh Hòa. There is no 63-province view.
- **Lenses** from the NSO Statistical Yearbook 2025 appendix (34 provinces), PCI 2025 sub-indices and ranking groups (no overall score), and hex layers for WorldPop, land cover, elevation and typhoons.
- **Twelve advisors** with modern roles, including a national defence panel (spending, personnel, the SIPRI series, the 2019 white paper link).
- **Encyclopedia** with the publisher, table, URL and SHA-256 of each source file.

## Run it

You need [uv](https://docs.astral.sh/uv/) (Python 3.11+). Nothing else.

```bash
uv run python -m pipeline serve --port 5975
```

Open http://127.0.0.1:5975/ (Vietnamese) and http://127.0.0.1:5975/en/ (English). The built data in `web/data/` is included.

```bash
uv run python -m unittest discover -s tests
uv run python -m pipeline check
uv run python scripts/linkcheck.py
```

`pipeline check` fails if a string is missing in either language, if court language from the blocked list appears under `web/`, or if a file exceeds the Workers Static Assets limits.

Deploy notes are in [docs/DEPLOY.md](docs/DEPLOY.md). This repository does not deploy by itself.

## Credits

- [vnm-civ](https://github.com/jarektkaczyk/vnm-civ) by Jarek Tkaczyk (MIT), via pol-civ.
- [usaciv](https://karpathy.ai/usaciv/) by Andrej Karpathy (MIT).

The licence covers the code. The data belong to their publishers. OpenStreetMap data is © OpenStreetMap contributors, ODbL.
