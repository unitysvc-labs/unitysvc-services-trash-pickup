# T5: alerts from your own server

The app runs on your server and uses the customer's `notify` service, which they
approve when they enroll. It charges nothing. The schedule is fictional demo data.

Each run lists the active enrollments, and for each customer whose pickup is
tomorrow (after 9:00 America/Chicago) leases a key that acts for them, sends one
alert, and returns the key. The spec is
[`trash-pickup-alerts`](../../services/specs/unitysvc-demo/trash-pickup-alerts).

Only trusted or partner sellers can publish this pattern.

## Run it

| Variable | Meaning |
|---|---|
| `UNITYSVC_SELLER_API_KEY` | your seller key, to list enrollments and lease keys. Keep it on the server |
| `SERVICE_ID` | this service's id, from `service.json` after upload |
| `UNITYSVC_GATEWAY_URL` | default `https://api.svcpass.com` |
| `STATE_FILE` | who was already alerted; keep it across restarts. Default `state.json` |
| `CHECK_SECONDS` | how often to run, default 900 |

```bash
uv run uvicorn app:app_from_env --factory --port 8771
```

Run one copy only: two would both send the alert. `GET /trash-pickup-alerts/health`
answers 503 when the last run failed for anyone.

## Test it

```bash
uv run pytest
```
