# Delivery V2 — Epics and stories

Requirements: [`PRD.md`](PRD.md). Decisions: [`DECISIONS.md`](DECISIONS.md). Naming: `CORE-V1-E0-55`. Moved here by `CORE-V1-E0-57` (28 Nov 2026) from the services V2 epics file; content unchanged. Size, in person-days for a human team including tests, review and QA: S ≈ 3, M ≈ 8, L ≈ 15.

---

## E14 · Notifications: email, SMS, push (MVP2 "g")

### DELIVERY-V2-E14-01 · Notification preferences — S
- **AC1:** `/account/notifications` has toggles per channel (email on by default; SMS and push off) and per event (batch extracted, review needed, payment succeeded, files ready).
- **Service:** Delivery
- **API design:**
  - `GET /api/delivery/v1/notification-preferences` (signed in) — My notification settings per channel and event. → `200 {channels: {email, sms, push}, events: {…}}`.
  - `PUT /api/delivery/v1/notification-preferences` (signed in) — Replace my notification settings. Body as above → `200`. Errors: `409` enabling SMS without a verified phone (read from the access token's `phone_verified` claim).
- **Database design:** `delivery.notification_preferences` (owner_id primary key, email boolean default true, sms boolean default false, push boolean default false, events jsonb, updated_at).

### DELIVERY-V2-E14-02 · Phone verification and SMS — M
- **AC1:** Adding a phone number sends a 6-digit code using the hand-built code service from IDENTITY-V2-E8-03. The number is saved only after verification, in E.164 format.
- **AC2:** SMS goes through Twilio (or AWS SNS, recorded in the decision log), with at most 10 messages per user per day.
- **AC3:** Replying STOP opts the user out and is reflected in their preferences. The SMS says "Reply STOP to opt out".
- **AC4:** SMS never contains file contents or links that work without signing in.
- **Service:** Identity (phone) and Delivery (SMS)
- **API design:**
  - `POST /api/identity/v1/me/phone` (signed in) — Add a phone number; sends a 6-digit code. Body `{phone}` (E.164) → `202`. The code is sent through Delivery `POST /notifications`. Errors: `422`, `429`.
  - `POST /api/identity/v1/me/phone/verify` (signed in) — Verify the phone number. Body `{code}` → `200 {phone, verified_at}`. Errors: `400`, `429` after 5 tries.
  - `DELETE /api/identity/v1/me/phone` (signed in) — Remove my phone number. → `204`. Emits `identity.user.phone_removed`; Delivery turns SMS off.
  - `POST /api/delivery/v1/webhooks/sms` (service) — Inbound SMS webhook: handles STOP opt-outs. Verifies the provider signature → `200`.
- **Database design:** `identity.users` adds phone_e164, phone_verified_at. Codes reuse `identity.login_tokens` (purpose `phone_verify`). `delivery.notification_preferences` adds sms_opted_out_at.

### DELIVERY-V2-E14-03 · Web push — M
- **AC1:** A service worker and VAPID keys (`web-push` library) power an "Enable notifications" button that asks for browser permission only when I click it.
- **AC2:** Multiple devices per user are supported. Subscriptions that come back 404 or 410 are deleted automatically.
- **AC3:** Works on desktop Chrome and Android Chrome, and on iOS when 01scale.com is added to the home screen (documented with the steps).
- **Service:** Delivery
- **API design:**
  - `GET /api/delivery/v1/push/public-key` (public) — The VAPID public key for web push. → `200 {public_key}`.
  - `POST /api/delivery/v1/push-subscriptions` (signed in) — Register this device for push notifications. Body `{endpoint, keys: {p256dh, auth}, device_name?}` → `201 {subscription}`. Idempotent on `endpoint`.
  - `DELETE /api/delivery/v1/push-subscriptions/{subscriptionId}` (signed in) — Remove a device. → `204`.
- **Database design:** `delivery.push_subscriptions` (id, owner_id, endpoint unique, p256dh, auth, device_name, created_at, last_success_at).

### DELIVERY-V2-E14-04 · Notification dispatcher and log — M
- **AC1:** One `notify(userId, event, payload)` function sends to every enabled channel. Events are triggered by the server (webhooks or pipeline), never the browser.
- **AC2:** Each attempt is logged per channel (sent, failed, skipped because of preferences) and shown on `/account/notifications`.
- **AC3:** Failures retry up to 3 times. If one channel fails, the others still send.
- **Service:** Delivery
- **API design:**
  - `POST /api/delivery/v1/notifications` (service) — Notify a user about an event on every channel they have enabled. Called by an app's server. Body `{user_id, event, payload, reference}` + `Idempotency-Key` → `202 {notification}`. Replaces direct use of `POST /messages` by apps.
  - `GET /api/delivery/v1/notifications` (signed in) — My notification log: each attempt per channel. Query `cursor`, `limit` → `200 {data: [{event, channel, status: sent|failed|skipped, attempts, created_at}], next_cursor}`.
- **Database design:** `delivery.notifications` (id, owner_id, app, reference, event, channel `email|sms|push`, status `sent|failed|skipped`, attempts, last_error, created_at). MVP1 `delivery.messages` rows are migrated into it.
