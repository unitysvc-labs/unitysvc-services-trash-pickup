# T4: your own reminder container

Each customer gets a private container that alerts them, through UnitySVC
`notify`, the day before their pickup. Demo data: the schedule is fictional.

The spec is [`trash-pickup-box`](../../services/specs/unitysvc-demo/trash-pickup-box).
The container is billed by the minute while it runs, at compute cost plus 20%.

## What the platform gives the container

| Variable | From |
|---|---|
| `ZIP_CODE` | the zip code given when enrolling |
| `UNITYSVC_API_KEY` | a key for this enrollment, limited to what the customer approved |

The last alerted pickup date is kept in `/data`, which the spec saves to the
enrollment's storage so a restart does not alert twice.

## Run it yourself

```bash
docker build -t ghcr.io/unitysvc-labs/trash-pickup-t4:0.1.0 .
```

```bash
docker run --rm -p 8000:8000 -e ZIP_CODE=78701 -e UNITYSVC_API_KEY=your-key ghcr.io/unitysvc-labs/trash-pickup-t4:0.1.0
```

Open <http://localhost:8000>. With a key that may use `notify`, this sends a real
notification when a pickup is due tomorrow.

The image is not published yet, so the spec cannot be uploaded.
