# All together: one service with a website, an API, alerts and a room

One app, one listing ([`trash-pickup-all`](../../services/specs/unitysvc-demo/trash-pickup-all)).
Demo data: the schedule is fictional. **The charges are real money.**

| Part | Like | Where | Price |
|---|---|---|---|
| Website | [T1](../t1-website) | `/trash-pickup-all` | free |
| API, through the gateway | [T2](../t2-api) | `demo/trash-pickup-all` | $0.001 a request |
| Alert the day before pickup | [T5](../t5-alerts) | after enrolling | free |
| Questions in a support room | [T7](../t7-help) | after enrolling | $0.01 an answer |

The listing has two channels. `api` is open to any customer. `resident` is the one a
customer enrolls in with a zip code, approving `notify`, a room and `bill`.
There is no container (T4): one cannot yet share a listing with other channels.

Another seller's app, a newsletter for example, can use the API: it asks its
customer to approve calls to this service, and that customer pays for them.

`api.py`, `alerts.py`, `responder.py` and `schedule.py` are copies of the single
type apps, and a test fails if they differ. Only trusted or partner sellers can
publish this pattern.

## Run it

| Variable | Meaning |
|---|---|
| `TRASH_API_KEY` | your key, which the gateway sends to the API. The API stays closed without it |
| `UNITYSVC_SELLER_API_KEY` | your seller key, to list enrollments, use rooms and lease keys. Keep it on the server |
| `SERVICE_ID` | this service's id, from `service.json` after upload |
| `UNITYSVC_GATEWAY_URL` | default `https://api.svcpass.com` |
| `STATE_DIR` | what was already sent, answered and charged; keep it across restarts. Default `state` |
| `ALERT_SECONDS` | how often to check for alerts, default 900 |
| `ROOM_SECONDS` | how often to look for messages, default 10 |
| `TRASH_WEB_LIMIT` | website lookups per client per minute, default 30 |

```bash
uv run uvicorn app:app_from_env --factory --port 8774
```

Run one copy only. Behind a reverse proxy, add
`--proxy-headers --forwarded-allow-ips=<proxy address>`, or every visitor shares
one website limit. `GET /trash-pickup-all/health` answers 503 when the last run
of either worker failed for anyone.

## Test it

```bash
uv run pytest
```
