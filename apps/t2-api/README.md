# T2: the API

`GET /api/days?zip=78701`, for the UnitySVC gateway to call with your key. Demo
data: the schedule is fictional.

## Customers: call it through UnitySVC

Customers call the gateway with their own UnitySVC API key. They never see your
server or your key.

```bash
curl -H "Authorization: Bearer $UNITYSVC_API_KEY" "https://api.svcpass.com/demo/trash-pickup-days?zip=78701"
```

Each request costs $0.001. **The service is not published yet**, so this address
does not answer. `demo/trash-pickup-days` is the path its listing will declare as
`${API_GATEWAY_BASE_URL}/demo/trash-pickup-days`.

## Sellers: run and test the server

```bash
TRASH_API_KEY=dev-only-key uv run uvicorn --factory app:app_from_env --port 8766
```

```bash
curl -H "Authorization: Bearer dev-only-key" "http://localhost:8766/api/days?zip=78701"
```

`dev-only-key` stands for your own key, which the gateway sends to this server.
The API stays closed until `TRASH_API_KEY` is set. A request with no `zip` answers
with usage help, so the standard connectivity test passes.
