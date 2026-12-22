# One app, seven ways to reach customers on UnitySVC

A city wants pickup dates on its website. A resident wants a reminder the night before. Both need the same function. Give it a ZIP code and it returns the next trash and recycling dates.

What changes is how you deliver the result. You can keep your API and let UnitySVC authenticate callers and meter requests. You can also have UnitySVC run a reminder for each resident, or use your own server to send alerts through channels residents already use.

Each example pairs [app code](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/d07836f01083452310695120cc03385e5e2002f8/apps) with a [service spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/d07836f01083452310695120cc03385e5e2002f8/services/specs/unitysvc-demo). Your code calculates the dates. The spec tells UnitySVC how customers access it, which permissions it needs and what it costs.

## Choose what your customer needs

| Customer wants | You provide | UnitySVC handles | Demo price |
|---|---|---|---|
| [A website to visit (T1)](#t1-list-a-website) | A working site | Catalog listing | Free |
| [Dates for any ZIP code (T2)](#t2-sell-api-access) | An API | Authentication, routing and metering | $0.001 per call |
| [Dates for one community (T3)](#t3-save-a-setting-at-enrollment) | The same API and a ZIP code parameter | Saved settings and a personal endpoint | $0.001 per call |
| [A private reminder (T4)](#t4-run-a-container-per-customer) | A container image and Compose file | Hosting and runtime billing | Compute cost plus 20% |
| [An alert (T5)](#t5-send-alerts-from-your-server) | A scheduled worker | Permission to use the resident’s notifications | Free |
| [A paid alert (T6)](#t6-charge-per-alert) | The worker and a billing call | Wallet billing within approved limits | $0.01 per alert |
| [An answer in a room (T7)](#t7-answer-questions-in-a-room) | A person or an automated responder | Private rooms and billing | $0.01 per answer |

**Before you start**

The schedule is fictional. Running the API locally is free. Live T6 and T7 transactions can cost real money. T5–T7 and listings that include them require a trusted or partner seller.

## Start with a website or API

### T1. List a website

If residents can already look up dates on your site, add its URL to `details.links.homepage` in the [offering](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/blob/d07836f01083452310695120cc03385e5e2002f8/services/specs/unitysvc-demo/trash-pickup-web/offering.json). Customers find you in the UnitySVC catalog and click through. You keep hosting the [site](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/d07836f01083452310695120cc03385e5e2002f8/apps/t1-website) and handling any checkout.

### T2. Sell API access

A city portal needs dates for many neighborhoods. Let it send a ZIP code with each request. Try the [API](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/d07836f01083452310695120cc03385e5e2002f8/apps/t2-api) from a checkout of this repository using [uv](https://docs.astral.sh/uv/), Python 3.11 or later and a Bash shell.

From the repository root, start the server with a temporary local key.

```bash
cd apps/t2-api
TRASH_API_KEY=dev-only-key uv run uvicorn --factory app:app_from_env --port 8766
```

In another terminal, ask for the next pickup dates.

```bash
curl -H "Authorization: Bearer dev-only-key" \
  "http://localhost:8766/api/days?zip=78701"
```

Look for `trash.next` and `recycling.next` in the JSON response. You just called the server directly.

To sell access, host the API at a reachable HTTPS address. In the [T2 offering](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/blob/d07836f01083452310695120cc03385e5e2002f8/services/specs/unitysvc-demo/trash-pickup-api/offering.json), set `base_url` to your endpoint and keep the reference to the seller secret `TRASH_API_KEY`. Generate a fresh key for deployment and configure it on both your server and UnitySVC.

The portal now calls the UnitySVC gateway with **its own UnitySVC key**. The gateway authenticates the caller, meters the request and forwards it using **your server key**. The portal never sees that key.

### T3. Save a setting at enrollment

A neighborhood association only needs one ZIP code. Let it enroll once and save that setting. The [T3 offering](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/blob/d07836f01083452310695120cc03385e5e2002f8/services/specs/unitysvc-demo/trash-pickup-mine/offering.json) declares a required five-digit `zip` and places `{{ params.zip }}` in the upstream URL.

The association calls `/e/<CODE>` with its UnitySVC key. The code identifies the enrollment. For ZIP code 78701, the gateway calls `/api/days/78701` on your server. Try that path in the local curl command above. The [same server](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/blob/d07836f01083452310695120cc03385e5e2002f8/apps/t3-enrollment/app.py) already supports both routes.

## Send reminders

### T4. Run a container per customer

Choose this when you want UnitySVC to run a private copy for each enrollment. Package the [reminder](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/d07836f01083452310695120cc03385e5e2002f8/apps/t4-container) as an image, reference it in [Compose](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/blob/d07836f01083452310695120cc03385e5e2002f8/services/specs/unitysvc-demo/trash-pickup-box/compose.yaml) and declare the size and permissions in the [offering](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/blob/d07836f01083452310695120cc03385e5e2002f8/services/specs/unitysvc-demo/trash-pickup-box/offering.json).

The resident supplies a ZIP code and approves notifications and storage. The app saves the last date it alerted them about so it can skip duplicate reminders after a restart. UnitySVC bills by the minute while the instance runs.

### T5. Send alerts from your server

Prefer one worker for all residents? Your [worker](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/blob/d07836f01083452310695120cc03385e5e2002f8/apps/t5-alerts/alerts.py) can use a resident’s own services with permission. UnitySVC calls these *Me services*. Here’s how the [alert spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/blob/d07836f01083452310695120cc03385e5e2002f8/services/specs/unitysvc-demo/trash-pickup-alerts/offering.json) and the worker fit together.

1. Request `service:notify` in the spec. The resident approves access when enrolling.
2. Check the schedule for each enrollment. When an alert is due, lease a short-lived key for that resident.
3. Send the alert through `notify` and return the key. The resident chooses the delivery channel. You never need their email or chat credentials.

### T6. Charge per alert

Add a unit price and request `service:bill` in the [paid offering](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/blob/d07836f01083452310695120cc03385e5e2002f8/services/specs/unitysvc-demo/trash-pickup-alerts-paid/offering.json). The [worker](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/blob/d07836f01083452310695120cc03385e5e2002f8/apps/t6-paid-alerts/alerts.py) sends the alert first, then bills one unit against the resident’s UnitySVC wallet.

If the billing request times out, retry just the charge. Reuse the enrollment ID and pickup date as the idempotency key so the same alert can’t be billed twice. Handle a spending-limit refusal separately. Delivering an alert doesn’t guarantee payment.

## Offer support

### T7. Answer questions in a room

Request `resource:room` and `service:bill` in the [support offering](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/blob/d07836f01083452310695120cc03385e5e2002f8/services/specs/unitysvc-demo/trash-pickup-help/offering.json). Each enrollment gets a private room. The [automated responder](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/blob/d07836f01083452310695120cc03385e5e2002f8/apps/t7-help/responder.py) charges for a pickup answer and offers free instructions if the message lacks a ZIP code. A person can use the same room to provide support or consulting.

## Put your own service online

You can combine several options in [one listing](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/d07836f01083452310695120cc03385e5e2002f8/services/specs/unitysvc-demo/trash-pickup-all). The city calls the metered API without enrolling. Residents enroll for free reminders and pay for answers in their room. A hosted container needs a separate listing.

Start with one app and its matching spec. Replace `pickup_days` with your lookup, update the provider and service names, and set your own prices and permissions. From the repository root, check the specs with the [seller CLI](https://unitysvc.com/docs).

```bash
usvc_seller specs validate services
```

Validation checks the configuration locally. For a gateway service, deploy your server first. For a hosted container, publish the image and update its digest in Compose. Then upload the spec as a draft, test the customer experience in staging and submit it for review. The [repository’s staging workflow](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/blob/d07836f01083452310695120cc03385e5e2002f8/.github/workflows/upload-to-staging.yml) submits the entire demo catalog, so use the seller CLI when you only want to upload your own example.
