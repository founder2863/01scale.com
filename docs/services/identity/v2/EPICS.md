# Identity V2 — Epics and stories

Requirements: [`PRD.md`](PRD.md). Decisions: [`DECISIONS.md`](DECISIONS.md). Naming: `CORE-V1-E0-55`. Moved here by `CORE-V1-E0-57` (28 Nov 2026) from the services V2 epics file; content unchanged. Size, in person-days for a human team including tests, review and QA: S ≈ 3, M ≈ 8, L ≈ 15.

---

## E8 · Passwordless identity, built by hand (MVP2 "a")
**Goal:** replace Cognito with our own provider. Libraries allowed: `@node-rs/argon2`, `jose`, `@simplewebauthn/*`, Node `crypto`, Resend. No auth vendors or auth frameworks.

### IDENTITY-V2-E8-01 · Identity schema and session service — M
- **AC1:** New tables: `auth_identities` (user_id, type email|passkey, identifier), `sessions` (id, user_id, token_hash, created_at, last_seen_at, expires_at, absolute_expires_at, ip_hash, user_agent), `login_tokens` (id, email, token_hash, purpose, expires_at, used_at), `passkeys` (credential_id, user_id, public_key, counter, transports, name, created_at, last_used_at) and `recovery_codes` (user_id, code_hash, used_at).
- **AC2:** Session tokens are 32 random bytes from `crypto.randomBytes`; only the SHA-256 hash is stored. The cookie is `__Host-session`, HttpOnly, Secure, SameSite=Lax.
- **AC3:** Sessions use a 7-day sliding expiry, capped at 30 days, and both are enforced on the server.
- **AC4:** The OIDC client from MVP1 is replaced behind the same `getCurrentUser()` interface, with no changes to page code.
- **Service:** Identity
- **API design:** No new endpoints. `GET /session`, `POST /token` and `GET /jwks` keep their contract, so no other service or app changes. `GET /auth/login` and `/auth/callback` are removed in IDENTITY-V2-E8-08.
- **Database design:** New in `identity`: `auth_identities`, `login_tokens`, `passkeys`, `recovery_codes` as listed in AC1. `identity.sessions` (from IDENTITY-V1-E1-03) gains last_seen_at, absolute_expires_at, ip_hash, user_agent, reauthenticated_at. `identity.users.cognito_sub` becomes nullable.

### IDENTITY-V2-E8-02 · Magic link sign-in and sign-up — M
As Priya, I want to sign in by clicking a link in my email.
- **AC1:** Given I enter an email, then the response is always "Check your email", whether or not an account exists, and takes about the same time either way.
- **AC2:** A token of 32 random bytes is created and only its hash stored, with a 15-minute expiry and single use. The link goes to `/auth/confirm?token=…`.
- **AC3:** The confirm page needs a deliberate "Sign in" click (POST), so email link scanners can't use the token. The token is checked (hash match, not expired, not used), marked used, and a session is created.
- **AC4:** An unknown email creates a new user on first confirmation (sign-up and sign-in are one flow).
- **AC5:** Rate limits: 5 requests per email per hour and 20 per IP per hour, after which the user sees a generic message. `auth.magic_link_requested` and `auth.signin` are audited.
- **Service:** Identity
- **API design:**
  - `POST /api/identity/v1/auth/magic-links` (public) — Request a sign-in email. Always answers the same way. Body `{email, return_to?}` → `202 {message: "Check your email"}` whether or not the account exists, in constant time. Errors: `429` (generic).
  - `POST /api/identity/v1/auth/magic-links/confirm` (public) — Exchange a magic-link token for a session (deliberate POST). Body `{token}` → `200 {user, return_to}` with the session cookie set. Errors: `400` invalid, expired or used token (one message for all three).
- **Database design:** Uses `identity.login_tokens` (purpose `magic_link`). `identity.rate_limits` (key, window_start, count; primary key (key, window_start)) backs the per-email and per-IP limits.

