# T3: the API, one enrollment per customer

**The server here is identical to [T2](../t2-api).** What differs is the service
spec: in T3 the customer gives their zip code once, when enrolling, and then
calls their own endpoint with nothing added. The gateway puts the zip code into
the call to this server. A test fails if the two servers differ.

Demo data: the schedule is fictional.

## Customers: enroll, then call your own endpoint

Enroll with your zip code. The enrollment gets a short code, and you call it with
your own UnitySVC API key:

```bash
curl -H "Authorization: Bearer $UNITYSVC_API_KEY" "https://api.svcpass.com/e/<CODE>"
```

Each request costs $0.001. **The service is not published yet**, so there is
nothing to enroll in. The platform provides `/e/<CODE>` for every enrollment; a
listing does not declare it.

## Sellers: run and test the server

```bash
TRASH_API_KEY=dev-only-key uv run uvicorn --factory app:app_from_env --port 8767
```

```bash
curl -H "Authorization: Bearer dev-only-key" "http://localhost:8767/api/days/78701"
```

This is the call the gateway makes: your key, and the customer's zip code in the
path. A `?zip=` added by the caller is ignored there.
The API stays closed until `TRASH_API_KEY` is set.

The spec is [`trash-pickup-mine`](../../services/specs/unitysvc-demo/trash-pickup-mine).
