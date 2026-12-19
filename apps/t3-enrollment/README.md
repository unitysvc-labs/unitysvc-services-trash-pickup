# T3: the API, one enrollment per customer

**The server here is identical to [T2](../t2-api).** What differs is the service
spec: in T3 the customer gives their zip code once, when enrolling, and then
calls their own endpoint with nothing added. The gateway puts the zip code into
the call to this server. A test fails if the two servers differ.

Demo data: the schedule is fictional.

```bash
TRASH_API_KEY=dev-only-key uv run uvicorn --factory app:app_from_env --port 8767
```

```bash
curl -H "Authorization: Bearer dev-only-key" "http://localhost:8767/api/days?zip=78701"
```

The API stays closed until `TRASH_API_KEY` is set.
