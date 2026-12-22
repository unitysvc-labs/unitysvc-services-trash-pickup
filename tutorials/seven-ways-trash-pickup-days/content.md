# Seven ways to bring your app to customers on UnitySVC

> **Draft.** None of the demo services is published yet, so the addresses below do not answer. The pickup schedule is fictional demo data.

## 1. Reaching customers matters more than ever

Customers increasingly want services made for them: a tool for one town, one trade or one routine, instead of a large product built for everyone. AI makes these small, specialized apps much easier to build, so there will be many more of them. Each is worth only a little to each customer, though, so what decides whether it lasts is everything around the code: getting in front of the right people, letting them sign in, running it, and being paid small amounts without a large cost for every customer.

There is no single best way to do that. It depends on what your application is, and each way trades something:

- **Point people at your own site.** You keep everything, and you build everything.
- **Sell access to an API.** Customers integrate easily, but you need keys, metering and billing.
- **Host a copy for each customer.** Customers get their own instance, and someone has to run them all.
- **Run an app that acts for customers.** It can do real work on their behalf, but it needs their permission to touch their accounts.
- **Serve people yourself.** The service is you, and it doesn't scale beyond your hours.

Charging is the hardest part for a small service, so keep it in mind through the rest of this post:

- **Cards are a barrier.** Many customers won't register a card with yet another small vendor.
- **Fees swallow small charges.** Card processors typically take a fixed fee per transaction plus a percentage, so a charge of a cent or two, such as a pickup alert, can't be billed one at a time.
- **So you need a bundle.** On your own you need enough services that a customer pays $10 or more a month to make the sign-up and the fees worth it. That is hard for most apps.

A shared wallet changes the arithmetic. A customer adds a card to UnitySVC once, and every service they use draws from that one prepaid balance. You can charge a cent per customer and still be profitable.

To compare them we picked one small application and published it all seven ways. Imagine a water management company that wants to tell the residents it serves their trash and recycling pickup days. The dates are not fixed: holidays, weather and route changes move them, so a printed calendar goes stale. The program takes a zip code and returns the next dates, and it fits on a page, so nothing hides the differences.

The company's customers come in three kinds: **residents** directly, an **HOA** that wants the dates in its own portal, and a **city** that wants them on its website or in its systems. Which way suits depends on who you are serving. All the code and specs are in [one repository](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup).

## 2. What UnitySVC does for a seller

UnitySVC aims to shorten the three things between your code and a paying customer.

**Development: don't build the plumbing.**
- [*Me services*](?topic=me-service) let your app use a customer's own AI, files, notifications and email, with their approval, so you don't build or pay for those.
- [*Rooms*](?topic=chat-rooms) give each customer a support or conversation space with you.
- [*Billing*](?topic=service-billing) (`service:bill`) lets your app charge a customer for a unit of work, such as a report, an alert or an hour.

**Deployment: don't run the infrastructure.**
- The [*gateway*](?topic=api-gateway) authenticates customers, routes their calls to your server and meters usage. Your upstream key never reaches them.
- [*Compute Cloud*](?topic=compute-cloud) runs a private container for each customer who enrolls.

**Customer acquisition: be found and be paid.**
- The [*catalog*](?topic=service) lists what you offer so customers can find it.
- [*Enrollment*](?topic=enrollment) and [*customer grants*](?topic=customer-grants) give each customer one place to sign up and see what your service may do for them.
- The [*wallet*](?topic=wallet), [*invoices and payouts*](?topic=invoices-payouts) collect one bill from the customer and pay you your share. The customer registers a card once, for all sellers, and small charges draw from a prepaid balance, so a one-cent charge is practical. In the demos the seller gets 80%.

You can pick and choose any of these features to fit how your app is developed and deployed. UnitySVC's [seller documentation](?topic=seller) summarizes seven typical ways to combine them, numbered T1 to T7, and this post uses the same numbers. Links like that one open the documentation beside the post, and each way below links to the topics it relies on.

Whatever the way, three questions decide it, and the rest of this post answers them for each:

- **How do you gain customers?** Who finds you, and how do they sign up?
- **How do you provide the service?** Where does your code run, and how does it reach the customer?
- **How do you charge?** What is the unit, and who collects the money?