### IDENTITY-V2-E8-03 · Email one-time code fallback — S
- **AC1:** The same email also has a 6-digit code, valid 10 minutes, stored as a hash.
- **AC2:** A code allows at most 5 tries, then it's invalidated. The comparison is constant-time.
- **AC3:** A code-entry form on the sign-in page supports paste and the phone's one-time-code autofill.
- **Service:** Identity
- **API design:**
  - `POST /api/identity/v1/auth/email-codes/verify` (public) — Sign in with the 6-digit code from the same email. Body `{email, code}` → `200 {user}` with the session cookie set. Errors: `400` wrong or expired code, `429` after 5 tries.
- **Database design:** `identity.login_tokens` adds code_hash, attempts (purpose `email_code`).

### IDENTITY-V2-E8-04 · Passkeys: register and sign in — L
- **AC1:** After sign-in, I'm offered "Add a passkey". Registration uses `@simplewebauthn/server` with the relying party ID `01scale.com` and requires user verification.
- **AC2:** "Sign in with passkey" works without typing an email, using browser autofill where supported.
- **AC3:** The signature counter and backup flags are checked and stored. A replayed or invalid assertion is rejected and audited.
- **AC4:** I can name, list and remove passkeys on `/account/security`. Removing one requires re-authentication within the last 5 minutes.
- **AC5:** Tested on iOS Safari, Android Chrome and desktop Chrome, with results recorded in the PR.
- **Service:** Identity
- **API design:**
  - `POST /api/identity/v1/passkeys/registration-options` (signed in) — WebAuthn options to register a new passkey. → `200` PublicKeyCredentialCreationOptions; the challenge is stored server-side for 5 minutes.
  - `POST /api/identity/v1/passkeys` (signed in) — Verify the registration and save the passkey. Body `{name, response}` → `201 {passkey, recovery_codes?}` (codes only with the first passkey). Errors: `400` verification failed.
  - `GET /api/identity/v1/passkeys` (signed in) — List my passkeys. → `200 {data: [{id, name, created_at, last_used_at, backed_up}]}`.
  - `PATCH /api/identity/v1/passkeys/{passkeyId}` (signed in) — Rename a passkey. Body `{name}` → `200 {passkey}`.
  - `DELETE /api/identity/v1/passkeys/{passkeyId}` (signed in) — Remove a passkey (needs recent re-authentication). → `204`. Errors: `403` with `code: reauthentication_required`.
  - `POST /api/identity/v1/auth/passkeys/authentication-options` (public) — WebAuthn options to sign in with a passkey (no email needed). → `200` PublicKeyCredentialRequestOptions with an empty allow-list (discoverable credentials).
  - `POST /api/identity/v1/auth/passkeys/verify` (public) — Verify a passkey assertion and create a session. Body `{response}` → `200 {user}` with the session cookie set. Errors: `400` invalid or replayed assertion (audited).
- **Database design:** Uses `identity.passkeys`; adds backed_up boolean, backup_eligible boolean. `identity.webauthn_challenges` (id, user_id null, challenge, purpose, expires_at).

### IDENTITY-V2-E8-05 · Recovery codes — S
- **AC1:** When the first passkey is registered, 10 single-use recovery codes are shown once and stored hashed with argon2.
- **AC2:** A recovery code signs me in, is marked used, and prompts me to add a new passkey.
- **AC3:** I can regenerate codes, which invalidates the old set; this requires re-authentication.
- **Service:** Identity
- **API design:**
  - `POST /api/identity/v1/recovery-codes` (signed in) — Regenerate recovery codes; the old set stops working. → `201 {codes[10]}`, shown once. Needs recent re-authentication.
  - `POST /api/identity/v1/auth/recovery-codes/verify` (public) — Sign in with a single-use recovery code. Body `{email, code}` → `200 {user, prompt: "add_passkey"}`. Errors: `400`, `429`.
- **Database design:** Uses `identity.recovery_codes`; a regenerate deletes the user's old rows in the same transaction.

### IDENTITY-V2-E8-06 · Session management page — S
- **AC1:** `/account/security` lists active sessions with device, approximate location from IP if available, and last active time, with the current one marked.
- **AC2:** I can revoke any session or "Sign out everywhere else". A revoked session is rejected on its next request.
- **Service:** Identity
- **API design:**
  - `GET /api/identity/v1/sessions` (signed in) — List my active sessions with device and last active time. → `200 {data: [{id, device, approx_location?, last_seen_at, current}]}`.
  - `DELETE /api/identity/v1/sessions/{sessionId}` (signed in) — Revoke one session. → `204`.
  - `DELETE /api/identity/v1/sessions` (signed in) — Sign out everywhere else. → `200 {revoked}`; the current session is kept.
