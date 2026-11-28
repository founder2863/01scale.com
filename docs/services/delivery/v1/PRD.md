# PRD — Delivery V1

| | |
|---|---|
| Owner | Nikhil Shrivastava |
| Status | **Draft** (28 Nov 2026), drafted by Claude Code from this version's design documents only (`CORE-V1-E0-57` AC4), for Nikhil's review |
| Epics | [`EPICS.md`](EPICS.md) |
| Decisions | [`DECISIONS.md`](DECISIONS.md) |
| Design | [`README.md`](README.md) (developer guide) and the documents it links |
| Built on | [services shared PRD](../../shared/v1/PRD.md), [Platform Core shared PRD](../../../platform/core/shared/v1/PRD.md) |

## What it is
Delivery is the platform service that sends messages to users on an app's behalf. In DocFlow it sends the email that confirms a payment and links back to the results.

An app's server names the user, a template and the template's values; Delivery looks up the user's verified address, fills the template, sends it through Resend and retries if sending fails. Apps never handle email addresses.

In this module the downloads themselves and the success page belong to the DocFlow app: it checks that the order is paid and hands out a 5-minute link to the file. Delivery's part is the email.

## Why it exists
| Reason | In plain terms |
|---|---|
| One way to reach a person | Every app sends through the same service, with the same templates, retries and records, and MVP2 adds SMS and push behind the same request. |
| Addresses stay in Identity | Apps pass a user ID, never an email address, so personal data is not copied around the platform. |
| Sent once, by the server | Emails are triggered by verified server events and an idempotency key, so a repeated event or a closed browser never duplicates or loses one. |
| Trustworthy mail | Fixed templates, links that can only point at 01scale.com, and a verified sending domain keep the email out of spam and out of phishing. |

## What is in this version
**In scope**

- Send the `order_paid` email, in plain text and HTML, through Resend
- Look up the verified address at send time
- Retry 3 times with backoff, then record the failure and announce it
- Show a person the status of their messages
- Cancel and delete a deleted account's messages

**Not in this version**

- The success page and secure downloads: the DocFlow app (`DOCFLOW-V1-E7-01`, `DOCFLOW-V1-E7-02`), designed with the DocFlow app shell
- SMS, push and notification preferences: `DELIVERY-V2-E14`
- Marketing email: not planned
