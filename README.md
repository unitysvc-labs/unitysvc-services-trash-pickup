# unitysvc-services-trash-pickup

**Seven ways to let your residents know trash pickup days.**

One small application, published on [UnitySVC](https://unitysvc.com) seven ways (T1 to T7), as examples for sellers. **The pickup schedule is fictional demo data.**

The design is in [unitysvc-services-demo#54](https://github.com/unitysvc-labs/unitysvc-services-demo/issues/54).

To follow one example, read its app folder and its spec folder. All specs are in
`services/specs`, the usual layout of a seller repository. A spec is added once
its example can run.

| Type | App | Spec | Status |
|---|---|---|---|
| T1 listing only | [`apps/t1-website`](apps/t1-website) | [`trash-pickup-web`](services/specs/unitysvc-demo/trash-pickup-web) | built, not hosted or uploaded |
| T2 metered gateway | [`apps/t2-api`](apps/t2-api) | [`trash-pickup-api`](services/specs/unitysvc-demo/trash-pickup-api) | built, not hosted or uploaded |
| T3 per-customer gateway | [`apps/t3-enrollment`](apps/t3-enrollment), identical to T2 | [`trash-pickup-mine`](services/specs/unitysvc-demo/trash-pickup-mine) | built, not hosted or uploaded |
| T4 hosted app | [`apps/t4-container`](apps/t4-container) | [`trash-pickup-box`](services/specs/unitysvc-demo/trash-pickup-box) | built, not uploaded |
| T5 alerts from your server | [`apps/t5-alerts`](apps/t5-alerts) | [`trash-pickup-alerts`](services/specs/unitysvc-demo/trash-pickup-alerts) | built, not uploaded or hosted |
| T6 paid alerts from your server | [`apps/t6-paid-alerts`](apps/t6-paid-alerts) | [`trash-pickup-alerts-paid`](services/specs/unitysvc-demo/trash-pickup-alerts-paid) | built, not uploaded or hosted |
| T7 help in a room | [`apps/t7-help`](apps/t7-help) | [`trash-pickup-help`](services/specs/unitysvc-demo/trash-pickup-help) | built, not uploaded or hosted |
| All together: T1, T2, T5 and T7 in one listing | [`apps/trash-pickup-all`](apps/trash-pickup-all) | [`trash-pickup-all`](services/specs/unitysvc-demo/trash-pickup-all) | built, not uploaded or hosted |

Each app has its own copy of `schedule.py`, so you can copy its folder alone.
A test fails if the copies differ.

## Test

```bash
(cd apps/t1-website && uv run pytest)
(cd apps/t2-api && uv run pytest)
(cd apps/t3-enrollment && uv run pytest)
(cd apps/t4-container && uv run pytest)
(cd apps/t5-alerts && uv run pytest)
(cd apps/t6-paid-alerts && uv run pytest)
(cd apps/t7-help && uv run pytest)
(cd apps/trash-pickup-all && uv run pytest)
uv run --no-project --with pytest pytest tests
usvc_seller specs validate services   # the container spec needs a recent unitysvc-sellers
```

## Tutorial

[Seven ways to let your residents know trash pickup days](tutorials/seven-ways-trash-pickup-days/content.md)
is a draft blog post about these examples. To upload it, an admin passes the post
folder itself (a new post starts as a draft); publishing it is a separate step.

```bash
usvc_admin blogs validate tutorials/seven-ways-trash-pickup-days
```

```bash
usvc_admin blogs upload -d tutorials/seven-ways-trash-pickup-days
```

## Make it yours

Replace `pickup_days` in your app's `schedule.py` with a lookup in your own route
data.
