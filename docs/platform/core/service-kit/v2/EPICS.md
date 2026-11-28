# Service kit V2 — Epics and stories

Requirements: [`PRD.md`](PRD.md). Decisions: [`DECISIONS.md`](DECISIONS.md). Naming: `CORE-V1-E0-55`. Moved here by `CORE-V1-E0-57` (28 Nov 2026) from the Platform Core V2 epics file; content unchanged. Size, in person-days for a human team including tests, review and QA: S ≈ 3, M ≈ 8, L ≈ 15.

---

## E16 · Permission checks in every service
**Goal:** the service template checks permissions for every service.

### SERVICEKIT-V2-E16-04 · Permission checks in every service — L
As the owner, I want every service to check permissions the same way, so roles and groups mean the same thing everywhere.
- **AC1:** Access tokens carry the workspace and the caller's effective permissions in it (or a reference the service resolves and caches). The service template's `requirePermission("review:task.complete")` replaces scope checks in every endpoint.
- **AC2:** Records are owned by the workspace (`owner_id` becomes the workspace ID). A record in another workspace still answers `404`; a record in my workspace without the permission answers `403 permission_denied` naming the missing permission.
- **AC3:** Every audit event records the person, the acting agent if any, the workspace and the role that allowed it.
- **AC4:** A migration moves every MVP1 record to its owner's personal workspace with no change for the user; each service migrates only its own schema.
- **Service:** Service template, then every service
- **API design:** No new endpoints. Every endpoint's spec names its permission instead of its scope; `403 permission_denied` is added to the shared error codes.
- **Database design:** In every service, `owner_id` refers to a workspace (still a plain ID, no cross-schema key); audit events add `workspace_id` and `role_id`.
