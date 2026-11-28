# PRD — Identity V1

| | |
|---|---|
| Owner | Nikhil Shrivastava |
| Status | **Draft** (28 Nov 2026), drafted by Claude Code from this version's design documents only (`CORE-V1-E0-57` AC4), for Nikhil's review |
| Epics | [`EPICS.md`](EPICS.md) |
| Decisions | [`DECISIONS.md`](DECISIONS.md) |
| Design | [`README.md`](README.md) (developer guide) and the documents it links |
| Built on | [services shared PRD](../../shared/v1/PRD.md), [Platform Core shared PRD](../../../platform/core/shared/v1/PRD.md) |

## What it is
Identity is the platform service that answers one question for every other service and app: who is making this request?

In version 1 it does not store passwords or show a login form itself. It sends the user to AWS Cognito's hosted sign-in page, and when Cognito sends them back it creates a 01scale user and a 01scale session.

It then issues short-lived access tokens that every other service can verify on its own, so no other service ever handles a password, a cookie or a Cognito token. Identity's later parts have their own documents: [account management](account/README.md) and [service access](service-access/README.md).

## Why it exists
| Reason | In plain terms |
|---|---|
| One place for sign-in | Upload, Extraction, Review, Payment and Delivery must not each build login. They trust one token from Identity. |
| Passwords are not our problem yet | Cognito handles sign-up, email verification, password rules and password reset. Version 1 consumes that instead of rebuilding it. |
| The provider can be replaced | Cognito is used only through the open standard OIDC. Version 2 swaps in hand-built passwordless login behind the same endpoints, and no app or service changes. |
| Apps stay simple | An app needs one link to sign a user in and one call to learn who they are. |

## What is in this version
**In scope**

- Sign up with email and password, with the email verified by a code (on Cognito's page)
- Sign in and sign out
- Forgot and reset password (on Cognito's page)
- A 01scale session kept in a secure cookie
- Short-lived access tokens for the other services, and the public keys to verify them
- An audit record of every sign-up, sign-in, sign-out and failed sign-in

**Not in this guide**

- Account page, change password from the account page, delete account (the Account management module)
- API keys for AI agents (story IDENTITY-V1-E1-10)
- A branded sign-in page at auth.01scale.com (pending story IDENTITY-V1-E1-07)
- Sign in with Google (pending story IDENTITY-V1-E1-08)
- Two-step verification
- Magic links, passkeys and anything else from version 2
