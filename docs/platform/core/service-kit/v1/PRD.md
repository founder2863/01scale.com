# PRD — Service kit V1

| | |
|---|---|
| Owner | Nikhil Shrivastava |
| Status | **Draft** (28 Nov 2026), drafted by Claude Code from this version's design documents only (`CORE-V1-E0-57` AC4), for Nikhil's review |
| Epics | [`EPICS.md`](EPICS.md) |
| Decisions | [`DECISIONS.md`](DECISIONS.md) |
| Design | [`README.md`](README.md) (developer guide) and the documents it links |
| Built on | [Platform Core shared PRD](../../shared/v1/PRD.md) |

## What it is
The service template is what every 01scale platform service starts from, so each new service is mostly copying and all of them behave the same way.

It gives a service its health check, its contract and MCP tools, access-token checks, one error format, audit, idempotency, paging, signed events in and out, and safe calls to other services. The service adds only its own endpoints and tables.

## Why it exists
| Reason | In plain terms |
|---|---|
| Learn the rules once | A developer or an agent who has used one service can use them all. |
| Security is not optional | Token checks, audit and the boundary check are in the template, so no service forgets them. |
| Independent releases | Each service has its own pipeline and deploys alone; the template is the only thing they share. |
| Nothing lost between services | The outbox and inbox make events reliable without a message broker. |

## What is in this version
**In scope**

- Health, OpenAPI and MCP endpoints
- Audit, idempotency, outbox and inbox tables in every schema
- Token checks, errors, paging, request IDs, logs, service calls
- Per-service pipelines and the boundary check (SERVICEKIT-V1-E0-03, SERVICEKIT-V1-E0-07)

**Not in this version**

- A message queue (SQS): MVP2, where a second consumer needs one
- OAuth for agents: later
- The eval harness: Extraction's (EXTRACTION-V1-E0-04)