| | Gain customers | Provide the service | Charge | Demo price |
|---|---|---|---|---|
| [T1 Listing](#t1-listing-only) | catalog, then your site | your site | you, directly | free |
| [T2 Metered gateway](#t2-metered-gateway) | HOAs, cities and their developers | your API, behind the gateway | UnitySVC, per call | $0.001 a request |
| [T3 Per-customer gateway](#t3-per-customer-gateway) | HOAs, cities and their developers, enrolled per setting | your API, configured per customer | UnitySVC, per call | $0.001 a request |
| [T4 Hosted app](#t4-hosted-app) | catalog, then enroll | UnitySVC runs your container | UnitySVC, per minute | compute plus 20% |
| [T5 App using Me services](#t5-app-using-me-services) | catalog, then enroll and approve | your server or their device | free, or you directly | free |
| [T6 Paid app](#t6-paid-app) | same as T5 | same as T5 | you, through `bill` | $0.01 an alert |
| [T7 Human service](#t7-human-service) | catalog, then enroll | you, in a room | you, through `bill` | $0.01 an answer |

The T6 and T7 demos charge real money, although the schedule is not real.

## 3. The seven ways

### T1 Listing only

You build a website with a form. Residents visit it, enter their zip code and see the schedule. UnitySVC only lists your site, so that people can find it.

**Gain customers.** Residents find the listing in the catalog and click through to your website. Nothing changes about how you sign people up.

**Provide the service.** On your own site, as before.

**Charge.** You do, with your own checkout. UnitySVC takes no part. That means every customer registers a card with you, and card fees rule out a per-alert price. You need a plan worth about $10 a month to justify it, which a trash pickup reminder is not. Use this way when you already have a product that is.

**Trade-off.** You change nothing and keep the whole relationship, but you build and run everything, and nothing is measured or billed for you.

**To build it.** Write an [external listing](?topic=external-service) with `details.links.homepage` and no upstream channel, no interfaces and no price. [Demo spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-web) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t1-website)

### T2 Metered gateway

You run an API that takes a zip code and returns the next pickup dates. UnitySVC puts its gateway in front of it, and other software, such as an HOA portal or a city website, calls it.

**Gain customers.** For this app, a resident has no reason to call an API: they want a reminder, not JSON. The customer here is an HOA or a city, or the developer who builds for them, who needs pickup days inside something else: an HOA portal that shows each household its next pickup next to the dues and the maintenance requests, or a city website or request app. You are not trying to win their residents. You are the part of their system that nobody wants to build and keep current, and a catalog full of developers is how they find you.

**Provide the service.** Run your API as it is. The gateway sits in front: it authenticates each caller with their own UnitySVC key, routes the call to your server with your key, and never shows them your key. The portal calls:

```bash
curl -H "Authorization: Bearer $UNITYSVC_API_KEY" \
  "https://api.svcpass.com/demo/trash-pickup-days?zip=78701"
```

**Charge.** Per call, metered by the gateway and billed to the caller's wallet. The HOA or city pays you for the days it shows, and decides itself whether to charge its residents, include it in dues or taxes, or absorb it.

**Trade-off.** No keys, sign-up or billing to build, and a customer can try it in a minute. You run the server and its capacity, and the service is the same for every caller.

**To build it.** Give the spec of a [metered service](?topic=metered-service) your server's address, a [secret](?topic=secret) holding your key to it, and a price per request. [Demo spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-api) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t2-api)

### T3 Per-customer gateway

The same API, but each customer sets their zip code once and gets an address of their own that returns their dates.

**Gain customers.** The same HOAs, cities and developers as T2, now with a setting of their own. An HOA portal enrolls once with its community's zip code. A city that covers ten zip codes enrolls ten times.

**Provide the service.** The same server as T2. The gateway keeps each enrollment's setting and fills it into the address of your server, so the caller never repeats it in each call:

```bash
curl -H "Authorization: Bearer $UNITYSVC_API_KEY" "https://api.svcpass.com/e/<CODE>"
```

**Charge.** Per call, as T2, but per enrollment, so each community's use is its own line.

**Trade-off.** The same server fits every customer, in the customer's terms. One more step, enrolling, comes before the first call.

**To build it.** Compared to T2, add an [enrollment](?topic=enrollment) parameter such as `zip` to the channel and use `{{ params.zip }}` in your server's address. [Demo spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-mine) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t3-enrollment)

### T4 Hosted app

You package the whole service, the schedule lookup and the reminders, as a container. UnitySVC runs a private copy of it for each customer who enrolls.

**Gain customers.** A resident, an HOA or a city finds the app in the catalog and enrolls. Each is your customer directly, with no site of yours in the way.

**Provide the service.** You provide a container with all of your business logic, and UnitySVC runs a private copy of it for each enrollment, at its own address. You keep no infrastructure for hosting the API or the app. Ours reminds the customer by notification without being asked, with their zip code and a key limited to what they approved: sending them notifications, and storage to remember what was already sent.

**Charge.** UnitySVC bills the running time by the minute, at compute cost plus your margin, and you receive your share. The customer stops paying by stopping the instance.

**Trade-off.** Unlike T2 and T3, you run no server at all, and each customer's data and instance are separate. You package the app as a container, and it has to be worth keeping on.

**To build it.** Publish a container image and a short Compose file as a [container service](?topic=container-service), name a size such as `nano`, and list the [customer grants](?topic=customer-grants) the app uses. [Demo spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-box) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t4-container)

### T5 App using Me services

You run an app that watches the schedule and notifies each resident the day before pickup, through the resident's own notification channels.

**Gain customers.** Residents find the app in the catalog and enroll. They can also run it themselves, since it can be open source.

**Provide the service.** The app runs [outside the gateway](?topic=off-gateway-app), on your server or their device and does the work itself. With the resident's approval it uses their own notification channels, so it sends the alert the day before pickup without you holding their passwords or tokens. Your app gets a short-lived key that acts for that customer, within what they approved. Cancelling the enrollment ends it.

**Charge.** Nothing through UnitySVC in the demo, so it is free. You can sell something around it, such as support, yourself.

**Trade-off.** You keep full control of delivery, and open source is fine. You run the server, and there is no income from the platform.

**To build it.** Register the app on UnitySVC as a service with a [Me-bound channel](?topic=me-bound-service), and list the [customer grants](?topic=customer-grants) it needs, here `service:notify`, in the customer access requests. [Demo spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-alerts) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t5-alerts)

### T6 Paid app

The T5 app, now charging a cent for each alert it sends.

**Gain customers.** The same as T5, plus the resident approves your app billing them, with a limit, when they enroll. The price and the limit are visible before they agree.

**Provide the service.** The same app. It sends the alert first and charges after, so nobody pays for an alert that was not sent.

**Charge.** Per unit, here an alert, through [`bill`](?topic=service-billing), from the customer's UnitySVC [wallet](?topic=wallet). You don't handle cards, and a charge of a cent works because the customer's wallet is shared across every service they use. UnitySVC invoices and pays you your share.

**Trade-off.** You charge for whatever unit makes sense: an alert, a report, a seat-month. A customer can refuse a charge with a spending cap, so treat an accepted charge as received, not as paid.

**To build it.** Compared to T5, register the app and yourself as a seller with a listing price, and list `service:bill` in the [customer grants](?topic=customer-grants). Send each charge with an idempotency key, here the enrollment and the pickup date, so a retry cannot charge twice. [Demo spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-alerts-paid) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t6-paid-alerts)

### T7 Human service

Each resident gets a private room to ask about pickup. A person answers there, or, in our demo, a program.

**Gain customers.** Residents find the service in the catalog and enroll. Each enrollment gets a private [room](?topic=chat-rooms) with you, and the enrollment is the relationship.

**Provide the service.** They ask in the room and you answer. Our demo replies automatically with the dates for the zip code in the message, and says so. A message with no zip code gets help text and costs nothing. A person can answer instead of a program, with the same spec, which is what this type is for: consulting, tutoring, review.

**Charge.** Per answer, through `bill`, as in T6. Hours or deliverables work the same way.

**Trade-off.** It suits work that needs a person, with sign-up and payment handled. It scales with your hours, and customers expect a reply.

**To build it.** Compared to T6, request `resource:room` as well as `service:bill`. [Demo spec](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-help) · [app](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/apps/t7-help)

## 4. Combine them, then start

You don't have to pick only one. [`trash-pickup-all`](https://github.com/unitysvc-labs/unitysvc-services-trash-pickup/tree/main/services/specs/unitysvc-demo/trash-pickup-all) is a single listing that offers a website (T1), an API (T2), alerts (T5) and a room (T7):

- Anyone can read the website, free.
- Any UnitySVC customer can call the API at $0.001 a request, without enrolling.
- A resident who enrolls with a zip code gets free alerts and a room, at $0.01 an answered question.

The spec has two channels, one open and one that customers enroll in. Other sellers can build on it too: a newsletter service can ask its own customer to approve calls to your API and put the pickup days in each issue, with that customer paying for the calls. The hosted container (T4) is not part of it: a container cannot yet share a listing with other channels.

**Which one is yours?**

- You only want to be found: **T1**.
- You have an API: **T2**, or **T3** if each customer has settings.
- You have software that can run per customer and you don't want to keep servers for it: **T4**.
- You have an app that does things for people: **T5**, or **T6** to charge for it.
- You do the work yourself: **T7**.

T5, T6 and T7, and any listing that uses them, are open only to trusted or partner sellers.

To start, copy the spec folder of your type, replace the schedule lookup with your own data, and check it:

```bash
usvc_seller specs validate services
```

The [seller documentation](?topic=seller) covers uploading and publishing, and describes T1 to T7 in full.
