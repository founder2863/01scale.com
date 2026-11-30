# Payment V2 — Epics and stories

Requirements: [`PRD.md`](PRD.md). Decisions: [`DECISIONS.md`](DECISIONS.md). Naming: `CORE-V1-E0-55`. Moved here by `CORE-V1-E0-57` (28 Nov 2026) from the services V2 epics file; content unchanged. Size, in person-days for a human team including tests, review and QA: S ≈ 3, M ≈ 8, L ≈ 15.

---

## E13 · Payments v2 (MVP2 "f")
**Goal:** saved cards, default method and history, without card data touching our servers.

### PAYMENT-V2-E13-01 · Stripe Customer per user — S
- **AC1:** A Stripe Customer is created the first time a user pays or adds a card, and its ID is stored in the Payment service against the user's ID.
- **Service:** Payment
- **API design:** No endpoints.
- **Database design:** `payment.customers` (owner_id primary key, stripe_customer_id unique, created_at). The Stripe customer lives in Payment's schema, not on Identity's user.

### PAYMENT-V2-E13-02 · Save a card — M
- **AC1:** "Add card" on `/account/payment-methods` uses a SetupIntent with Stripe Elements. The card number never reaches our servers (PCI SAQ A scope).
- **AC2:** At checkout, a "Save this card" checkbox is shown (`setup_future_usage`).
- **AC3:** Webhooks `payment_method.attached` and `detached` keep the local list in sync.
- **Service:** Payment
- **API design:**
  - `POST /api/payment/v1/payment-methods/setup-intents` (signed in) — Start saving a card (Stripe SetupIntent). → `201 {client_secret}` for Stripe Elements; the card number never reaches our servers.
  - `payment_method.attached` and `detached` arrive on `POST /api/payment/v1/webhooks/stripe` (PAYMENT-V1-E6-02).
- **Database design:** `payment.payment_methods` (id, owner_id, stripe_payment_method_id unique, brand, last4, exp_month, exp_year, is_default, created_at). No card number or CVC is ever stored.

### PAYMENT-V2-E13-03 · Manage payment methods — M
- **AC1:** I can list cards (brand, last 4, expiry), set the default and remove a card. Removal requires re-authentication (IDENTITY-V2-E8-07).
- **AC2:** An expired card is shown as expired and can't be the default.
- **Service:** Payment
- **API design:**
  - `GET /api/payment/v1/payment-methods` (signed in) — List my saved cards. → `200 {data: [{id, brand, last4, exp_month, exp_year, is_default, expired}]}`.
  - `PATCH /api/payment/v1/payment-methods/{paymentMethodId}` (signed in) — Make a card the default. Body `{is_default: true}` → `200 {payment_method}`. Errors: `409` if the card is expired.
  - `DELETE /api/payment/v1/payment-methods/{paymentMethodId}` (signed in) — Remove a saved card (needs recent re-authentication). → `204`. Errors: `403` with `code: reauthentication_required` unless the token's `reauth_at` is within 5 minutes.
- **Database design:** Partial unique index on `payment.payment_methods(owner_id)` where is_default allows one default per user.

