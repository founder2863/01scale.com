# Platform services V1 — Epics and stories

Source: `docs/services/v1/PRD.md`. Evals: `docs/evals/EVALS.md`. Naming: `CORE-V1-E0-55` (in `docs/platform/core/v1/EPICS.md`). Moved here from the former `MVP1-EPICS.md` by `CORE-V1-E0-44` (28 Nov 2026); content unchanged.
Each story becomes one GitHub issue: `[ID] Title`. Size, in person-days for a human team including tests, review and QA: S ≈ 3, M ≈ 8, L ≈ 15 (Nikhil's decision on PR #125; it replaced S ≈ half a day, M ≈ 1–2 days, L ≈ 3+ days).
Acceptance criteria (AC) use Given / When / Then. A story is done when all its AC pass, tests exist for its logic, and its evals (if any) meet thresholds.

**Architecture.** 01scale is a set of independent platform services (Identity, Upload, LLM Extraction, Human Review, Payment, Delivery) behind one gateway, and DocFlow is the first app assembled from them. See `docs/architecture/ARCHITECTURE.md`. Every story names the **Service** that owns it and carries an **API design** (endpoints, request, response, errors) and a **Database design** (tables in that service's own schema). They are the contract for the story: review them before code is written, and change the story first if the design needs to change. Shared rules are in `docs/architecture/API-DESIGN.md` and `docs/architecture/DATABASE-DESIGN.md`. Nothing here is built until its story is picked up.

---

## E0 · Eval harness (Extraction)
**Goal:** the labelled data and the runner that measure Extraction's LLM outputs; it stays with Extraction until a second product needs it (Nikhil, 28 Nov 2026).

### SVC-V1-E0-04 · Eval harness skeleton — M
As the owner, I want `npm run eval` so the quality of LLM output is measured, not guessed.
- **AC1:** `npm run eval -- --set dev` runs every case in `evals/datasets/invoices/dev`, compares the output with ground truth and writes `evals/reports/<date>-<prompt-version>.md`.
- **AC2:** The report shows each metric from `EVALS.md` §MVP1 with pass/fail against its threshold, plus cost and latency.
- **AC3:** The command exits non-zero if any MVP1 threshold fails, or if a metric drops more than 2 points from the saved baseline.
- **AC4:** With `--record`, model responses are saved as fixtures, so later runs can use `--replay` without API calls.
- **Service:** LLM Extraction
- **API design:** No endpoints; the eval harness is a CLI in the Extraction service.
- **Database design:** No schema change; datasets and reports are files in `evals/`.

---

## E1 · Accounts with AWS Cognito (MVP1 "a")
**Goal:** users can create and manage an account securely, through OIDC so the provider can be swapped in MVP2.

### SVC-V1-E1-01 · Cognito user pool setup — S
- **AC1:** The user pool uses email as the username, requires a verified email and has a password policy of at least 12 characters with a mix of character types.
- **AC2:** Managed login is enabled and branded with the 01scale name, using an app client with the authorization code flow + PKCE and callback/logout URLs for production and localhost.
- **AC3:** The configuration is documented in `docs/infra/cognito.md`, with screenshots or CLI commands, so it can be rebuilt.
- **Service:** Identity
- **API design:** No endpoints; infrastructure only.
- **Database design:** No schema change.

### SVC-V1-E1-02 · Sign up with email verification — M
As a new user, I want to sign up with my email and password so I can use DocFlow.
- **AC1:** Given I'm signed out, when I choose "Sign up", then I'm taken to Cognito managed login's sign-up screen.
- **AC2:** Given I submit a valid email and password, when Cognito sends a verification code and I enter it, then I land on `/documents` signed in.
- **AC3:** Given I haven't verified my email, then I can't reach any protected page.
- **AC4:** On the first sign-in, a `users` row is created with `cognito_sub` and email, and `auth.signup` is audited.
- **Service:** Identity
- **API design:**
  - `GET /api/identity/v1/auth/login` (public) — Start sign-in or sign-up: redirects to the identity provider (OIDC + PKCE). Query `mode=signin|signup`, `return_to` (same-origin path only) → `302` to Cognito managed login. Stores `state`, `nonce` and the PKCE verifier in a short-lived HttpOnly cookie.
  - Sign-up shares the callback in SVC-V1-E1-03.
- **Database design:** `identity.users` (id, cognito_sub unique, email unique (case-insensitive), email_verified_at, is_admin boolean default false, created_at).

### SVC-V1-E1-03 · Sign in and sign out — M
- **AC1:** Sign-in uses the OIDC authorization code flow with PKCE and `state`/`nonce` checks via `openid-client`; a mismatch is rejected.
- **AC2:** After sign-in, the app creates its own session cookie (HttpOnly, Secure, SameSite=Lax). Cognito tokens stay on the server and never reach browser JavaScript.
- **AC3:** Sign-out clears the app session and calls Cognito's logout endpoint, so the next sign-in shows the login form.
- **AC4:** `auth.signin` and `auth.signout` are audited.
- **AC5:** A registered service or app can sign in as itself with a client secret, and a service allowed to act for users can exchange its token for a 5-minute token for one user, carrying `act` (decision on #24, `docs/services/v1/DECISIONS.md`). Delegated tokens never carry Identity scopes.
- **Service:** Identity
- **API design:**
  - `GET /api/identity/v1/auth/callback` (public) — OIDC redirect target: exchanges the code and creates the session. Query `code`, `state` → `302` to `return_to` with the session cookie set. Errors: `400` on `state`/`nonce` mismatch or unverified email.
  - `POST /api/identity/v1/auth/logout` (signed in) — End the current session and sign out of the identity provider. → `200 {logout_url}` (the client follows it to clear the provider session).
  - `GET /api/identity/v1/session` (signed in) — Who am I: the current session and user, or 401. → `200 {user: {id, email}, session: {expires_at}, auth: "session"|"api_key", scopes[]}`. Errors: `401`.
  - `POST /api/identity/v1/token` (service) — Exchange a session cookie or API key for a short-lived access token (called by the gateway). → `200 {access_token, expires_in: 300}`. The token is a signed JWT with `sub`, `scopes`, `is_admin`, `aud` and `auth` (`session`, `api_key`, `service` or `delegated`). Also: `grant_type: client_credentials` (`client_id`, `client_secret`) → a service token with `app`; and `grant_type: urn:ietf:params:oauth:grant-type:token-exchange` with a service token and `on_behalf_of` → a delegated token with `act`. Errors: `401`, `403 delegation_not_allowed`, `404 user_not_found`.
  - `GET /api/identity/v1/jwks` (public) — The public keys services use to verify access tokens. → `200` JWKS. Cacheable; keys rotate with overlap so old tokens stay valid until they expire.
- **Database design:** `identity.sessions` (id, user_id → users, token_hash unique, created_at, expires_at, revoked_at). `identity.signing_keys` (kid, public_jwk, private_key_encrypted, created_at, retired_at) for access tokens. The cookie holds a random token; only its SHA-256 hash is stored. Cognito tokens are not stored. `identity.service_clients` (id, secret_hash unique, scopes, act_scopes, created_at, rotated_at, revoked_at): registered services and apps, added only by migrations.

### SVC-V1-E1-04 · Forgot and reset password — S
- **AC1:** Given I choose "Forgot password", when I enter my email, then Cognito sends a reset code. The page says the same thing whether or not the account exists.
- **AC2:** Given a valid code and a new password that meets the policy, then I can sign in with the new password, and my old app sessions are invalidated.
- **Service:** Identity
- **API design:** No endpoint of ours: Cognito managed login hosts the forgot-password screens. On the next `GET /api/identity/v1/auth/callback`, sessions created before the token's `auth_time` are revoked.
- **Database design:** No schema change; sets `identity.sessions.revoked_at`.

### SVC-V1-E1-05 · Account page — M
As a user, I want to see and manage my account.
- **AC1:** `/account` shows my email, when I joined, how many documents I've processed and my orders.
- **AC2:** "Change password" goes through Cognito's flow, and I come back to `/account` with a success message.
- **AC3:** "Delete account" requires typing `DELETE`. It then deletes the Cognito user, my S3 objects and my database rows (orders are kept, anonymized, for records) and signs me out. `auth.account_deleted` is audited.
- **Service:** Identity; the account page is composed by the DocFlow app
- **API design:**
  - `GET /api/identity/v1/me` (signed in) — My account: email and joined date. → `200 {id, email, created_at}`.
  - `POST /api/identity/v1/me/password-change` (signed in) — Start a password change through the identity provider. → `200 {redirect_url}`; the provider returns the user to `/account?password_changed=1`. Session only.
  - `DELETE /api/identity/v1/me` (signed in) — Delete my account. Every service then deletes that user's data. Body `{confirm: "DELETE"}` → `202`, session cleared. Emits `identity.user.deleted`; each service deletes or anonymizes its own rows. Session only. Errors: `422`.
  - `GET /api/identity/v1/users/{userId}` (service only, scope `identity:users.read`) — A user's verified email, for a service that writes to them (Delivery, `SVC-V1-E7-03`). → `200 {id, email}`. Errors: `404 user_not_found`, including for a deleted user. Added on PR #70.
  - `GET /api/docflow/v1/stats` (signed in) — My DocFlow totals for the account page. → `200 {documents_processed}`.
  - The account page is composed by the app: it reads `GET /api/identity/v1/me`, `GET /api/docflow/v1/stats` and `GET /api/payment/v1/orders`.
- **Database design:** No new tables. Identity deletes the user's rows and emits `identity.user.deleted`; each service deletes its rows for that `owner_id`. Payment keeps orders with `owner_id` set to null.

### SVC-V1-E1-07 · Branded sign-in page and address — S
**Status: pending.** Not needed for the first working login; build after `SVC-V1-E1-03`.
As a visitor, I want the sign-in page to look like 01scale and live on a 01scale address, so I trust it with my password.
- **AC1:** The Cognito managed login pages show the 01scale name, logo and brand blue `#0b00bf`, in light and dark mode, on phone and desktop.
- **AC2:** The sign-in page is served from `https://auth.01scale.com` with a valid certificate (AWS Certificate Manager in `us-east-1`, plus the DNS records for 01scale.com). The `amazoncognito.com` address is no longer shown to users.
- **AC3:** Verification and password-reset emails come from a 01scale sender address through Amazon SES, with 01scale wording, and pass SPF and DKIM. The 50-emails-a-day limit of the default sender no longer applies.
- **AC4:** The change is configuration only: `COGNITO_DOMAIN` is updated and no Identity code or API contract changes. Sign-in, sign-out and password reset are re-tested end to end.
- **AC5:** `docs/infra/cognito.md` is updated with the steps so the setup can be rebuilt.
- **Service:** Identity
- **API design:** No new endpoints and no contract change. The `Location` returned by `GET /api/identity/v1/auth/login` and the `logout_url` from `POST /api/identity/v1/auth/logout` now point at `auth.01scale.com`.
- **Database design:** No schema change.

### SVC-V1-E1-08 · Sign in with Google — M
**Status: pending.** Not in the first version of login; build after `SVC-V1-E1-03`.
As a user, I want to sign in with my Google account so I don't need another password.
- **AC1:** The sign-in page shows "Continue with Google". Choosing it signs me in through Google and returns me to the page I asked for.
- **AC2:** Google is added as an identity provider on the Cognito user pool, using an OAuth client from a Google Cloud project with the scopes `openid`, `email` and `profile`. Google's client secret is stored only in AWS.
- **AC3:** One person is one user: when Google reports a verified email that matches an existing 01scale user, I am signed in to that same user and keep my documents. An unverified Google email is refused.
- **AC4:** A first-time Google user gets a new 01scale user without a separate email verification step, because Google has already verified the email.
- **AC5:** `auth.signup` and `auth.signin` audit events record `provider: google`.
- **AC6:** No other service or app changes: sessions, access tokens and `GET /session` are identical whichever way the user signed in.
- **AC7:** The Google Cloud and Cognito steps are added to `docs/infra/cognito.md`.
- **Service:** Identity
- **API design:**
  - `GET /api/identity/v1/auth/login` (public) — gains an optional query parameter `provider=google`, which sends the browser straight to Google instead of showing the sign-in page first. Any other value returns `422 invalid_provider`. Omitted means the sign-in page, as today.
  - `GET /api/identity/v1/auth/callback` is unchanged for callers. Internally it now accepts ID tokens for federated users and applies the linking rule in AC3.
- **Database design:** `identity.user_logins` (id, user_id → users on delete cascade, provider `cognito|google`, subject, created_at; unique (`provider`, `subject`)). Cognito gives a federated user a different ID from the same person's password account, so one user can now have several logins. Sign-in looks up `user_logins` by provider and subject; if none matches, it links by verified email or creates a user. `identity.users.cognito_sub` is migrated into `user_logins` and dropped.

### SVC-V1-E1-09 · Account screens as UI components (`ui-identity`) — S
As the owner, I want the account page's screens built as Identity's UI components, so any app can offer account management without building it again.
- **AC1:** `AccountDetails`, `PasswordChangeButton`, `DeleteAccountDialog` and `ApiKeysManager` are built as designed in `docs/services/identity/v1/account/UI-COMPONENTS.md`. `ApiKeysManager` shows a new key's secret once, with Copy, and never again. `DeleteAccountDialog` asks the person to type DELETE.
- **AC2:** Each component is built in `packages/ui-identity` on `@01scale/ui-core`, calls only its own service's API through the package's client, and has every state its design lists (loading, empty, failed and each data state).
- **AC3:** Each component is shown live, in each of its states, on its module's UI Components section, replacing "Designed, not built yet" (CORE-V1-E0-19 AC5).
- **AC4:** Keyboard reachable, visible focus, labelled controls, WCAG AA contrast, usable at 320 pixels wide, in light and dark mode.
- **Service:** Identity (`packages/ui-identity`); parent stories `SVC-V1-E1-05` (account page) and `CORE-V1-E0-06` (API keys)
- **API design:** No new endpoints. Uses those of `SVC-V1-E1-05` and `CORE-V1-E0-06`.
- **Database design:** No tables.

**Status: built (#164), 23 Nov 2026,** in `ui-identity` 0.3.0, against a stand-in client until the service is built; every state is live on the module's UI Components section. Added 22 Nov 2026 (Nikhil), when CORE-V1-E0-19 AC5 marked these components "Designed, not built yet".

### SVC-V1-E1-10 · API keys for agents — S
As a person who uses an AI agent, I want to create, list and revoke API keys for it, so it can act for me without a browser (split from `CORE-V1-E0-06` on 28 Nov 2026, Nikhil: the key store belongs to Identity; the gateway, audit and MCP stay in Platform Core).
- **AC1:** A signed-in user can create, list and revoke API keys on `/account/api-keys`. The secret (`sk_01s_…`) is shown once; only its hash is stored, in Identity.
- **AC2:** A key carries scopes (`upload:read`, `upload:write`, `extraction:read`, …) and can never manage keys, change the password or delete the account; the gateway enforces them (`CORE-V1-E0-06`).
- **Service:** Identity
- **API design:**
  - `GET /api/identity/v1/api-keys` (signed in) — List my API keys (name, prefix, scopes, last used). Never returns the secret. → `200 {data: [ApiKey]}`.
  - `POST /api/identity/v1/api-keys` (signed in) — Create an API key for an agent or script. The secret is shown once. Body `{name, scopes[], expires_at?}` → `201 {api_key, secret}`. Session only: a key cannot create keys. Errors: `422`.
  - `DELETE /api/identity/v1/api-keys/{keyId}` (signed in) — Revoke an API key immediately. → `204`. Errors: `404`.
- **Database design:** `identity.api_keys` (id, user_id → users, name, prefix, key_hash unique, scopes text[], last_used_at, expires_at, revoked_at, created_at). Only the SHA-256 hash of the secret is stored; `prefix` (first 8 characters) is kept for display.

Issue #272. **Status: designed.** Split from `CORE-V1-E0-06` (28 Nov 2026); size S is a proposal, reviewed with the two-phase sizes of `CORE-V1-E8-18`.

---

## E2 · Document upload to S3 (MVP1 "b")
**Goal:** files go from the browser straight to a private S3 bucket, safely.

### SVC-V1-E2-01 · S3 bucket and IAM — S
- **AC1:** The bucket has Block Public Access on, encryption on (SSE-S3), versioning off and a lifecycle rule that deletes objects after 30 days.
- **AC2:** CORS allows PUT and GET only from `https://01scale.com` and localhost.
- **AC3:** The app's IAM credentials allow only `s3:PutObject`, `s3:GetObject`, `s3:DeleteObject` and `s3:HeadObject` on this bucket, documented in `docs/infra/s3.md`.
- **Service:** Upload
- **API design:** No endpoints; infrastructure only.
- **Database design:** No schema change.

### SVC-V1-E2-02 · Presigned upload URL — M
- **AC1:** `POST /api/upload/v1/files` with `{file_name, mime, size}` returns a presigned PUT URL valid for 5 minutes, with key `users/{userId}/{fileId}/original.{ext}`.
- **AC2:** Requests for file types other than PDF/PNG/JPG, or over 10 MB, are rejected with a clear message before any URL is issued.
- **AC3:** A file record is created with status `pending_upload`.
- **Service:** Upload; composed by the DocFlow app
- **API design:**
  - `POST /api/upload/v1/files` (signed in) — Create a file record and get a presigned upload URL. Body `{file_name, mime, size, accept?: {mimes[], max_bytes, max_pages}}` → `201 {file, upload: {url, method: "PUT", headers, expires_at}}`. Supports `Idempotency-Key`. Errors: `415` wrong type, `413` too large, `422`.
  - `GET /api/upload/v1/files/{fileId}` (signed in) — Get one file's details and status. → `200 {file: {id, file_name, mime, size_bytes, pages, status}}`. Errors: `404` (also for other users' files).
  - `DELETE /api/upload/v1/files/{fileId}` (signed in) — Delete a file and its stored object. → `204`.
  - `POST /api/docflow/v1/documents` (signed in) — Start the DocFlow process for one invoice: creates the document and its upload. Body `{file_name, mime, size}` → `201 {document, upload}`. Calls Upload `POST /files` with DocFlow's limits (PDF/PNG/JPG, 10 MB, 10 pages). Supports `Idempotency-Key`.
- **Database design:** `upload.files` (id, owner_id, s3_key, file_name, mime, size_bytes, pages, accept jsonb, status `pending_upload|ready|rejected|deleted`, rejection_reason, created_at). DocFlow: inserts `docflow.documents` with `file_id`.

### SVC-V1-E2-03 · Upload confirmation and checks — S
- **AC1:** `POST /api/upload/v1/files/{fileId}/complete` confirms the object exists (HeadObject) and its size matches.
- **AC2:** The file's first bytes are checked to confirm the real type. A mismatch, or a PDF over 10 pages, marks the file `rejected` and deletes the object.
- **AC3:** If it passes, the file's status becomes `ready` and `file.uploaded` is audited. In DocFlow, the app then queues extraction (E3).
- **Service:** Upload; composed by the DocFlow app
- **API design:**
  - `POST /api/upload/v1/files/{fileId}/complete` (signed in) — Confirm the upload; the service verifies the stored file. → `200 {file}` with status `ready` or `rejected` (+ `rejection_reason`). Idempotent. Errors: `404`, `409` if the object is missing or the size differs.
  - `GET /api/upload/v1/files/{fileId}/download-url` (signed in) — A short-lived link to read the file. Query `filename?`, `disposition=inline|attachment` → `200 {url, expires_at}` (presigned GET, 5 minutes).
  - `POST /api/docflow/v1/documents/{documentId}/upload-complete` (signed in) — Confirm the upload and start extraction. → `200 {document}`. Calls Upload `complete`, then Extraction `POST /jobs`. Idempotent. Errors: `409` if the file was rejected.
- **Database design:** No new tables; sets `upload.files.status`, `pages`, `rejection_reason` and `docflow.documents.status`, `job_id`.

### SVC-V1-E2-04 · Upload page UI — M
As Priya, I want to drag and drop or pick a file on my phone and see progress.
- **AC1:** Drag and drop on desktop and the file picker on mobile both work, including the camera option on phones.
- **AC2:** A progress bar shows upload percentage. On failure I see a retry button and a plain-language error.
- **AC3:** Once the file is uploaded and checked, the upload screen shows its preview (Upload's `FilePreview` component) while extraction starts in the background; "Continue" takes me to the document's extraction page, which shows the same preview beside the fields (Nikhil's decision on PR #65).
- **Note:** Uploaded files are deleted after 30 days. The person is not told beforehand (Nikhil's decision on #64).
- **Note:** Each upload is its own file. Pages of one invoice uploaded separately, for example several photos, are separate files and separate documents (Nikhil's decision on #64).
- **Service:** Upload (UI component), used by the DocFlow app
- **API design:** No new endpoints. The Upload UI component calls `POST /files`, PUTs the file to S3 and calls `complete`. Inside DocFlow it is pointed at DocFlow's `POST /documents` and `upload-complete` instead.
- **Database design:** No schema change.

---

## E3 · Extraction with Claude (MVP1 "c") — `llm`
**Goal:** accurate structured data, with confidence and evidence for every field.

### SVC-V1-E3-01 · Extraction job lifecycle — M
- **AC1:** A job moves through `queued → processing → extracted | failed`. Each change is stored and visible through `GET /api/extraction/v1/jobs/{jobId}`.
- **AC2:** Temporary failures (rate limit, timeout, overload) retry up to 2 times with backoff; after that the job is `failed` with a user-friendly message and a "Retry" button.
- **AC3:** Jobs are idempotent: calling extract twice for the same document doesn't create two jobs or bill twice.
- **Service:** LLM Extraction; composed by the DocFlow app
- **API design:**
  - `POST /api/extraction/v1/jobs` (signed in) — Start an extraction job for a file. Safe to call twice. Body `{file_id, schema: "invoice-v1", reference?}` → `202 {job}`; returns the existing job if one is active for that file and schema. Emits `extraction.job.completed|failed`. Errors: `404` unknown file, `422` unknown schema.
  - `GET /api/extraction/v1/jobs/{jobId}` (signed in) — Extraction job status, for polling. → `200 {job: {id, status: queued|processing|extracted|failed, steps[], error_message?, retryable}}`. Sends `Retry-After: 2` while running.
  - `POST /api/docflow/v1/documents/{documentId}/retry-extraction` (signed in) — Retry a failed extraction for a document. → `202 {document}`. Errors: `409` unless the last job failed.
- **Database design:** `extraction.jobs` (id, owner_id, file_id, schema, reference, status `queued|processing|extracted|failed`, attempt, error_code, error_message, started_at, finished_at, created_at). Partial unique index on `(file_id, schema)` where status in (`queued`, `processing`) makes a second active job impossible.

### SVC-V1-E3-02 · Claude extraction call — L
- **AC1:** The document (PDF or image) is sent to Claude as a document or image input along with the versioned prompt `prompts/extract-invoice/v1.md`.
- **AC2:** The output is forced into the invoice v1 schema (PRD §9) with a tool/JSON schema. Every field includes `value`, `confidence`, `source_page` and `source_quote`.
- **AC3:** The model ID and prompt version are read from configuration and saved on the job.
- **AC4:** The response is validated with zod. A schema failure triggers one repair attempt and then fails the job; invalid JSON is never stored.
- **AC5:** Scanned PDFs and photos are in scope. Before extraction, the job reads each page's text: the PDF's text layer, or OCR by Claude when there is none or the file is an image. If no text is found, the job fails with `no_text_found` and the person sees "No text found" (Nikhil's decision on #34).
- **AC6:** The default model is `claude-opus-5-5` (Nikhil's decision on #34).
- **AC7:** **Demo budget (Nikhil's decision on PR #87):** each calendar month (UTC), jobs use `claude-opus-5-5` until $5 of Opus cost is used, then `claude-haiku-5-5` until $5 of Haiku cost is used. When both are used, a new job is refused with `503 demo_budget_reached` and `Retry-After` set to the start of next month. Spend is the sum of `cost_usd` on the month's jobs, per model and **per app**, found from each job's `reference` prefix: every app has its own budget of this size (Nikhil's decision, 21 Nov 2026), and AutoRep counts its own (`AUTOREP-V1-E6-02`). The hard backstop is outside the code: prepaid API credit with auto-reload off and a $20 monthly spend limit on the Anthropic workspace (DocFlow's $10 and AutoRep's $10), so the bill can never exceed $20. Moving the budget into one platform component is `CORE-V2-E15-02`.
- **AC8:** The eval report covers both models. If Haiku scores below a threshold, it still runs: confidence routing sends more fields to human review, and the Costs page says so.
- **Evals:** EXT-1 schema validity, EXT-2 header field accuracy, EXT-3 line item F1, EXT-4 hallucination rate, EXT-7 latency, EXT-8 cost (see `EVALS.md`).
- **Service:** LLM Extraction
- **API design:**
  - `GET /api/extraction/v1/jobs/{jobId}/fields` (signed in) — The extracted fields with value, confidence and evidence. Query `flagged=true` → `200 {data: [Field]}`; `Field = {id, name, line_index?, value, confidence, model_confidence, source_page, source_quote, flagged, flag_reasons[]}`.
  - Extraction itself has no endpoint: it runs inside the job started in SVC-V1-E3-01. The job reads the file through Upload `GET /files/{fileId}/download-url` with a delegated token for the owner (decision on #24).
- **Database design:** `extraction.jobs` adds model, prompt_version. `extraction.fields` (id, job_id → jobs, name, line_index null, value jsonb, model_confidence numeric(3,2), source_page, source_quote, created_at); unique `(job_id, name, line_index)`. These rows are the model's output and are never edited; human changes live in Review.

### SVC-V1-E3-03 · Rule checks and final confidence — M
- **AC1:** The arithmetic, date, currency, required-field and source-quote checks (PRD §10) run on every extraction.
- **AC2:** Final confidence = the lower of model confidence and rule result (a failed check sets 0.3). Fields under the threshold (default 0.85) or failing a check are marked `flagged`.
- **AC3:** Each flagged field stores the reason ("Total ≠ subtotal + tax", "Quote not found in document").
- **AC4:** Unit tests cover every rule check, including rounding and missing-tax cases.
- **AC5:** The source-quote check runs for scans and photos too, against the OCR text (decision on #35).
- **Evals:** EXT-5 routing recall, EXT-6 flag rate.
- **Service:** LLM Extraction
- **API design:**
  - `POST /api/extraction/v1/validations` (signed in) — Run the rule checks for a schema on a set of values. Body `{schema, values, job_id?}` → `200 {passed, checks: [{name, passed, fields[], message}]}`. Used after extraction and again on corrected data.
- **Database design:** `extraction.fields` adds confidence numeric(3,2), flagged boolean, flag_reasons text[]. Index `extraction.fields(job_id) where flagged`. `extraction.page_texts` (job_id → jobs, page, source `text_layer|ocr`, text, created_at): each page's text, for the quote check; deleted with the job.

### SVC-V1-E3-04 · Extraction page — M
- **AC1:** While processing, the page shows status steps and polls every 2 seconds, without a full-page reload.
- **AC2:** When done, the document preview (rendered PDF page or image, Upload's `FilePreview` component, decided on #36) is on the left and the fields on the right, with confidence badges (green ≥ 0.85, amber 0.6–0.85, red < 0.6) and flagged fields highlighted.
- **AC3:** Tapping a field shows its source quote and page. On desktop, the preview jumps to that page.
- **AC4:** A "Review N flagged fields" button goes to E4. If nothing is flagged, "Continue to results" goes to E5.
- **AC5:** The page says which model read the document. When it was Claude Haiku 5.5, it shows: "This month's demo budget for Claude Opus 5.5 is used, so this document was read by Claude Haiku 5.5, a faster, lower-cost model. More fields may be flagged for your review." When both budgets are used, the upload step shows: "Demo capacity for this month is used up. Extraction is back on <date>." (Nikhil's decision on PR #87).
- **Service:** LLM Extraction (UI component), used by the DocFlow app
- **API design:** No new endpoints. The component polls `GET /jobs/{jobId}`, reads `GET /jobs/{jobId}/fields`, and shows the file through Upload `download-url`.
- **Database design:** No schema change.

### SVC-V1-E3-05 · Cost and latency logging — S
- **AC1:** Each job stores tokens in and out, estimated cost in USD and duration.
- **AC2:** An admin-only page `/admin/jobs` shows the last 100 jobs with these numbers and the failure rate.
- **Service:** LLM Extraction
- **API design:**
  - `GET /api/extraction/v1/admin/jobs` (admin) — Last 100 jobs with tokens, cost, duration and failure rate. → `200 {data: [Job], summary: {failure_rate, avg_cost_usd, p95_duration_ms}}`. Errors: `404` for non-admins.
- **AC3:** The admin page also shows this month's spend per model against its $5 budget (`SVC-V1-E3-02` AC7).
- **Database design:** `extraction.jobs` adds tokens_in, tokens_out, cost_usd numeric(10,6), duration_ms.

### SVC-V1-E3-06 · Ask questions about my documents (RAG) — L
As a user, I want to ask a question in plain language across my processed invoices, such as "How much did I pay Acme Supplies in October?", and get an answer that shows the invoices it came from.
- **AC1:** When an extraction finishes, the document's page text (`extraction.page_texts`) is split into passages, turned into embeddings and added to the owner's own index. Deleting a document or the account deletes its passages.
- **AC2:** A question retrieves the most relevant passages **only from the caller's own documents** (the owner filter is part of the search itself, never applied afterwards), and Claude answers using only those passages.
- **AC3:** Every statement in the answer cites its document, page and quote. Each quote is checked against the retrieved text, as the extraction quote check does; a statement whose quote is not found is removed. If nothing relevant is found, the answer says so instead of guessing.
- **AC4:** The question box can be limited to chosen documents. The answer shows its citations as links that open the document at the cited page, using Upload's `FilePreview`.
- **AC5:** Evals RAG-1 to RAG-4 (`docs/evals/EVALS.md`) meet their thresholds on the synthetic dataset before release. Model, prompt version, tokens, cost and time are recorded per question, like extraction jobs.
- **AC6:** Asking counts towards the limit of 10 requests a minute that change something; agents can ask through the MCP tool `extraction.askDocuments`, within the same limits.
- **Evals:** RAG-1 retrieval recall, RAG-2 faithfulness, RAG-3 refusal on unanswerable questions, RAG-4 latency and cost (see `EVALS.md`).
- **Service:** LLM Extraction (index and answers); DocFlow composes the "Ask" box on `/documents`
- **API design:**
  - `POST /api/extraction/v1/questions` (signed in) — Answer a question from my documents, with citations. Body `{question, file_ids?}` → `200 {answer, citations: [{file_id, page, quote}], found: boolean, model, prompt_version}`. Errors: `422 validation_failed`, `429 rate_limited`.
- **Database design:** `extraction.passages` (id, job_id → jobs on delete cascade, owner_id, page, text, embedding `vector`, created_at); an approximate-nearest-neighbour index on `embedding` (pgvector, HNSW) and an index on `owner_id`. `extraction.questions` (id, owner_id, model, prompt_version, tokens_in, tokens_out, cost_usd, duration_ms, found, created_at): no question or answer text is stored.
- **Open questions:** Claude has no embeddings model, so a second provider is needed: Voyage AI (the embeddings provider Anthropic recommends) is my suggestion, against OpenAI or an open-source model run by the service. Neon supports pgvector, and PGlite has it for tests.

### SVC-V1-E3-07 · Jobs table for the admin as a UI component (`ui-extraction`) — S
As the owner, I want the admin's jobs table built as Extraction's UI component, so I can watch cost, speed and failures in any app.
- **AC1:** `JobsTable` is built as designed in `docs/services/extraction/v1/UI-COMPONENTS.md`: the last jobs with model, prompt version, pages, tokens, cost, time and outcome, with the failure rate, average cost and slowest time on top. To anyone who is not an admin it shows "Not found", as the API answers.
- **AC2:** Each component is built in `packages/ui-extraction` on `@01scale/ui-core`, calls only its own service's API through the package's client, and has every state its design lists (loading, empty, failed and each data state).
- **AC3:** Each component is shown live, in each of its states, on its module's UI Components section, replacing "Designed, not built yet" (CORE-V1-E0-19 AC5).
- **AC4:** Keyboard reachable, visible focus, labelled controls, WCAG AA contrast, usable at 320 pixels wide, in light and dark mode.
- **Service:** LLM Extraction (`packages/ui-extraction`); parent story `SVC-V1-E3-05`
- **API design:** No new endpoints. Uses `GET /api/extraction/v1/admin/jobs` (`SVC-V1-E3-05`).
- **Database design:** No tables.

**Status: built (#165), 23 Nov 2026,** in `ui-extraction` 0.3.0, against a stand-in client until the service is built; every state is live on the module's UI Components section. Added 22 Nov 2026 (Nikhil), when CORE-V1-E0-19 AC5 marked this component "Designed, not built yet".

### SVC-V1-E3-08 · Hold a job's fields for the app that started it — S
As an app (DocFlow), I want to hold an extraction's results until my own condition is met, so a person cannot read them around my paywall, while Extraction stays app-agnostic.
- **AC1:** `POST /api/extraction/v1/jobs` accepts `hold: true` only with a delegated token; the acting app in its `act` claim becomes the job's `held_by`. With a person's own token or an API key it answers `422 hold_requires_app`.
- **AC2:** While a job is held, `GET /jobs/{jobId}/fields` with the owner's own token or API key returns only the flagged fields, whatever `flagged` says, with `held: true` and `fields_hidden`; the holding app, with a delegated token naming it in `act`, gets every field. `GET /jobs/{jobId}` shows `held_by` and `released_at`.
- **AC3:** `POST /jobs/{jobId}/release` lets only the holder release the job (`403 not_holder` for anyone else, `409 not_held` for a job never held); it is safe to repeat, and records `job.released` in the audit log. After release, the owner reads every field.
- **AC4:** Extraction never learns why a job is held. Tests cover owner, holder, other app and released reads.
- **Service:** LLM Extraction
- **API design:**
  - `POST /api/extraction/v1/jobs` (signed in) — adds body `hold?: boolean` (delegated token only). Errors add `422 hold_requires_app`.
  - `GET /api/extraction/v1/jobs/{jobId}/fields` (signed in) — while held, flagged fields only for the owner, with `held`, `fields_hidden`.
  - `POST /api/extraction/v1/jobs/{jobId}/release` (service: delegated token of the holder) — Release held results. → `200 {job}`. Errors: `403 not_holder`, `404 job_not_found`, `409 not_held`. No MCP tool: no agent releases for a person.
- **Database design:** `extraction.jobs` adds `held_by` text null (like `service:docflow`, set only at creation) and `released_at` timestamptz null (only when `held_by` is set).

**Status: designed (#177), 23 Nov 2026 (Nikhil's decision; `docs/services/v1/DECISIONS.md`).**

### SVC-V1-E3-09 · A free daily quota for jobs a person starts — S
As the owner, I want a person who calls Extraction directly, not through an app, to get a small free allowance, so the hold on an app's results (`SVC-V1-E3-08`) cannot be sidestepped for free by running their own job, and our Claude spend stays capped, while Extraction stays usable by people and their agents.
- **AC1:** A job started with a person's own token or API key counts toward their free daily quota: 3 a day by default (`EXTRACTION_DIRECT_DAILY_QUOTA`), reset at 00:00 UTC. A job an app starts with a delegated token counts toward the app, not the person. Returning a job that is already running, and a job that fails for a temporary reason, do not count.
- **AC2:** Past the quota, `POST /jobs` answers `429 quota_exceeded`, with `Retry-After` until 00:00 UTC and a message saying how many were used and when more open. The gateway's rate limit (10 changes a minute) still applies on top.
- **AC3:** `GET /api/extraction/v1/usage` shows today's `direct_jobs_used`, `direct_jobs_limit`, `resets_at` and `plan` (`free`), and is an MCP tool (`getUsage`), so an agent can check before it starts a job.
- **AC4:** The quota is counted from `started_by` and `created_at` when a job is created, so retrying or reconnecting cannot dodge it. Tests cover a person's own jobs, an app's jobs for them, a temporary failure, and the reset.
- **AC5:** Until Extraction has a paid plan (`01SCALE-V1-E0-28` AC6), the quota is the limit.
- **Service:** LLM Extraction
- **API design:**
  - `POST /api/extraction/v1/jobs` (signed in) — counts toward the quota when started by the person. Errors add `429 quota_exceeded`.
  - `GET /api/extraction/v1/usage` (signed in) — Today's free jobs. → `200 {date, direct_jobs_used, direct_jobs_limit, resets_at, plan}`. MCP tool `getUsage`.
- **Database design:** `extraction.jobs` adds `started_by` text not null default `'person'` (`person`, or the app from the delegated token's `act` claim, like `service:docflow`). The existing index on (`owner_id`, `created_at`) serves the count.

**Status: designed (#181), 23 Nov 2026 (Nikhil's decision; `docs/services/v1/DECISIONS.md`).**

### SVC-V1-E3-10 · Spike: LLM extraction options (AWS, Claude, Microsoft) — M
As the owner, I want to compare the ways to extract structured data from invoices before building on one, so the choice of Claude for Extraction is measured, not assumed (Nikhil, PR #189).
- **AC1:** A timeboxed spike (8 days at most) runs the same synthetic invoice set (`evals/datasets/invoices/dev`, no real user documents) through three options: **AWS** (Textract AnalyzeExpense, and a Claude model on Bedrock), **Claude** through the Anthropic API with the structured output planned in `SVC-V1-E3-02`, and **Microsoft** (Azure AI Document Intelligence, prebuilt invoice model).
- **AC2:** It compares field accuracy against ground truth, per-field confidence, cost per document, latency, data-handling terms (retention, training, region) and how each fits the Extraction contract, using the metrics in `docs/evals/EVALS.md`.
- **AC3:** The result is a decision record in `docs/services/v1/DECISIONS.md`: options, measurements, recommendation and what would change it. Nikhil makes the decision; `SVC-V1-E3-02` is built on it.
- **AC4:** Spike code stays out of the services (a `spikes/` folder or a branch), and no keys or documents are committed.
- **Service:** Extraction (spike)
- **API design:** No endpoints. The spike checks the options against the Extraction API already designed; any change to it is proposed in `SVC-V1-E3-02`.
- **Database design:** No tables.

---

## E4 · Human review of low-confidence fields (MVP1 "d")
**Goal:** a person checks only what the system is unsure about, quickly, with evidence beside each field.

### SVC-V1-E4-01 · Review queue — M
- **AC1:** `/documents/{id}/review` lists flagged fields first, ordered by lowest confidence, each with its reason, current value and source quote.
- **AC2:** A counter shows "N of M resolved". Unflagged fields are available under "Show all fields".
- **Service:** Human Review
- **API design:**
  - `POST /api/review/v1/tasks` (signed in) — Create a review task from a set of fields. Body `{reference, fields: [{name, line_index?, value, confidence, source_page, source_quote, flagged, flag_reasons[]}]}` → `201 {task}`. Supports `Idempotency-Key`.
  - `GET /api/review/v1/tasks/{taskId}` (signed in) — The review queue: flagged fields first, lowest confidence first. Query `all=true` → `200 {task: {id, status, resolved, total, can_complete}, fields: [Field]}`.
- **Database design:** `review.tasks` (id, owner_id, reference, status `open|completed`, checks_overridden boolean, completed_at, completed_by, created_at). `review.fields` (id, task_id → tasks, kind `extracted`, name, line_index null, original_value jsonb, value jsonb, confidence, source_page, source_quote, flagged, flag_reasons text[], status `pending|accepted|edited|not_present`, updated_by, updated_at). Review holds its own copy of the fields, so it never reads Extraction's tables.

### SVC-V1-E4-02 · Accept, edit or mark not present — M
- **AC1:** Per field, I can accept, edit (with input checks: dates, numbers, currency code) or mark "Not on document".
- **AC2:** Every change stores the original value, the new value, who changed it and when, and audits `review.field_updated`.
- **AC3:** On desktop: Enter accepts, E edits, ↓ moves to the next field. On mobile: large tap targets.
- **AC4:** Fields can still be corrected after the review is completed, including after payment; each change is recorded the same way, and the latest values are the final document (Nikhil's decision on #45).
- **Service:** Human Review
- **API design:**
  - `PATCH /api/review/v1/tasks/{taskId}/fields/{fieldId}` (signed in) — Accept, edit or mark a field as not on the document. Body `{action: accept|edit|not_present, value?}` → `200 {field}`. Errors: `422` invalid date, number or currency. Allowed after completion (decision on #45).
- **Database design:** `review.field_changes` (id, field_id → fields, old_value jsonb, new_value jsonb, action, source `review|chat`, changed_by, created_at) keeps the full history so any change can be traced or undone.

### SVC-V1-E4-03 · Complete review — S
- **AC1:** "Complete review" stays disabled until every flagged field is resolved.
- **AC2:** On completion, the rule checks run again on the corrected data. If any still fail, I see which ones and can either fix them or confirm "Values are correct as on the document".
- **AC3:** The document status becomes `reviewed`, and I'm taken to results (E5).
- **Service:** Human Review; composed by the DocFlow app
- **API design:**
  - `POST /api/review/v1/tasks/{taskId}/complete` (signed in) — Complete the task once every flagged field is resolved. Body `{checks_overridden?: boolean}` → `200 {task, final_values}`. Emits `review.task.completed`. Errors: `409` with `unresolved_fields[]`.
  - `POST /api/docflow/v1/documents/{documentId}/complete-review` (signed in) — Finish review for a document: re-checks the corrected data and completes the Review task; results are built on demand afterwards (ARCHITECTURE.md §12.8). Body `{confirm_failed_checks?: boolean}` → `200 {document}`. Calls Extraction `POST /validations`, then Review `complete`. Errors: `409` with `unresolved_fields[]` or `failed_checks[]`.
- **Database design:** Sets `review.tasks.status`, `completed_at`, `completed_by`, `checks_overridden` and `docflow.documents.status`.

### SVC-V1-E4-04 · Corrections feed the eval set — S
- **AC1:** Each human correction is saved as a candidate eval case (document reference, field, model value, human value) in `eval_candidates`.
- **AC2:** Approved corrections stay in Review's database; they are never exported to files or to the repository (Nikhil's decision on #41: the repository is public and one user's data must never be seen by another). Reports built from them show aggregates only, never values. Evals that test new prompts use only the synthetic and licensed datasets in `evals/`.
- **Service:** Human Review
- **API design:**
  - `GET /api/review/v1/admin/eval-candidates` (admin) — Human corrections waiting for approval as eval cases. Query `status`, `cursor` → `200 {data: [EvalCandidate], next_cursor}`.
  - `GET /api/review/v1/admin/accuracy` (admin) — How often people correct each field, as counts and rates only, seen by the admin alone (every count shown as it is, decided on #81). Query `since`, `source` → `200 {since, totals, fields[]}`. Replaces the export of corrections (decision on #41).
- **Database design:** `review.eval_candidates` (id, task_id, reference, field_name, model_value jsonb, human_value jsonb, status `candidate|approved|rejected`, created_at). `task_id` references `review.tasks` with delete cascade, so candidates are deleted with the task and the account (decision on #41).

### SVC-V1-E4-05 · Eval candidates and accuracy for the admin as UI components (`ui-review`) — S
As the owner, I want the admin's eval-candidate and accuracy screens built as Review's UI components, so I can approve real model mistakes as eval cases and see how accurate the fields are, inside the app.
- **AC1:** `EvalCandidatesTable` (corrections with both values, Approve and Reject) and `AccuracyReport` (per field, how often people corrected it and how well flagging caught it, as numbers only) are built as designed in `docs/services/review/v1/UI-COMPONENTS.md`. Neither exports or copies user data (Nikhil's privacy rule; decision on #41).
- **AC2:** Each component is built in `packages/ui-review` on `@01scale/ui-core`, calls only its own service's API through the package's client, and has every state its design lists (loading, empty, failed and each data state).
- **AC3:** Each component is shown live, in each of its states, on its module's UI Components section, replacing "Designed, not built yet" (CORE-V1-E0-19 AC5).
- **AC4:** Keyboard reachable, visible focus, labelled controls, WCAG AA contrast, usable at 320 pixels wide, in light and dark mode.
- **Service:** Human Review (`packages/ui-review`); parent story `SVC-V1-E4-04`
- **API design:** No new endpoints. Uses `GET` and `PATCH /api/review/v1/admin/eval-candidates` and `GET /api/review/v1/admin/accuracy` (`SVC-V1-E4-04`).
- **Database design:** No tables.

**Status: built (#166), 23 Nov 2026,** in `ui-review` 0.2.0, against a stand-in client until the service is built; every state is live on the module's UI Components section. Added 22 Nov 2026 (Nikhil), when CORE-V1-E0-19 AC5 marked these components "Designed, not built yet".

### SVC-V1-E4-06 · Hold a review task's fields for the app that started it — S
As an app (DocFlow), I want the person to review only the flagged fields until my own condition is met, so the values read with high confidence cannot be read around my paywall.
- **AC1:** `POST /api/review/v1/tasks` accepts `hold: true` only with a delegated token; the acting app in `act` becomes `held_by`. Otherwise `422 hold_requires_app`.
- **AC2:** While a task is held, `GET /tasks/{taskId}` with the owner's own token or API key returns only the flagged fields, even with `all=true`, with `held: true` and `fields_hidden`; the holder gets every field. The owner may decide only flagged fields: an unflagged one answers `404 field_not_found`.
- **AC3:** `POST /tasks/{taskId}/release` lets only the holder release the task (`403 not_holder`, `409 not_held`); safe to repeat; records `review.task_released`. After release, the owner sees and corrects every field (Nikhil's decision on #45 still holds).
- **AC4:** Review never learns why a task is held. Review's UI components work unchanged: `ReviewQueue` shows what the API returns, and an app may also hide its "Show all fields" toggle with `allowShowAll`.
- **Service:** Human Review
- **API design:**
  - `POST /api/review/v1/tasks` (signed in) — adds body `hold?: boolean` (delegated token only). Errors add `422 hold_requires_app`.
  - `GET /api/review/v1/tasks/{taskId}` and `PATCH …/fields/{fieldId}` (signed in) — while held, flagged fields only for the owner.
  - `POST /api/review/v1/tasks/{taskId}/release` (service: delegated token of the holder) — Release held fields. → `200 {task}`. Errors: `403 not_holder`, `404 task_not_found`, `409 not_held`. No MCP tool.
- **Database design:** `review.tasks` adds `held_by` text null and `released_at` timestamptz null (only when `held_by` is set).

**Status: designed (#178), 23 Nov 2026 (Nikhil's decision; `docs/services/v1/DECISIONS.md`).**

---

## E6 · Payment (MVP1 "f")
**Goal:** a reliable, secure one-time payment per document.

### SVC-V1-E6-01 · Checkout session — M
- **AC1:** "Pay $5.00" creates a Stripe Checkout session in test mode with `metadata.order_id`, and success/cancel URLs back to the app.
- **AC2:** An `orders` row is created with status `pending`. Clicking twice reuses the open session instead of creating a duplicate order.
- **AC3:** A banner says "Test mode — use card 4242 4242 4242 4242, any future date, any CVC".
- **Service:** Payment; composed by the DocFlow app
- **API design:**
  - `POST /api/payment/v1/orders` (service) — Create an order and a Stripe Checkout session. Called by an app's server with a delegated token for the user who pays, never by the browser (decision on #24). Body `{reference, description, amount, currency, success_url, cancel_url}` → `201 {order, checkout_url}`; `200` with the open order for the same `reference`. Emits `payment.order.paid|expired|failed`.
  - `POST /api/docflow/v1/documents/{documentId}/checkout` (signed in) — Start payment for a document. → `201 {order_id, checkout_url}`. DocFlow sets the price and calls Payment `POST /orders`. Errors: `409` if already paid or not reviewed.
- **Database design:** `payment.orders` (id, owner_id null, app, reference, description, stripe_session_id unique, amount, currency, status `pending|paid|expired|failed`, paid_at, created_at). Partial unique index on `(app, reference)` where status = `pending` prevents duplicate open orders. DocFlow stores the returned ID in `docflow.documents.order_id`.

### SVC-V1-E6-02 · Webhook — M
- **AC1:** `POST /api/payment/v1/webhooks/stripe` verifies the Stripe signature and rejects invalid ones with 400.
- **AC2:** On `checkout.session.completed`, the order becomes `paid`, and `order.paid` is audited.
- **AC3:** The handler is idempotent: an event ID already processed returns 200 without changing anything again.
- **AC4:** Also handles `checkout.session.expired` (order becomes `expired`) and async payment failure (order becomes `failed`).
- **Service:** Payment
- **API design:**
  - `POST /api/payment/v1/webhooks/stripe` (service) — Stripe webhook: marks orders paid, expired or failed. Verifies `Stripe-Signature` → `200`. Already-processed event IDs return `200` with no change. Errors: `400 invalid_stripe_signature`.
- **Database design:** `payment.stripe_events` (event_id primary key, type, processed_at) gives idempotency: insert first, skip if it already exists.

### SVC-V1-E6-03 · Payment page and states — S
- **AC1:** `/documents/{id}/pay` shows an order summary: document name, number of fields, price.
- **AC2:** Cancel returns here with "Payment cancelled — you haven't been charged" and a retry button.
- **AC3:** A document that's already paid skips straight to success (E7).
- **Service:** Payment (UI component), used by the DocFlow app
- **API design:**
  - `GET /api/payment/v1/orders` (signed in) — List my orders. Query `reference`, `status`, `cursor` → `200 {data: [Order], next_cursor}`.
  - `GET /api/payment/v1/orders/{orderId}` (signed in) — Get one order, for payment and success pages to poll. → `200 {order: {id, reference, description, amount, currency, status: pending|paid|expired|failed}}`.
  - The page also calls DocFlow `POST …/checkout` (SVC-V1-E6-01).
- **Database design:** No schema change.

### SVC-V1-E6-04 · Refunds — S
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
  - The Stripe webhook (`SVC-V1-E6-02`) also handles `charge.refunded`.
  - DocFlow's webhook handles `payment.order.refunded`.
- **Database design:** `payment.orders.status` adds `refund_pending` and `refunded`; the order adds `refund_reason`, `stripe_refund_id` (unique) and `refunded_at`. `docflow.documents.status` adds `refunded`.

### SVC-V1-E6-05 · Spike: Stripe Billing APIs — S
As the owner, I want to know how Stripe Billing would carry a paid plan beyond the free quota, before Monetization (`01SCALE-V1-E0-28`) and the quota (`SVC-V1-E3-09`) commit to one, so pricing is built on what Stripe supports (Nikhil, PR #189).
- **AC1:** A timeboxed spike (3 days at most), in Stripe test mode, tries the Billing pieces a paid plan would need: Products and Prices, Subscriptions, usage-based (metered) billing with meter events, the Customer Portal, and the webhooks they send.
- **AC2:** It states how each fits the Payment service's contract (Checkout today, `SVC-V1-E6-01` and `SVC-V1-E6-02`), what would change in Payment's API and tables, and the fees.
- **AC3:** The result is a decision record in `docs/services/v1/DECISIONS.md` with a recommendation for MVP1 and MVP2 (saved payment methods are MVP2). No keys are committed.
- **Service:** Payment (spike)
- **API design:** No endpoints. Proposed changes go to the Payment stories that would build them.
- **Database design:** No tables.

---

## E7 · Success, download and email (MVP1 "g")
**Goal:** the user gets their files immediately and has a record by email.

### SVC-V1-E7-03 · Email delivery — M
- **AC1:** When the order is paid (triggered by the webhook, not the browser), an email is sent via Resend within 60 seconds. It contains the document name, amount paid and a link to `/documents/{id}/success`, not a raw S3 link.
- **AC2:** A send failure retries 3 times with backoff and records the message's status. A permanent failure shows "Email couldn't be sent" on the success page.
- **AC3:** The email passes SPF/DKIM for the sending domain (Resend domain verification for 01scale.com), with plain-text and HTML versions.
- **Service:** Delivery; triggered by the DocFlow app
- **API design:**
  - `POST /api/delivery/v1/messages` (service) — Send a templated email to a user. Called by an app's server with a delegated token for the recipient (decision on #24). Body `{template, data, reference}` + `Idempotency-Key` → `202 {message}`. Retries 3 times with backoff. Emits `delivery.message.failed` on permanent failure.
  - `GET /api/delivery/v1/messages` (signed in) — My messages and their delivery status. Query `reference`, `cursor` → `200 {data: [{id, channel, template, status: queued|sent|failed, attempts, sent_at}], next_cursor}`.
  - DocFlow calls `POST /messages` when it receives `payment.order.paid` on its webhook (DOCFLOW-V1-E0-09), so the email is triggered by the server, not the browser.
  - Delivery reads the recipient's verified address at send time with Identity `GET /api/identity/v1/users/{userId}` (service only, scope `identity:users.read`; designed with `SVC-V1-E1-05`). Decided by Nikhil on PR #68; the address is never passed in a request or an event.
- **Database design:** `delivery.messages` (id, owner_id, app, reference, channel `email`, template, status `queued|sent|failed`, attempts, provider_message_id, last_error, sent_at, created_at). The recipient address is read from Identity at send time, not stored.

---

## E9 · Go-live and operations for developers
**Goal:** take the platform services live for developers and agent builders, with their own go-live, operations and business readiness (Nikhil, 28 Nov 2026: every customer-facing product has these epics; CORE and 01scale have none). The epics themselves are written by this epic's first story.

### SVC-V1-E9-01 · Go-live and business-readiness epics for SVC and AutoRep
As a product leader, I want every customer-facing product to have its own go-live, operations and business-readiness work, so each one is ready before it goes live with its customers (Nikhil, 28 Nov 2026).

**Decided by Nikhil:** customer-facing products are DocFlow and AutoRep (end business users) and the platform services, SVC (developers). Each needs go-live, operations and business-readiness epics before it goes live. CORE is internal plumbing and needs none; neither does the site.

**Context:** epics E9 to E16 (48 stories: go-live and operations, sales, marketing, operations and support, finance, customer success, security, legal) were written for the DocFlow launch. Some acceptance criteria mix in the services (a SKU per platform service, a developer package, demo scripts for developers). AutoRep has none. Story `CORE-V1-E0-44` (#133) moved E9 to E16 unchanged to DocFlow (`DOCFLOW-V1-E9` to `E16`); this story does the rest.
- **AC1:** SVC has its own go-live, operations and business-readiness epics, written for developers and agent builders (API, MCP, keys, quotas, developer docs, developer support and pricing by API use).
- **AC2:** AutoRep has its own go-live, operations and business-readiness epics, written for its business users.
- **AC3:** The service-specific acceptance criteria in the DocFlow stories (service SKUs, the developer package, developer demos) move to the SVC stories, so each story covers one product.
- **AC4:** Every new story follows the two-phase model of `CORE-V1-E8-18` (#259): a product size and an engineering size, either can be none; most of this work is product only. Each epic gets its "PRD and epic" story, numbered 00.
- **AC5:** Each new story gets its issue, under the naming of `CORE-V1-E0-55`, as a sub-issue of its epic issue; the roadmap picks the stories up in its next version.
- **Service:** docs and GitHub issues (stories only; no code)
- **API design:** No endpoints.
- **Database design:** No tables.

Issue #261 (was `MVP1-E9-15`; its text was in the issue only until `CORE-V1-E0-44` added it here). **Status: not started.** Order: after `CORE-V1-E0-44`; sized with `CORE-V1-E8-18`, so it has no size yet. Nikhil will take it up later.