- **Database design:** No schema change; reads `identity.sessions`.

### IDENTITY-V2-E8-07 · Re-authentication for sensitive actions — S
- **AC1:** Changing email, removing a passkey or payment method, deleting the account and regenerating recovery codes all require proof (passkey or email code) within the last 5 minutes.
- **AC2:** Changing email sends confirmation to the new address and a notice to the old one.
- **Service:** Identity
- **API design:**
  - `POST /api/identity/v1/auth/reauthentication` (signed in) — Start re-authentication for a sensitive action. Body `{method: passkey|email_code}` → `200` WebAuthn options, or `202` after sending a code.
  - `POST /api/identity/v1/auth/reauthentication/verify` (signed in) — Finish re-authentication; valid for 5 minutes. Body `{response}` or `{code}` → `200 {reauthenticated_until}`. The next access token carries `reauth_at`, which other services check.
  - `POST /api/identity/v1/me/email-change` (signed in) — Ask to change my email (confirmation goes to the new address). Body `{new_email}` → `202`. Needs recent re-authentication. A notice goes to the old address.
  - `POST /api/identity/v1/me/email-change/confirm` (signed in) — Confirm the new email address. Body `{token}` → `200 {user}`.
- **Database design:** `identity.sessions.reauthenticated_at`. `identity.email_changes` (id, user_id, new_email, token_hash, expires_at, confirmed_at).

### IDENTITY-V2-E8-08 · Cognito migration and shutdown — M
- **AC1:** Given an MVP1 user signs in with a magic link to their verified email, then they're matched to their existing `users` row by email and keep all their documents and orders.
- **AC2:** A migration report shows migrated vs not-yet-migrated users.
- **AC3:** After 30 days, Cognito sign-in is turned off, its environment variables are removed, and a decision record `docs/services/v2/DECISIONS.md` explains the build-vs-buy and migration choices.
- **Service:** Identity
- **API design:**
  - `GET /api/identity/v1/admin/migration-report` (admin) — Users migrated from Cognito vs not yet migrated. → `200 {migrated, pending, cutoff_at}`.
- **Database design:** `identity.users` adds migrated_at. After cutoff, a migration drops `cognito_sub`.

### IDENTITY-V2-E8-09 · Auth security hardening — M
- **AC1:** CSRF protection on all state-changing routes (SameSite plus an origin check).
- **AC2:** Every auth event is audited: requested, succeeded, failed, locked, passkey added/removed, session revoked.
- **AC3:** An OWASP ASVS v4 chapter 2 and 3 checklist (authentication, sessions) is completed in `docs/security/asvs-auth.md`, with each item marked pass, fail or n/a.
- **Service:** Identity and service template
- **API design:** No new endpoints. The gateway checks the `Origin` header on cookie-authenticated writes; API-key requests are exempt from CSRF checks because they carry no ambient credentials.
- **Database design:** No schema change.

