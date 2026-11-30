# @01scale/ui-identity changelog

## 0.3.1 — 23 Nov 2026

- Uses `@01scale/ui-core` 0.1.2 (themes can be set on any element).

## 0.3.0 — 23 Nov 2026 (IDENTITY-V1-E1-09)

- New: AccountDetails, PasswordChangeButton, DeleteAccountDialog and ApiKeysManager. The client adds optional getMe, startPasswordChange, deleteAccount, listApiKeys, createApiKey and revokeApiKey.
- Each is shown live, in each of its states, on its module's UI Components section.

## 0.2.1 — 22 Nov 2026

- Uses `@01scale/ui-core` 0.1.1 (a wide tab panel no longer widens the page).

## 0.2.0 — 22 Nov 2026 (CORE-V1-E0-19 AC5)

- New: SessionProvider and useSession(), SignOutButton, RequireSignIn and SignInError. The client adds getSession, loginUrl and an optional navigate.
- Every component is shown live, in each of its states, on its module's UI Components section.

## 0.1.0 — 22 Nov 2026

- First components, as designed in `docs/services/identity/v1/UI-COMPONENTS.md`, built on `@01scale/ui-core` 0.1.0. First used by the DocFlow V1 clickable prototype; the Identity service itself is not built yet, so the app supplies a mock client.
