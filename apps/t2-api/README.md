# T2: the API

`GET /api/days?zip=78701`, for the UnitySVC gateway to call with your key. T3 uses
the same server. Demo data: the schedule is fictional.

```bash
TRASH_API_KEY=dev-only-key uv run uvicorn --factory app:app_from_env --port 8766
```

```bash
curl -H "Authorization: Bearer dev-only-key" "http://localhost:8766/api/days?zip=78701"
```

The API stays closed until `TRASH_API_KEY` is set.