### IDENTITY-V2-E8-10 · Account security on our own screens — S
Decided by Nikhil on 17 Nov 2026 (issue #26): in MVP1, "Change password" uses Cognito's hosted forgot-password page; our own screens come with hand-built identity.
As a user, I want to manage how I sign in on 01scale's own account page, without being sent to another site.
- **AC1:** `/account/security` replaces MVP1's "Change password" button. MVP2 sign-in is passwordless, so there is no password to change: the page lists my sign-in methods (my email for magic links and codes, and my passkeys), and I can add a passkey, remove one (with re-authentication, `IDENTITY-V2-E8-07`) or change my email.
- **AC2:** No step sends me to an outside page. Every action is an Identity endpoint with its UI component in `packages/ui-identity`.
- **AC3:** An MVP1 user who signed in with a password and has not yet set up a passkey sees a prompt to add one.
- **Service:** Identity
- **API design:** No new endpoints: composes `GET /api/identity/v1/passkeys` and `DELETE …/passkeys/{passkeyId}` (`IDENTITY-V2-E8-04`), `POST /api/identity/v1/me/email-change` (`IDENTITY-V2-E8-07`) and `GET /api/identity/v1/sessions` (`IDENTITY-V2-E8-06`). Removes `POST /api/identity/v1/me/password-change` (MVP1), with a deprecation note in the changelog.
- **Database design:** No schema change.

### IDENTITY-V2-E8-11 · Deactivate first, delete after 30 days — S
Decided by Nikhil on 20 Nov 2026 (PR #70): MVP1 deletes an account at once; MVP2 adds a 30-day window to undo a deletion.
As a user, I want a deleted account to stay recoverable for 30 days, so a mistake or a change of mind does not lose my work, while my data is still erased for good afterwards.
- **AC1:** "Delete account" deactivates the account at once: I am signed out everywhere, my sessions, API keys and agents stop working, and no one can reach my data. I see the date it will be deleted for good.
- **AC2:** Signing in within 30 days offers **Restore account**, which brings everything back as it was. After restoring, nothing has been deleted.
- **AC3:** After 30 days, a daily job deletes the account for good through the existing `identity.user.deleted` event, so every service deletes or anonymizes its own data exactly as in MVP1. "Delete now" skips the wait for anyone who asks.
- **AC4:** While deactivated, the account receives no emails, and `GET /api/identity/v1/users/{userId}` answers `404`, so no service writes to it.
- **AC5:** Deactivation, restore and the final deletion are each audited. The consent line and the account page say that deletion completes 30 days after the request.
- **Service:** Identity only: other services need no change, because a deactivated user cannot sign in and their data is reachable only by them.
- **API design:**
  - `DELETE /api/identity/v1/me` (signed in, session only) now deactivates. Body `{confirm: "DELETE"}` → `202 {deletes_at}`. With `{confirm: "DELETE", now: true}` it deletes at once, as in MVP1.
  - `POST /api/identity/v1/me/restore` (signed in during the 30 days) — Restore my account. → `200 {user}`. Errors: `409 not_deactivated`.
- **Database design:** `identity.users` adds `deactivated_at` and `deletes_at` (both empty unless deactivated). A partial index on `deletes_at` serves the daily job.

### IDENTITY-V2-E8-12 · Rotate service client secrets without downtime — S
Decided by Nikhil on 20 Nov 2026 (PR #73): parked for MVP2. In MVP1 a client secret changes only with a database migration and a deployment.
As the owner, I want to change a service's or app's client secret without any moment where its calls fail, so a leaked or old secret can be replaced at once and routinely.
- **AC1:** Each client can hold two active secrets at the same time. Identity accepts either while both are active.
- **AC2:** Rotating is three steps with no downtime: add a new secret; set it in the client's environment and redeploy; retire the old secret. Retiring it takes effect on the next sign-in; tokens already issued last at most 5 minutes.
- **AC3:** A secret can also be retired at once in an emergency, for example after a leak, even if the client then fails until it has the new one.
- **AC4:** The admin page shows, per client, when each secret was created and last used, so an unused old secret is easy to spot. Each secret is shown once at creation and stored only as a hash.
- **AC5:** Adding and retiring secrets are admin and session-only actions, never available to API keys or agents, and are audited.
- **Service:** Identity
- **API design:**
  - `POST /api/identity/v1/admin/service-clients/{clientId}/secrets` (admin, session only) — Add a secret. → `201 {secret_id, secret}`, the secret shown once. Errors: `409 too_many_secrets` when two are already active.
  - `DELETE /api/identity/v1/admin/service-clients/{clientId}/secrets/{secretId}` (admin, session only) — Retire a secret. → `204`. Errors: `409 last_secret` unless `?emergency=true`.
  - `GET /api/identity/v1/admin/service-clients` (admin) — Clients with their secrets' created and last-used dates. Never returns a secret.
- **Database design:** `identity.service_client_secrets` (id, client_id → service_clients, secret_hash unique, created_at, last_used_at, retired_at), replacing `service_clients.secret_hash`. A partial unique rule allows at most two active secrets per client.

---

## E16 · Agents: roles, groups and permissions (MVP2 "i")
**Goal:** agents become first-class users of the platform, with their own identity, and every action by a person or an agent is allowed by an explicit permission, granted through roles and groups. Builds on the hand-built identity of E8; replaces MVP1's loose API keys and fixed scopes. Payment and account-security actions keep a human in the loop.

### IDENTITY-V2-E16-01 · Agent identities — M
As a user, I want to register each AI agent I use as its own identity, so I can see and control what each one does.
- **AC1:** I can register an agent with a name and description. It gets its own ID and its own credentials; API keys now belong to an agent, not directly to me.
- **AC2:** An agent acting for me gets tokens with my user as `sub` and the agent in `act` (`agent:<id>`), so every service knows both who it is for and who is acting.
- **AC3:** I can suspend or revoke an agent; its next request is refused, and tokens already issued stop within 5 minutes.
- **AC4:** Every agent action is audited with the agent's ID; the agent page shows its last activity.
- **Service:** Identity
- **API design:**
  - `GET /api/identity/v1/agents` (signed in) — My agents. → `200 {data: [Agent], next_cursor}`.
  - `POST /api/identity/v1/agents` (signed in, session only) — Register an agent. Body `{name, description?}` → `201 {agent}`.
  - `PATCH /api/identity/v1/agents/{agentId}` (signed in, session only) — Rename, suspend or reactivate. Body `{name?, description?, status?: active|suspended}` → `200 {agent}`.
  - `DELETE /api/identity/v1/agents/{agentId}` (signed in, session only) — Revoke the agent and all its keys. → `204`.
  - `POST /api/identity/v1/api-keys` gains `agent_id` (required).
- **Database design:** `identity.agents` (id, owner_id, name, description, status `active|suspended|revoked`, last_active_at, created_at, revoked_at). `identity.api_keys` adds `agent_id` → agents, delete cascades.

### IDENTITY-V2-E16-02 · Permissions and roles — M
As a user, I want to give people and agents a role instead of choosing permissions one by one, so access is simple to grant and easy to understand.
- **AC1:** Every service publishes its permissions in its contract, named `<service>:<resource>.<action>` (for example `upload:file.create`, `review:task.complete`, `payment:order.create`). Identity combines them into one catalogue.
- **AC2:** A role is a named set of permissions. Built-in roles: **Owner** (everything), **Editor** (upload, extract, review; no payment, no account security), **Viewer** (read only), **Extraction agent** (upload and extract, read reviews) and **Review agent** (propose corrections only). I can also create my own roles.
- **AC3:** Permissions marked sensitive (payment, API keys, password and sign-in methods, deleting the account or data) can never be granted to an agent's role. An agent that needs one asks for approval (`IDENTITY-V2-E16-05`).
- **AC4:** Built-in roles cannot be changed or deleted; a custom role in use cannot be deleted until it is removed everywhere.
- **Service:** Identity; every service publishes its permissions
- **API design:**
  - `GET /api/identity/v1/permissions` (signed in) — The catalogue, grouped by service, with `sensitive` marked. → `200 {data: [Permission]}`.
  - `GET /api/identity/v1/roles` (signed in) — Built-in and my custom roles. → `200 {data: [Role]}`.
  - `POST /api/identity/v1/roles` (signed in, session only) — Create a custom role. Body `{name, description?, permissions[]}` → `201 {role}`. Errors: `422 sensitive_permission_for_agent_role` when an agent role holds a sensitive permission.
  - `PATCH /api/identity/v1/roles/{roleId}`, `DELETE /api/identity/v1/roles/{roleId}` (signed in, session only). Errors: `409 role_built_in`, `409 role_in_use`.
- **Database design:** `identity.roles` (id, owner_id null for built-in, name, description, for_agents boolean, built_in boolean, created_at). `identity.role_permissions` (role_id → roles, permission, primary key (role_id, permission)).

### IDENTITY-V2-E16-03 · Workspaces and groups — L
As a user, I want to invite people and add agents to a shared workspace, organised in groups, so a team can work on the same documents with the right access each.
- **AC1:** Every user has a personal workspace; MVP1 data moves into it. I can create a shared workspace and invite people by email; an invitation expires after 7 days.
- **AC2:** In a workspace I can create groups (for example "Reviewers" or "Bookkeeping agents"), add people and agents to them, and give each group roles. A member's permissions are the union of their own roles and their groups' roles; there is no "deny" in this version.
- **AC3:** Removing someone from a group or the workspace takes effect within 5 minutes (the token lifetime), and is audited.
- **AC4:** Data created in a workspace belongs to the workspace, not to the person who created it, so it stays when a member leaves.
- **Service:** Identity (workspaces, members, groups); every service (ownership by workspace, see `SERVICEKIT-V2-E16-04`)
- **API design:**
  - `GET /api/identity/v1/workspaces`, `POST /api/identity/v1/workspaces` (signed in) — My workspaces; create one. Body `{name}` → `201 {workspace}`.
  - `POST /api/identity/v1/workspaces/{workspaceId}/invitations` (signed in, session only) — Invite by email. Body `{email, role_ids[]}` → `202`. Same answer whether or not the email has an account.
  - `POST /api/identity/v1/invitations/{token}/accept` (signed in) — Join. → `200 {workspace}`.
  - `GET|POST /api/identity/v1/workspaces/{workspaceId}/groups`, `PATCH|DELETE …/groups/{groupId}` — Manage groups. Body `{name, role_ids[]}`.
  - `PUT|DELETE …/groups/{groupId}/members/{principalId}` — Add or remove a person or an agent.
  - `DELETE …/workspaces/{workspaceId}/members/{userId}` — Remove a member.
- **Database design:** `identity.workspaces` (id, name, personal boolean, created_by, created_at). `identity.workspace_members` (workspace_id, user_id, joined_at). `identity.groups` (id, workspace_id, name, created_at). `identity.group_members` (group_id, principal_type `user|agent`, principal_id). `identity.role_assignments` (workspace_id, principal_type `user|agent|group`, principal_id, role_id). `identity.invitations` (id, workspace_id, email, role_ids, token_hash, expires_at, accepted_at).

### IDENTITY-V2-E16-05 · Approvals for agent actions — M
As a user, I want an agent to ask me before it does something sensitive, so it can be useful without being able to spend money or delete data on its own.
- **AC1:** When an agent calls an action whose permission is sensitive or that its roles do not include, it receives `202` with an approval request instead of a refusal; the request says what, for whom and why.
- **AC2:** I see the request in the app (and by email or push, `DELIVERY-V2-E14`) and approve or reject it. An approval allows that one action once; it expires after 24 hours.
- **AC3:** Payment still needs a person on Stripe's page even after approval: the agent receives a `checkout_url` for me to open.
- **AC4:** Every request, approval and rejection is audited.
- **Service:** Identity (approvals); the service template (returns the approval request)
- **API design:**
  - `POST /api/identity/v1/approvals` (service) — Create a request for a blocked agent action. Body `{agent_id, permission, resource, summary}` → `201 {approval}`.
  - `GET /api/identity/v1/approvals` (signed in) — My pending and past requests. → `200 {data: [Approval], next_cursor}`.
  - `POST /api/identity/v1/approvals/{approvalId}/approve`, `…/reject` (signed in, session only) → `200 {approval}`.
  - The agent retries its call with `Approval-Id`; the service checks it with Identity once.
- **Database design:** `identity.approvals` (id, workspace_id, agent_id, permission, resource, summary, status `pending|approved|rejected|expired|used`, decided_by, decided_at, expires_at, created_at).

### IDENTITY-V2-E16-06 · Access page — S
As a user, I want one page that shows who and what can do what in my workspace, so I can check and change access with confidence.
- **AC1:** `/account/access` lists people, agents, groups and roles in the workspace, with each agent's last activity and a revoke button.
- **AC2:** "Explain access": choose a person or agent and a permission, and see whether it is allowed and which role or group grants it.
- **AC3:** Pending approvals are listed at the top with Approve and Reject.
- **AC4:** The page is built from Identity's UI components, each usable on its own; it works from 320 to 1920 pixels wide, in light and dark mode.
- **Service:** Identity (UI components in `packages/ui-identity`), composed by the app
- **API design:**
  - `GET /api/identity/v1/workspaces/{workspaceId}/access/explain` (signed in) — Query `principal_id`, `permission` → `200 {allowed, granted_by: [{type: role|group, id, name}]}`.
- **Database design:** No new tables.
