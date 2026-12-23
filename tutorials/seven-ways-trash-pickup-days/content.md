# Seven ways to bring your app to customers on UnitySVC

> **Try it.** Every way below is a live demo service: each section links its service page. The spec files and the apps are in the [source repository](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup). The pickup schedule is fictional demo data.

Customers increasingly want small services made for them: a tool for one town, one trade or one routine. AI makes such apps much easier to build. The hard part is everything around the code: being found, letting people sign up, running it and getting paid.

Our example: you are **WM**, a waste management company, and you want to tell people when their trash and recycling are picked up. Holidays, weather and route changes move the dates, so a printed calendar goes stale. Your program takes a zip code and returns the next dates. Your customers are **residents**, an **HOA** that wants the dates in its own portal, and a **city** that wants them on its website.

## Why charging is the hard part

![On your own, card sign-ups and fixed fees make a one-cent charge lose money. With UnitySVC, each customer has one prepaid wallet for every seller, you collect from all of them, and a one-cent charge works.](images/money.svg)

A pickup alert is worth about a cent. On your own, few residents will register a card for it, and the fixed fee on each card payment is far more than the cent. You would have to bundle enough services to charge $10 or more a month, which is hard. A UnitySVC [wallet](?topic=wallet) is set up once and shared by every seller, so **you can charge a customer one cent and still be profitable**.

## Pick a way

UnitySVC handles the parts around your code: a [catalog](?topic=service) to be found in, [enrollment](?topic=enrollment) to sign up, a [gateway](?topic=api-gateway) or [hosting](?topic=compute-cloud) to deliver, and [billing](?topic=service-billing) and [payouts](?topic=invoices-payouts) to be paid. Use whichever you need. The [seller documentation](?topic=seller) sums up seven typical combinations, T1 to T7.

