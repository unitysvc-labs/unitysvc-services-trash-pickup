# T1: the website

A page where anyone enters a zip code and reads the pickup days. UnitySVC only
lists it. Demo data: the schedule is fictional.

```bash
uv run uvicorn --factory app:app_from_env --port 8765
```

Open <http://localhost:8765/trash-pickup-days>.

`TRASH_WEB_LIMIT` is the number of lookups per client per minute (default 30). It
is counted per process and per connecting address. Behind a reverse proxy, run
uvicorn with `--proxy-headers --forwarded-allow-ips=<proxy address>`, or every
visitor shares one limit.
