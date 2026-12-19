# Seven ways to let your residents know trash pickup days

> **Draft.** None of the demo services is published yet, so the addresses below do not answer. The pickup schedule is fictional demo data.

You run a small town's trash service, or you are the neighbor who always knows. Enter a zip code, get the next trash and recycling days. The program that answers that fits on a page. How you offer it to people is the real decision, and it is the same decision every seller on UnitySVC makes.

So we published it seven ways. Find the one that looks like your service and copy it. All the code and specs are in [one repository](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup).

| Type | What the customer gets | Who runs the code | Demo price |
|---|---|---|---|
| T1 listing only | a link to your website | you | free, nothing goes through UnitySVC |
| T2 metered gateway | an API | you | $0.001 a request |
| T3 per-customer gateway | their own endpoint for their zip code | you | $0.001 a request |
| T4 hosted app | a private container that reminds them | UnitySVC | compute cost plus 20% |
| T5 app using their services | an alert the day before pickup | you | free |
| T6 paid app | the same alert | you | $0.01 an alert |
| T7 help in a room | a room to ask in | you | $0.01 an answer |

Where a demo charges through UnitySVC, it pays the seller 80%. The T6 and T7 charges are real money, although the schedule is not real.

## T1: list a website you already have

You have a site. You want people to find it.

The listing carries a description and links, including your homepage. There is no upstream, key or billing: customers click through to you.

[App](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t1-website) · [Spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-web)

## T2: sell an API through the gateway

You have an API and you don't want to build sign-up, keys and billing around it.

Your spec gives UnitySVC the address of your server, your key to it, and a price. Customers call the gateway with their own UnitySVC key and never see yours:

```bash
curl -H "Authorization: Bearer $UNITYSVC_API_KEY" \
  "https://api.svcpass.com/demo/trash-pickup-days?zip=78701"
```

[App](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t2-api) · [Spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-api)

## T3: give each customer their own endpoint

Residents don't want to send their zip code every time.

The server is the same as T2. The spec adds one parameter, `zip`, and puts it into the address of your server with `{{ params.zip }}`. The customer gives it once, when enrolling, and then calls their own endpoint, where `<CODE>` identifies the enrollment:

```bash
curl -H "Authorization: Bearer $UNITYSVC_API_KEY" "https://api.svcpass.com/e/<CODE>"
```

[App](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t3-enrollment) · [Spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-mine)

## T4: let UnitySVC run it for each customer

Some residents would rather be reminded than ask, and you don't want to run a server.

You publish a container image and a short Compose file. UnitySVC starts a private copy for each customer who asks, with their zip code and a key limited to what they approved: sending them notifications, and storage to remember what was already sent. The customer pays by the minute until they stop it.

[App](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t4-container) · [Spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-box)

## T5: act for your customers from your own server

One server of yours can remind everyone, using each customer's own notification channels.

The spec asks the customer to approve `notify`. When they enroll, your app lists the enrollment, takes a short-lived key that acts for that customer, sends the alert and returns the key. You never hold their email password or chat tokens.

[App](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t5-alerts) · [Spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-alerts)

## T6: charge for what your app does

The same app, now asking to approve `bill` as well, here limited to one unit at a time.

It sends the alert first and charges after, so nobody pays for an alert that was not sent. Each charge carries an idempotency key made of the enrollment and the pickup date, so a retry cannot charge twice. A customer can refuse a charge with a spending cap, so treat an accepted charge as received, not as paid.

[App](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t6-paid-alerts) · [Spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-alerts-paid)

## T7: serve people in a room

Some residents would just like to ask.

Each enrollment gets a private support room. Our demo reads new messages, replies with the dates for the zip code in the message, and charges for that answer. A message with no zip code gets help text and costs nothing. The demo replies automatically and says so. The same spec shape works when a person does the answering, which is what this type is usually for.

[App](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t7-help) · [Spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-help)

## All together: one listing that does several

You don't have to pick only one. [`trash-pickup-all`](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-all) is a single listing with a website (T1), an API (T2), alerts (T5) and a support room (T7):

- Anyone can read the website, free.
- Any UnitySVC customer can call the API at $0.001 a request, without enrolling.
- A resident who enrolls with a zip code gets free alerts and a room, at $0.01 an answered question.

The spec has two channels, one open and one that customers enroll in. That also lets other sellers build on it: a newsletter service, say, can ask its own customer to approve calls to your API and put the pickup days in each issue, with that customer paying for the calls.

The hosted container (T4) is not part of it: a container cannot yet share a listing with other channels. [App](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/trash-pickup-all)

## Which one is yours?

- You only want to be found: **T1**.
- You have an API: **T2**, or **T3** if each customer has settings.
- You have software that can run per customer: **T4**.
- You have a service that does things for people: **T5**, or **T6** to charge for it.
- You do the work yourself: **T7**.
- You offer several of these: put them in one listing, as above.

T5, T6 and T7, and any listing that uses them, are open only to trusted or partner sellers.

To start, copy the spec folder of your type, replace the schedule lookup with your own data, and check it:

```bash
usvc_seller specs validate services
```

The [seller documentation](https://unitysvc.com/docs) covers uploading and publishing.
