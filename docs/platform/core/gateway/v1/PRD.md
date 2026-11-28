# PRD — Gateway V1

| | |
|---|---|
| Owner | Nikhil Shrivastava |
| Status | **Draft** (28 Nov 2026), drafted by Claude Code from this version's design documents only (`CORE-V1-E0-57` AC4), for Nikhil's review |
| Epics | [`EPICS.md`](EPICS.md) |
| Decisions | [`DECISIONS.md`](DECISIONS.md) |
| Design | [`README.md`](README.md) (developer guide) and the documents it links |
| Built on | [Platform Core shared PRD](../../shared/v1/PRD.md) |

## What it is
The gateway is the platform's one address: every browser, app and agent calls `01scale.com/api/…`, and the gateway sends each request to the service that owns it.

It also turns a session cookie or an API key into a short-lived access token, so the services only ever check one kind of credential, and it combines every service's contract and MCP tools into one.

## Why it exists
| Reason | In plain terms |
|---|---|
| One address | Callers do not need to know where each service runs, and services can move without breaking anyone. |
| Services never see cookies or keys | Only a 5-minute token reaches a service, so a leak from one service is short-lived. |
| Agents discover everything at once | One OpenAPI document and one MCP server for the whole platform. |

## What is in this version
**In scope**

- Routing by path, for browsers, agents, apps and services alike
- Cookie and API key to access token; service and delegated tokens passed through
- Combined OpenAPI and MCP
- Rate limits, Origin check, request IDs
- Platform health

**Not in this version**

- Business logic or data: never
- OAuth for agents: later
- Caching responses: not planned
