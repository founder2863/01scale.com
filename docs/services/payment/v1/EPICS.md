# Payment V1 — Epics and stories

Requirements: [`PRD.md`](PRD.md). Decisions: [`DECISIONS.md`](DECISIONS.md). Naming: `CORE-V1-E0-55`. Moved here by `CORE-V1-E0-57` (28 Nov 2026) from the services V1 epics file; content unchanged. Size, in person-days for a human team including tests, review and QA: S ≈ 3, M ≈ 8, L ≈ 15.

---

## E6 · Payment (MVP1 "f")
**Goal:** a reliable, secure one-time payment per document.

### PAYMENT-V1-E6-01 · Checkout session — M
- **AC1:** "Pay $5.00" creates a Stripe Checkout session in test mode with `metadata.order_id`, and success/cancel URLs back to the app.
- **AC2:** An `orders` row is created with status `pending`. Clicking twice reuses the open session instead of creating a duplicate order.
- **AC3:** A banner says "Test mode — use card 4242 4242 4242 4242, any future date, any CVC".
- **Service:** Payment; composed by the DocFlow app
- **API design:**
  - `POST /api/payment/v1/orders` (service) — Create an order and a Stripe Checkout session. Called by an app's server with a delegated token for the user who pays, never by the browser (decision on #24). Body `{reference, description, amount, currency, success_url, cancel_url}` → `201 {order, checkout_url}`; `200` with the open order for the same `reference`. Emits `payment.order.paid|expired|failed`.
  - `POST /api/docflow/v1/documents/{documentId}/checkout` (signed in) — Start payment for a document. → `201 {order_id, checkout_url}`. DocFlow sets the price and calls Payment `POST /orders`. Errors: `409` if already paid or not reviewed.
- **Database design:** `payment.orders` (id, owner_id null, app, reference, description, stripe_session_id unique, amount, currency, status `pending|paid|expired|failed`, paid_at, created_at). Partial unique index on `(app, reference)` where status = `pending` prevents duplicate open orders. DocFlow stores the returned ID in `docflow.documents.order_id`.

### PAYMENT-V1-E6-02 · Webhook — M
- **AC1:** `POST /api/payment/v1/webhooks/stripe` verifies the Stripe signature and rejects invalid ones with 400.
- **AC2:** On `checkout.session.completed`, the order becomes `paid`, and `order.paid` is audited.
- **AC3:** The handler is idempotent: an event ID already processed returns 200 without changing anything again.
- **AC4:** Also handles `checkout.session.expired` (order becomes `expired`) and async payment failure (order becomes `failed`).
- **Service:** Payment
- **API design:**
  - `POST /api/payment/v1/webhooks/stripe` (service) — Stripe webhook: marks orders paid, expired or failed. Verifies `Stripe-Signature` → `200`. Already-processed event IDs return `200` with no change. Errors: `400 invalid_stripe_signature`.
- **Database design:** `payment.stripe_events` (event_id primary key, type, processed_at) gives idempotency: insert first, skip if it already exists.

### PAYMENT-V1-E6-03 · Payment page and states — S
- **AC1:** `/documents/{id}/pay` shows an order summary: document name, number of fields, price.
- **AC2:** Cancel returns here with "Payment cancelled — you haven't been charged" and a retry button.
- **AC3:** A document that's already paid skips straight to success (E7).
- **Service:** Payment (UI component), used by the DocFlow app
- **API design:**
  - `GET /api/payment/v1/orders` (signed in) — List my orders. Query `reference`, `status`, `cursor` → `200 {data: [Order], next_cursor}`.
  - `GET /api/payment/v1/orders/{orderId}` (signed in) — Get one order, for payment and success pages to poll. → `200 {order: {id, reference, description, amount, currency, status: pending|paid|expired|failed}}`.
  - The page also calls DocFlow `POST …/checkout` (PAYMENT-V1-E6-01).
- **Database design:** No schema change.

### PAYMENT-V1-E6-04 · Refunds — S
**Status: pending.** Decided on PR #67: refunds are not in the first version of Payment; this story adds them.
As the owner, I want to refund a paid order in full, so a demo user who was charged by mistake (in test mode) can be put right, and the platform shows how a refund flows through every service.
- **AC1:** An admin can refund a paid order in full from the admin page, with a reason. A person always does this: it is session only and never available to API keys or agents.
- **AC2:** Payment creates the refund in Stripe with the order's ID as the idempotency key, so a repeated request never refunds twice. The order becomes `refunded` when Stripe's webhook confirms it (`charge.refunded`), not when the request is sent.
- **AC3:** Payment announces `payment.order.refunded` to the app that created the order (routed by reference, decision on #13). In DocFlow, the document's downloads lock again and its status shows "Refunded"; the reviewed data stays.
- **AC4:** The person who paid is emailed through Delivery that the refund was made, with the amount; Stripe's own refund receipt still applies.
- **AC5:** A refund is audited (`order.refunded`) with the admin, the reason and the amount. Partial refunds are not in this version.
- **AC6:** Refunding an order that is not paid answers `409 not_paid`; refunding it again answers `409 already_refunded`.
- **Service:** Payment; DocFlow reacts to the event; Delivery sends the email
- **API design:**
  - `POST /api/payment/v1/orders/{orderId}/refund` (admin, session only) — Refund a paid order in full. Body `{reason}` + `Idempotency-Key` → `202 {order}` with status `refund_pending`. Errors: `409 not_paid`, `409 already_refunded`, `503 stripe_unavailable`.
  - The Stripe webhook (`PAYMENT-V1-E6-02`) also handles `charge.refunded`.
  - DocFlow's webhook handles `payment.order.refunded`.
- **Database design:** `payment.orders.status` adds `refund_pending` and `refunded`; the order adds `refund_reason`, `stripe_refund_id` (unique) and `refunded_at`. `docflow.documents.status` adds `refunded`.

### PAYMENT-V1-E6-05 · Spike: Stripe Billing APIs — S
As the owner, I want to know how Stripe Billing would carry a paid plan beyond the free quota, before Monetization (`01SCALE-V1-E0-28`) and the quota (`EXTRACTION-V1-E3-09`) commit to one, so pricing is built on what Stripe supports (Nikhil, PR #189).
- **AC1:** A timeboxed spike (3 days at most), in Stripe test mode, tries the Billing pieces a paid plan would need: Products and Prices, Subscriptions, usage-based (metered) billing with meter events, the Customer Portal, and the webhooks they send.
- **AC2:** It states how each fits the Payment service's contract (Checkout today, `PAYMENT-V1-E6-01` and `PAYMENT-V1-E6-02`), what would change in Payment's API and tables, and the fees.
- **AC3:** The result is a decision record in `docs/services/shared/v1/DECISIONS.md` with a recommendation for MVP1 and MVP2 (saved payment methods are MVP2). No keys are committed.
- **Service:** Payment (spike)
- **API design:** No endpoints. Proposed changes go to the Payment stories that would build them.
- **Database design:** No tables.
