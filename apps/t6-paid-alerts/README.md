# T6: paid alerts from your own server

The [T5 app](../t5-alerts) with a charge: $0.01 for each alert, taken through the
customer's `bill` service, which they approve when they enroll. **The charge is
real money**, although the schedule is fictional demo data. The spec is
[`trash-pickup-alerts-paid`](../../services/specs/unitysvc-demo/trash-pickup-alerts-paid).

Only trusted or partner sellers can publish this pattern.

## How charging works

- The alert is sent first, then charged. An alert that was not sent is not charged.
- Each charge carries an `Idempotency-Key` of `<enrollment>-<pickup date>`, so a
  retry cannot charge twice.
- A charge that fails is retried on later runs, without sending the alert again.
- A refused charge (402, 403 or 422) is logged and dropped. The customer has had
  that alert free, and keeps getting alerts.
- `202` means the charge was received, not that it was billed: a customer's
  spending cap can still refuse it. The app does not ask for `query`, so it
  does not read back what was billed.
- Charges owed by an enrollment that is then cancelled are never collected.

## Run it

| Variable | Meaning |
|---|---|
| `UNITYSVC_SELLER_API_KEY` | your seller key, to list enrollments and lease keys. Keep it on the server |
| `SERVICE_ID` | this service's id, from `service.json` after upload. Not the free service's |
| `UNITYSVC_GATEWAY_URL` | default `https://api.svcpass.com` |
| `STATE_FILE` | who was alerted and what is still to charge; keep it across restarts. Default `state.json` |
| `CHECK_SECONDS` | how often to run, default 900 |

```bash
uv run uvicorn app:app_from_env --factory --port 8772
```

Run one copy only. `GET /trash-pickup-alerts-paid/health` answers 503 when the
last run failed for anyone.

## Test it

```bash
uv run pytest
```
