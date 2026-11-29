# Deploy VNciv

Production is a Cloudflare Worker with static assets only, on `https://vnciv.orangecloud.vn`. There is no Worker script. A request that matches a file in `web/` is served as that file. Anything else is `web/404.html`.

`wrangler.jsonc` sets `routes[].custom_domain: true` for `vnciv.orangecloud.vn`. Cloudflare creates the DNS record and the certificate when the hostname does not already have a CNAME. Do not deploy this Worker onto any other name. Do not change the Worker `ganh-muu-sinh`.

This repository does not deploy. After the owner says so:

```bash
npx wrangler deploy
```

Read the API token from a file. Do not print it and do not commit it.

```bash
npx wrangler deploy
# token: $(cat /workspace/secrets/...)  — never echo the token
```

Before that deploy, run:

```bash
uv run python -m unittest discover -s tests
uv run python -m pipeline check
uv run python scripts/linkcheck.py
```

`pipeline check` fails the build when a translation is missing, when blocked court language appears under `web/`, or when `web/` exceeds 20,000 files or a single file exceeds 25 MiB.

Limits (Workers Static Assets, checked 29 November 2026): 20,000 files on the Free plan, 100,000 on Paid, 25 MiB per file.

No cron in this edition. Data is rebuilt and committed, then deployed as static files.
