# Seven ways to bring your app to customers on UnitySVC

> **Draft.** None of the demo services is published yet, so the addresses below do not answer. The pickup schedule is fictional demo data.

## 1. Reaching customers matters more than ever

AI has made it cheap to build software. A weekend is enough for a useful tool, and an assistant can write much of it. What has not become cheaper is the part after the code: getting the tool in front of people, letting them sign in, running it, and being paid.

There is no single best way to do that. It depends on what your application is, and each way trades something:

- **Point people at your own site.** You keep everything, and you build everything.
- **Sell access to an API.** Customers integrate easily, but you need keys, metering and billing.
- **Host a copy for each customer.** Customers get their own instance, and someone has to run them all.
- **Run an app that acts for customers.** It can do real work on their behalf, but it needs their permission to touch their accounts.
- **Serve people yourself.** The service is you, and it doesn't scale beyond your hours.

To compare them we picked one small application and published it all seven ways. It tells residents their trash and recycling pickup days: enter a zip code, get the next dates. The program fits on a page, so nothing hides the differences. All the code and specs are in [one repository](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup).

## 2. What UnitySVC does for a seller

UnitySVC aims to shorten the three things between your code and a paying customer.

**Development: don't build the plumbing.**
- *Me services* let your app use a customer's own AI, files, notifications and email, with their approval, so you don't build or pay for those.
- *Rooms* give each customer a support or conversation space with you.
- *Billing* (`service:bill`) lets your app charge a customer for a unit of work, such as a report, an alert or an hour.

**Deployment: don't run the infrastructure.**
- The *gateway* authenticates customers, routes their calls to your server and meters usage. Your upstream key never reaches them.
- *Compute Cloud* runs a private container for each customer who enrolls.

**Customer acquisition: be found and be paid.**
- The *catalog* lists what you offer so customers can find it.
- *Enrollment* and *customer grants* give each customer one place to sign up and see what your service may do for them.
- *Wallet, invoices and payouts* collect one bill from the customer and pay you your share. In the demos the seller gets 80%.

You use only what your application needs. The seven ways below differ mainly in how much of this you take on.

