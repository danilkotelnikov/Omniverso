# API surface

The API is JSON over HTTPS, versioned by URL prefix. Two independent scopes exist: a **campaign lifecycle API** at `/v1/campaigns/…` and a **tenant management API** at `/v1/tenants/…`. Tokens are minted for one scope or the other and never both. This is a hard rule, not a convention; the gateway refuses a token that presents both.

The surface is intentionally narrow. Every operation maps one-to-one to an object or a subcommand documented in [[Hardware/00 Compute Topology and Job Distribution]] and [[Architecture/02 Campaign Execution]].

## 1. Authentication

Every request carries an `X-API-KEY` header. A missing or malformed header returns HTTP 401 with `{"error":"unauthenticated"}`. A key that is present but revoked, expired, or scope-mismatched returns HTTP 403 with `{"error":"forbidden","reason":"…"}`. The header name matches the one Neurosnap publishes in its API documentation [1], which minimises the chance of a customer's existing SDK using an incompatible header.

Rate limits are per tenant and per second, expressed as a token-bucket. Exceeding a bucket returns HTTP 429 with a `Retry-After` header naming the seconds until the next token replenishes. Rate limits are documented separately in [[SaaS/04 Job scheduling and metering#5. Rate limits]].

## 2. Campaign lifecycle API

Endpoints under `/v1/campaigns/` follow the state machine documented in [[TUI/03 State machine]]. Every endpoint that would change state is idempotent under a client-supplied `Idempotency-Key` header; a repeated call with the same key returns the original response instead of dispatching again.

| Method | Path | Purpose |
|---|---|---|
| `POST` | `/v1/campaigns` | Create a campaign. Body: `campaign.yaml` fields. Returns `{"campaign_id":"…","state":"DEFINED"}`. |
| `GET` | `/v1/campaigns/{id}` | Read the campaign record and its current state. |
| `PUT` | `/v1/campaigns/{id}/inputs/antigen` | Upload the antigen FASTA. Only allowed while state is `DEFINED`. |
| `PUT` | `/v1/campaigns/{id}/inputs/epitope-mask` | Upload the epitope mask JSON. |
| `POST` | `/v1/campaigns/{id}/msa` | Dispatch the Cluster-A `msa` step. Returns `{"job_id":"…"}`. |
| `POST` | `/v1/campaigns/{id}/sample` | Dispatch `sample`. |
| `POST` | `/v1/campaigns/{id}/judge` | Dispatch `judge`. |
| `POST` | `/v1/campaigns/{id}/select` | Dispatch `select`. Body: `{"output_count": <positive integer>}`. The value is committed before any candidate score is returned to the caller; requests that omit `output_count` are refused. |
| `POST` | `/v1/campaigns/{id}/benchmark` | Dispatch `benchmark`. |
| `POST` | `/v1/campaigns/{id}/report` | Dispatch `report`. |
| `GET` | `/v1/campaigns/{id}/jobs/{job_id}` | Read progress and the latest telemetry snapshot for one job. |
| `GET` | `/v1/campaigns/{id}/artifacts` | List downloadable artefacts under the campaign, with per-file SHA-256 hashes. |
| `GET` | `/v1/campaigns/{id}/artifacts/{path}` | Download one artefact via a short-lived signed URL. |
| `POST` | `/v1/campaigns/{id}/export-profile` | Register a tenant-signed export profile against the campaign. Body carries the profile id, the signature, and the signing key digest. |
| `DELETE` | `/v1/campaigns/{id}` | Delete a campaign. Only allowed after `EXPORTED` or `INFEASIBLE_PORTFOLIO`, and only after a 30-day retention window. |

## 3. Response conventions

Every response is UTF-8 JSON with a top-level object. Errors carry `error` (a short machine-readable code) and `reason` (a human-readable string). The two are stable: the code never changes for a given failure mode, and the string is added to the code, never substituted for it.

Timestamps are ISO 8601 in UTC with a `Z` suffix. Byte counts are integers; sizes named in the API are always bytes, never a formatted unit.

## 4. What the API refuses

- A `POST /v1/campaigns/{id}/select` without a positive integer `output_count`. This is the pre-commit rule; see [[TUI/03 State machine#4. The modal invariant]].
- Any state transition that skips a stage. `sample` before `msa`, `judge` before `sample`, `select` before `judge`, `benchmark` before `select`, `report` before `benchmark`. The API returns HTTP 409 with `{"error":"invalid_state","reason":"campaign is in <state>, dispatching <action> is not allowed"}`.
- A `POST` that would mutate a campaign in `EXPORTED` or `INFEASIBLE_PORTFOLIO`. These states are terminal; see [[TUI/03 State machine#1. States]].
- A download of an artefact whose SHA-256 does not match the manifest-recorded hash. The API returns HTTP 500 with `{"error":"artefact_hash_mismatch","reason":"…","artefact":"…"}` and refuses to serve the byte stream. This is the same integrity rule the TUI enforces in [[TUI/02 Screen wireframes#7. Export]].
- A token whose scope does not include the endpoint. HTTP 403 with the exact scope required.

## 5. Tenant management API

Endpoints under `/v1/tenants/{tenant_id}/…` are covered by a separate token scope and are documented briefly here.

| Method | Path | Purpose |
|---|---|---|
| `GET` | `/v1/tenants/{id}` | Read tenant profile and quota. |
| `GET` | `/v1/tenants/{id}/seats` | List seats. |
| `POST` | `/v1/tenants/{id}/seats` | Add a seat. |
| `PATCH` | `/v1/tenants/{id}/seats/{seat_id}` | Change a seat's role or quota. |
| `DELETE` | `/v1/tenants/{id}/seats/{seat_id}` | Remove a seat and immediately revoke its keys. |
| `GET` | `/v1/tenants/{id}/keys` | List keys minted under the tenant. |
| `POST` | `/v1/tenants/{id}/keys` | Mint a key. |
| `DELETE` | `/v1/tenants/{id}/keys/{key_id}` | Revoke a key. |
| `GET` | `/v1/tenants/{id}/audit` | Read the tenant audit log. |

## 6. OpenAPI schema

A machine-readable OpenAPI 3.1 schema for both scopes is a required build artefact of the platform. It sits under `platform/api/openapi.yaml` (or the equivalent path in the deployed image) and its SHA-256 is recorded in every campaign's `manifest.json`, alongside the platform digest.

## References

1. Neurosnap home page, retrieved 2026-08-27 from https://neurosnap.ai/ ; local copy under `SaaS/_evidence/neurosnap_home.txt` (example call uses `X-API-KEY` header).
