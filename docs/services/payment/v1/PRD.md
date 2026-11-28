# PRD — Payment V1

| | |
|---|---|
| Owner | Nikhil Shrivastava |
| Status | **Draft** (28 Nov 2026), drafted by Claude Code from this version's design documents only (`CORE-V1-E0-57` AC4), for Nikhil's review |
| Epics | [`EPICS.md`](EPICS.md) |
| Decisions | [`DECISIONS.md`](DECISIONS.md) |
| Design | [`README.md`](README.md) (developer guide) and the documents it links |
| Built on | [services shared PRD](../../shared/v1/PRD.md), [Platform Core shared PRD](../../../platform/core/shared/v1/PRD.md) |

## What it is
Payment is the platform service that takes a one-time payment for something an app sells. In DocFlow it is the step where a person pays before downloading the results.

An app's server asks for an order with a price; Payment returns the address of Stripe's own checkout page, where the person pays. Card details never touch 01scale.

Stripe's signed message, not the person's browser, is what marks an order paid. Payment then tells the app, and the app unlocks what was bought. Version 1 runs in Stripe's test mode only.

## Why it exists
| Reason | In plain terms |
|---|---|
| One trusted record of who paid for what | Apps check the order's status before unlocking anything, instead of each talking to Stripe. |
| Prices are never set by a browser | Only an app's server can create an order, so nobody can change a price in their browser. |
| Charged once, even when things repeat | Clicking twice, a repeated Stripe message or a retried request never creates a second order or charge. |
| No card data to protect | Stripe's hosted page takes the card, which keeps 01scale out of most of the card-security rules. |

## What is in this version
**In scope**

- One-time payment for one item, in USD, through Stripe Checkout in test mode
- Reuse the open checkout page when Pay is clicked again
- Mark orders paid, expired or failed from Stripe's signed events, once each
- Tell the app when an order changes
- List a person's orders; keep them, anonymized, if the account is deleted

**Not in this version**

- Saved cards and one-tap payment: `PAYMENT-V2-E13`
- Paying for a batch of documents: `PAYMENT-V2-E13-04`
- Refunds: not designed
- Live (real-money) payments: not planned for the portfolio
- Currencies other than USD