| | How customers use it | Who runs the code | Demo price |
|---|---|---|---|
| [T1 Listing](#t1-listing-only) | visit your website | you | free, you collect payment |
| [T2 Metered gateway](#t2-metered-gateway) | call an API with their UnitySVC key | you | $0.001 a request |
| [T3 Per-customer gateway](#t3-per-customer-gateway) | call their own configured endpoint | you | $0.001 a request |
| [T4 Hosted app](#t4-hosted-app) | open a private copy | UnitySVC | compute cost plus 20% |
| [T5 App using Me services](#t5-app-using-me-services) | get alerts from your app | you | free |
| [T6 Paid app](#t6-paid-app) | the same alerts, paid per alert | you | $0.01 an alert |
| [T7 Human service](#t7-human-service) | ask in a room | you (or a person) | $0.01 an answer |

The T6 and T7 demos charge real money, although the schedule is not real.

## 3. The seven ways

### T1 Listing only

**How customers interact.** They find your listing and click through to your website, then sign up and pay you there.

**Pros.** You change nothing. Customers find you in the catalog and you keep your own relationship and checkout.

**Cons.** UnitySVC does no delivery or billing. Conversion depends on your site.

**What UnitySVC does.** The catalog and your product links.

**To build it.** Write an offering with `details.links.homepage` and no upstream channel, no interfaces and no price. [Demo spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-web) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t1-website)

### T2 Metered gateway

**How customers interact.** They call your API through the gateway with their own UnitySVC key. They never see your server's key and need no setup with you:

```bash
curl -H "Authorization: Bearer $UNITYSVC_API_KEY" \
  "https://api.svcpass.com/demo/trash-pickup-days?zip=78701"
```

**Pros.** No sign-up, keys or billing to build. Any customer can try it in a minute, and every call is metered per customer.

**Cons.** You run the server and its capacity. It is the same for every customer, so there is no per-customer setting.

**What UnitySVC does.** The API gateway: authentication, routing, metering and billing per call.

**To build it.** Give the spec your server's address, a secret holding your key to it, and a price per request. [Demo spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-api) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t2-api)

### T3 Per-customer gateway

**How customers interact.** They enroll once and give a setting, here their zip code. Then they call their own endpoint:

```bash
curl -H "Authorization: Bearer $UNITYSVC_API_KEY" "https://api.svcpass.com/e/<CODE>"
```

**Pros.** The same server serves every customer differently, and customers don't repeat themselves in each call.

**Cons.** Customers have one more step, enrolling, before the first call.

**What UnitySVC does.** The same gateway as T2, plus enrollment: it keeps each customer's setting and sends it to your server.

**To build it.** Compared to T2, add a parameter such as `zip` to the channel and use `{{ params.zip }}` in your server's address. [Demo spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-mine) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t3-enrollment)

### T4 Hosted app

**How customers interact.** They enroll and get a private copy of your app at its own address. Ours reminds them by notification without being asked, with their zip code and a key limited to what they approved: sending them notifications, and storage to remember what was already sent.

**Pros.** You run no servers. Each customer's data and instance are separate, and a customer can stop paying by stopping the instance.

**Cons.** You package the app as a container. Customers pay for running time, so the app has to be worth keeping on.

**What UnitySVC does.** Compute Cloud starts and stops an instance for each enrollment and bills the running time, by the minute. Me services (notifications and storage here) are available to the instance.

**To build it.** Publish a container image and a short Compose file, name a size such as `nano`, and ask for the grants the app uses. [Demo spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-box) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t4-container)

### T5 App using Me services

**How customers interact.** They use your app wherever it runs, on your server or their own device, and connect it to their UnitySVC account. Ours sends a notification the day before pickup.

**Pros.** The app keeps its own delivery, so you can keep it open source and run it anywhere. It can use the customer's own AI, notification channels and files without you holding their passwords or tokens.

**Cons.** You run the server. Nothing is charged through UnitySVC.

**What UnitySVC does.** Enrollment shows the customer exactly what the app asks for, and the customer approves it. Your app then gets a short-lived key that acts for that customer, and only within what they approved. Cancelling the enrollment ends the access.

**To build it.** Register the app on UnitySVC as a service with a Me-bound channel, and list the grants it needs, here `service:notify`, in the customer access requests. [Demo spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-alerts) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t5-alerts)

### T6 Paid app

**How customers interact.** The same as T5, plus the customer approves your app billing them, with a limit. The app sends the alert first and charges after, so nobody pays for an alert that was not sent.

**Pros.** You charge for whatever unit makes sense: an alert, a report, a seat-month. The customer pays through their UnitySVC wallet, and you don't handle cards.

**Cons.** A customer can refuse a charge with a spending cap, so treat an accepted charge as received, not as paid.

**What UnitySVC does.** The wallet, the `bill` service that takes your charges, and then invoices and payouts.

**To build it.** Compared to T5, also list `service:bill` in the customer grants and set the price of one unit. Send each charge with an idempotency key, here the enrollment and the pickup date, so a retry cannot charge twice. [Demo spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-alerts-paid) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t6-paid-alerts)

### T7 Human service

**How customers interact.** Each enrollment gets a private room with you. They ask in the room, you answer, and each answer is charged. Our demo replies automatically with the dates for the zip code in the message, and says so. A message with no zip code gets help text and costs nothing.

**Pros.** It suits work that needs a person, such as consulting, tutoring or review, and still has sign-up and payment handled.

**Cons.** It scales with your hours. Customers expect a reply.

**What UnitySVC does.** Rooms for the conversation, and `bill` for the charge.

**To build it.** Compared to T6, request `resource:room` as well as `service:bill`. A person can answer instead of a program, with the same spec. [Demo spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-help) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t7-help)

## 4. Combine them, then start

You don't have to pick only one. [`trash-pickup-all`](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-all) is a single listing that offers a website (T1), an API (T2), alerts (T5) and a room (T7):

- Anyone can read the website, free.
- Any UnitySVC customer can call the API at $0.001 a request, without enrolling.
- A resident who enrolls with a zip code gets free alerts and a room, at $0.01 an answered question.

The spec has two channels, one open and one that customers enroll in. Other sellers can build on it too: a newsletter service can ask its own customer to approve calls to your API and put the pickup days in each issue, with that customer paying for the calls. The hosted container (T4) is not part of it: a container cannot yet share a listing with other channels.

**Which one is yours?**

- You only want to be found: **T1**.
- You have an API: **T2**, or **T3** if each customer has settings.
- You have software that can run per customer: **T4**.
- You have an app that does things for people: **T5**, or **T6** to charge for it.
- You do the work yourself: **T7**.

T5, T6 and T7, and any listing that uses them, are open only to trusted or partner sellers.

To start, copy the spec folder of your type, replace the schedule lookup with your own data, and check it:

```bash
usvc_seller specs validate services
```

The [seller documentation](https://unitysvc.com/docs) covers uploading and publishing.
