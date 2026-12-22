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

## Upload to UnitySVC

Two manual workflows (Actions tab, Run workflow) upload the services through the shared labs
workflows. Staging first: it uploads, submits and makes the services visible, and writes each
service's id back to `services/specs/**/service.json`. Production reuses those ids, and is
manual only because T6 and T7 charge real money.

| Workflow | Secrets it needs |
|---|---|
| `upload-to-staging` | `UNITYSVC_SELLER_STAGING_API_KEY`, `UNITYSVC_SELLER_STAGING_API_URL` |
| `upload-to-production` | `UNITYSVC_SELLER_PRODUCTION_API_KEY`, `UNITYSVC_SELLER_PRODUCTION_API_URL` |

`TRASH_API_KEY`, the key the gateway sends to the demo API, is set from
[`services/seller.secrets.txt`](services/seller.secrets.txt). It holds a public demo key; start
the API server with the same value, or set a GitHub secret of that name to use a private one.

Each offering is tagged `feature:demo`, so the platform's Demo group collects the services and
keeps them out of the other groups.

## Demo host

The specs point at `demo.unitysvc.dev`, run by
[`unitysvc/unitysvc-dev`](https://github.com/unitysvc/unitysvc-dev) from the images that the
`publish demo images` workflow builds from `apps/` (T4 is published separately).

## Tutorial

[Seven ways to bring your app to customers on UnitySVC](tutorials/seven-ways-trash-pickup-days/content.md)
is a draft blog post for prospective sellers about these examples. A seller uploads it as
a draft with their own seller key, submits it for review, and UnitySVC staff publish it.

```bash
usvc seller blogs validate -d tutorials/seven-ways-trash-pickup-days
```

```bash
usvc seller blogs upload -d tutorials/seven-ways-trash-pickup-days
```

Add `--submit` to the upload command to send it for review in the same step.

To upload it to production, run the **Upload Tutorial to Production** workflow from the Actions
tab. It uses the production seller key, and submits the post only if you tick `submit`.

## Make it yours

Replace `pickup_days` in your app's `schedule.py` with a lookup in your own route
data.
