# T7: help in a room

Each customer gets a private support room when they enroll. The app, on your own
server, reads new messages there, replies with the pickup dates for the zip code
in the message, and charges $0.01 for that answer. **The charge is real money**,
although the schedule is fictional demo data. The spec is
[`trash-pickup-help`](../../services/specs/unitysvc-demo/trash-pickup-help).

This responder is automated, and the listing says so. The T7 pattern usually
means a person doing the work: to do that, answer in the same room yourself and
charge for your time.

Only trusted or partner sellers can publish this pattern.

## How it behaves

- Only the customer's messages are answered: not yours, the platform's notices or
  `/` commands.
- A message with no five digit zip code gets help text and is not charged.
- The reply is posted first, then charged. Each reply and charge is keyed by the
  question's message id, so a retry does not repeat either.
- A failed charge is retried on later runs. A refused one (402, 403 or 422) is
  logged and dropped, and the customer keeps getting answers.
- Without its state file the app reads each room from the start. Replies and
  charges it already made are not repeated.

## Run it

| Variable | Meaning |
|---|---|
| `UNITYSVC_SELLER_API_KEY` | your seller key, to read and post in rooms and lease keys. Keep it on the server |
| `SERVICE_ID` | this service's id, from `service.json` after upload |
| `UNITYSVC_GATEWAY_URL` | default `https://api.svcpass.com` |
| `STATE_FILE` | how far each room was read and what is still to charge. Default `state.json` |
| `CHECK_SECONDS` | how often to look for messages, default 10 |

```bash
uv run uvicorn app:app_from_env --factory --port 8773
```

Run one copy only. `GET /trash-pickup-help/health` answers 503 when the last run
failed for anyone.

## Test it

```bash
uv run pytest
```