### PAYMENT-V2-E13-04 · One-tap pay with default card — M
- **AC1:** For a batch, "Pay $X with Visa •• 4242" creates a PaymentIntent with the default card.
- **AC2:** If 3-D Secure is required, the challenge appears in the page and payment completes afterwards (tested with Stripe's 3-D Secure test cards).
- **AC3:** The amount is the number of documents × the unit price, calculated on the server, never taken from the browser.
- **Service:** Payment; composed by the DocFlow app
- **API design:**
  - `POST /api/payment/v1/payments` (service) — Charge a saved card. Called by an app's server, which sets the amount. Body `{user_id, reference, description, amount, currency, payment_method_id?}` + `Idempotency-Key` → `201 {payment, requires_action, client_secret?}`. Emits `payment.payment.succeeded|failed`.
  - `POST /api/docflow/v1/batches/{batchId}/pay` (signed in) — Pay for a batch with my default card in one tap. → `201 {payment_id, requires_action, client_secret?}`. DocFlow computes documents × unit price and calls Payment `POST /payments`.
- **Database design:** `payment.payments` (id, owner_id, app, reference, description, stripe_payment_intent_id unique, payment_method_id, amount, currency, status `requires_action|processing|succeeded|failed|refunded`, receipt_url, created_at). MVP1 `payment.orders` remain for Checkout. `docflow.batches` adds payment_id.

### PAYMENT-V2-E13-05 · Payment history — S
- **AC1:** `/account/payments` lists date, batch or document, amount, status and a Stripe receipt link, newest first, paginated.
- **AC2:** Refunded or failed payments show their status clearly.
- **Service:** Payment
- **API design:**
  - `GET /api/payment/v1/payments` (signed in) — Payment history, newest first. Query `cursor`, `limit` → `200 {data: [{id, created_at, reference, description, amount, currency, status, receipt_url}], next_cursor}`.
- **Database design:** No schema change; index `payment.payments(owner_id, created_at desc)`.

### PAYMENT-V2-E13-06 · Free plan and upgrade to paid — M
Decided by Nikhil on 17 Nov 2026 (PR #64): MVP1 limits every user to 10 requests a minute that change something and 60 reads a minute (10 a minute in total with an API key), so the demo cannot be used in batch; MVP2 adds a freemium model with paid upgrades.
As a user who has outgrown the free plan, I want to upgrade to a paid plan so I get higher limits without a new account.
- **AC1:** Every user starts on the Free plan, with the MVP1 limits (10 changes and 60 reads a minute; 10 a minute with an API key). Paid plans raise them and allow batch use. The plans and their limits are configuration, not code.
- **AC2:** `/account/plan` shows my plan, my usage against its limits, and the paid plans with their prices. Upgrading goes through Stripe Checkout in subscription mode; downgrading or cancelling takes effect at the end of the paid period.
- **AC3:** When I reach a limit, the answer says which limit and offers the upgrade, instead of only `429`.
- **AC4:** The gateway applies the limits of my plan, read from my access token, so no service needs to know about plans.
- **AC5:** A failed renewal returns me to the Free plan after Stripe's retries, and I am emailed through Delivery.
- **Service:** Payment (subscriptions), Identity (plan in the token), Gateway (limits per plan)
- **API design:**
  - `GET /api/payment/v1/plans` (public) — The plans with prices and limits. → `200 {data: [Plan]}`.
  - `GET /api/payment/v1/subscription` (signed in) — My plan, status and period end. → `200 {subscription}`.
  - `POST /api/payment/v1/subscription/checkout` (signed in, session only) — Start an upgrade. Body `{plan}` → `201 {checkout_url}`. A person always completes payment.
  - `POST /api/payment/v1/subscription/cancel` (signed in, session only) — Cancel at the end of the period. → `200 {subscription}`.
  - Payment announces `payment.subscription.changed`; Identity puts `plan` in the user's access tokens.
- **Database design:** `payment.subscriptions` (id, owner_id unique, plan, status `active|past_due|cancelled`, stripe_subscription_id unique, current_period_end, created_at). `identity.users` adds `plan`, kept in step from the event.

### PAYMENT-V2-E13-07 · Scheduled payments — M
As a user, I want to choose the date a payment is taken, for example at the end of the month for all the invoices I processed, so I don't have to pay at the moment I finish.
- **AC1:** Instead of paying now, I can choose a date up to 90 days ahead, in my own time zone, and which saved card to use (my default card unless I pick another, `PAYMENT-V2-E13-03`). I see the amount, the date and the card before I confirm.
- **AC2:** The day before, I am reminded by my notification settings (`DELIVERY-V2-E14`), with a link to change the date, the card, or cancel.
- **AC3:** On the date, Payment charges the saved card without me present (an off-session Stripe PaymentIntent). The charge happens once, whatever repeats: the schedule's ID is Stripe's idempotency key.
- **AC4:** If the bank asks for authentication (3-D Secure) or the card is declined, the payment waits as `requires_action` or `failed`, I am notified with a link to complete it or choose another card, and Payment retries a declined card once the next day. Nothing is charged twice.
- **AC5:** I can change the date or card, or cancel, until the charge starts. Downloads unlock only when the scheduled payment succeeds, as for any payment.
- **AC6:** The amount is set by the app's server when the schedule is created and cannot change afterwards; a different amount needs a new schedule. A person always sets up, changes and confirms a schedule: an agent can only propose one, through an approval (`IDENTITY-V2-E16-05`).
- **AC7:** Every schedule, change, cancellation, charge and failure is audited.
- **Service:** Payment (schedules and the daily run); DocFlow offers "Pay on a date"; Delivery sends the reminder and failure notices
- **API design:**
  - `POST /api/payment/v1/schedules` (service, delegated token) — Schedule a charge for a user. The app's server sets the amount. Body `{reference, description, amount, currency, charge_on, time_zone, payment_method_id?}` + `Idempotency-Key` → `201 {schedule}`. Errors: `422 charge_date_out_of_range` (past, or more than 90 days ahead), `409 already_paid`, `422 no_saved_card`.
  - `GET /api/payment/v1/schedules` (signed in) — My scheduled payments, soonest first. Query `status`, `cursor`, `limit` → `200 {data: [Schedule], next_cursor}`.
  - `PATCH /api/payment/v1/schedules/{scheduleId}` (signed in, session only) — Change the date or card. Body `{charge_on?, payment_method_id?}` → `200 {schedule}`. Errors: `409 schedule_started`.
  - `DELETE /api/payment/v1/schedules/{scheduleId}` (signed in, session only) — Cancel. → `200 {schedule}` with status `cancelled`. Errors: `409 schedule_started`.
  - `POST /api/docflow/v1/batches/{batchId}/schedule-payment` (signed in) — Pay for a batch on a date. Body `{charge_on, payment_method_id?}` → `201 {schedule}`. DocFlow computes the amount and calls Payment.
  - Payment announces `payment.schedule.charged`, `.failed` and `.requires_action` to the app that created the schedule (routed by reference, decision on #13).
- **Database design:** `payment.schedules` (id, owner_id, app, reference, description, amount, currency, payment_method_id, charge_on date, time_zone, status `scheduled|processing|charged|requires_action|failed|cancelled`, payment_id → payments, attempts, reminded_at, created_at, cancelled_at). A partial unique index allows one open schedule per app and reference. A daily job picks schedules due today (in their time zone) with `for update skip locked`, so two runs never charge the same schedule.