| Your customer wants | Way | You provide | Demo price |
|---|---|---|---|
| A website to visit | [T1 Listing](#t1-listing-only) | your site | free |
| Dates for any zip code | [T2 Metered gateway](#t2-metered-gateway) | an API | $0.001 a request |
| Dates for their own community | [T3 Per-customer gateway](#t3-per-customer-gateway) | the same API | $0.001 a request |
| Private reminders | [T4 Hosted app](#t4-hosted-app) | a container | $3.60 a month if nonstop |
| An alert | [T5 App using Me services](#t5-app-using-me-services) | a scheduled worker | free |
| A paid alert | [T6 Paid app](#t6-paid-app) | the worker and a billing call | $0.01 an alert |
| An answer to a question | [T7 Human service](#t7-human-service) | a person, or a program | $0.01 an answer |

In each cartoon, dark arrows are the service and copper arrows are money. The demo seller receives 80% of what UnitySVC collects. The T6 and T7 demos charge real money, although the schedule is not real.

### T1 Listing only

You have a website where residents enter a zip code and see the schedule. UnitySVC only lists it.

![A resident finds WM in the UnitySVC catalog, visits WM's website and pays WM directly.](images/t1.svg)

- **Gain customers:** residents find your listing and click through.
- **Provide the service:** on your own site, as before.
- **Charge:** your own checkout, with the card and fee problem above. Use this when you already sell something worth a monthly plan.

**See it:** [service page](/services/unitysvc-demo/trash-pickup-web) · [demo website](https://demo.unitysvc.dev/trash-pickup-days)

**To build it:** an [external listing](?topic=external-service) with a link to your site. [Spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-web) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t1-website)

### T2 Metered gateway

You run an API that takes a zip code and returns the next dates. Other software calls it through UnitySVC's gateway.

![An HOA portal and a city website call WM's API through the UnitySVC gateway, which meters each call and pays WM.](images/t2.svg)

- **Gain customers:** HOAs, cities and their developers, who want pickup days inside their own system. A resident has no use for an API.
- **Provide the service:** run your API as it is. Callers use their own UnitySVC key and never see yours.
- **Charge:** per call, from the caller's wallet. The HOA or city decides whether residents pay anything.

```bash
curl -H "Authorization: Bearer $UNITYSVC_API_KEY" \
  "https://api.svcpass.com/demo/trash-pickup-days?zip=78701"
```

**See it:** [service page](/services/unitysvc-demo/trash-pickup-api)

**To build it:** a [metered service](?topic=metered-service) with your server's address, a [secret](?topic=secret) holding your key, and a price per request. [Spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-api) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t2-api)

### T3 Per-customer gateway

The same API, but each customer sets a zip code once and gets an address of its own.

![The HOA and the city each enroll once with a zip code and get their own address. The gateway adds the zip code when calling WM.](images/t3.svg)

- **Gain customers:** the same HOAs and cities as T2, enrolling once per community.
- **Provide the service:** the same server. The gateway remembers each enrollment's zip code and adds it to every call.
- **Charge:** per call, with each community on its own line.

```bash
curl -H "Authorization: Bearer $UNITYSVC_API_KEY" "https://api.svcpass.com/e/<CODE>"
```

**See it:** [service page](/services/unitysvc-demo/trash-pickup-mine)

**To build it:** add a `zip` [enrollment](?topic=enrollment) parameter to T2 and use `{{ params.zip }}` in your server's address. [Spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-mine) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t3-enrollment)

### T4 Hosted app

You package the lookup and the reminders as a container. UnitySVC runs a private copy for each customer who enrolls.

![WM supplies a container image. UnitySVC runs a private copy for each resident or HOA, bills by the minute and pays WM its share.](images/t4.svg)

- **Gain customers:** residents or HOAs find the app in the catalog and enroll.
- **Provide the service:** your container holds all the business logic. You keep no servers to host it.
- **Charge:** by the minute while the copy runs, at compute cost plus your margin.

**See it:** [service page](/services/unitysvc-demo/trash-pickup-box)

**To build it:** a [container service](?topic=container-service) with an image, a short Compose file, a size and the [customer grants](?topic=customer-grants) the app uses. [Spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-box) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t4-container)

### T5 App using Me services

You run a worker that watches the schedule and alerts each resident the day before pickup.

![WM's worker sends an alert through the resident's own notification channels, with their approval. Nothing is charged.](images/t5.svg)

- **Gain customers:** residents enroll and approve notifications.
- **Provide the service:** on your server, using the resident's own channels through [Me services](?topic=me-service). You never hold their passwords.
- **Charge:** nothing in this demo. The app can be open source, and residents can run it themselves.

**See it:** [service page](/services/unitysvc-demo/trash-pickup-alerts)

**To build it:** a [Me-bound channel](?topic=me-bound-service) that requests `service:notify`. [Spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-alerts) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t5-alerts)

### T6 Paid app

The T5 app, now charging a cent for each alert.

![As in T5, and one cent per alert comes from the resident's UnitySVC wallet. WM receives its share.](images/t6.svg)

- **Gain customers:** as T5. Residents see the price and set a spending limit before they approve.
- **Provide the service:** the same worker. It sends first and charges after.
- **Charge:** one cent from the resident's wallet. You handle no cards.

**See it:** [service page](/services/unitysvc-demo/trash-pickup-alerts-paid)

**To build it:** add a price and `service:bill`, and send each charge with an idempotency key so a retry cannot charge twice. A charge over the resident's limit is refused. [Spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-alerts-paid) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t6-paid-alerts)

### T7 Human service

Each resident gets a private room to ask about pickup.

![A resident asks in a private room, WM answers, and one cent per answer is billed to the resident's wallet.](images/t7.svg)

- **Gain customers:** residents find the service and enroll.
- **Provide the service:** you answer in the [room](?topic=chat-rooms). Our demo answers with a program, and a person can do the same for consulting, tutoring or review.
- **Charge:** per answer, as in T6. Hours or deliverables work too.

**See it:** [service page](/services/unitysvc-demo/trash-pickup-help)

**To build it:** request `resource:room` as well as `service:bill`. [Spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-help) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t7-help)

## Combine them, then start

[One listing](/services/unitysvc-demo/trash-pickup-all) can offer the website (T1), the API (T2), free alerts (T5) and the room (T7) together. A hosted container (T4) needs a listing of its own. See the combined [demo website](https://demo.unitysvc.dev/trash-pickup-all), [spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-all) and [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/trash-pickup-all). T5 to T7, and any listing that uses them, are open only to trusted or partner sellers.

To start, copy the spec folder closest to your app from the [repository](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup), replace the schedule lookup with your own, and check it:

```bash
usvc seller specs validate services
```

The [seller documentation](?topic=seller) covers uploading and publishing.

If you have any questions about listing a service or using any UnitySVC feature, join the discussion on our [Discord server](/support#discord). For a private discussion, sign in, or register as a seller, and share your thoughts with us in your account's [help desk room](/support#helpdesk). The [support page](/support) has the details.
