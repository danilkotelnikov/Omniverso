# Multi-tenancy and identity

Multi-tenancy is what a hosted platform would have to build to serve more than one paying customer without leaking data, compute, or credit between them. **Every statement in this file is a requirement on a future hosted deployment, not a description of a running system.** The section uses "must" for every control and attaches a verification criterion to each one; the reconciliation record `.omniverso/reconciliation/02-Multi-tenancy-and-identity.md-2026-08-27T04-57-05.json` (Sol, gpt-5.6-sol high, 2026-08-27) drove the rewrite from a description-tense first draft into the normative form below.

The claim that tenants cannot leak *compute or credit* is scoped narrowly: it depends on scheduler admission, cgroup enforcement, GPU allocation, and per-tenant metering that are specified in [[SaaS/04 Job scheduling and metering]]. This file specifies only the identity plane and the storage-authorisation plane; the compute-fairness plane is cross-referenced there.

## 1. Tenants, seats, and roles

A **tenant** is the billing and administrative unit. A tenant owns campaigns, evidence bundles, API keys, and audit log entries. Every stored artefact must carry a `tenant_id` at creation that is derived from the authenticated principal on the request that created it. The `tenant_id` must never be read from a request body, from a queue message, from a filename, or from any caller-supplied value. Verification: an authorisation-layer test suite runs each write endpoint with a mismatched `tenant_id` in the body and asserts that the write is rejected before storage is touched.

A **seat** is an individual user account inside a tenant. A seat has a login identity, a role, and a per-seat quota. A seat cannot exist outside a tenant. Verification: the seat-creation API rejects any request that does not resolve a `tenant_id` from an authenticated session.

A **role** determines the scope of API tokens a seat can mint. Four roles are defined:

| Role | Can run campaigns | Can sign export profiles | Can manage seats | Can read audit log |
|---|---|---|---|---|
| `viewer` | no | no | no | for own actions only |
| `scientist` | yes | no | no | for own actions only |
| `signer` | yes | yes | no | for own actions only |
| `admin` | no (by construction — signing separated from admin) | no | yes | tenant-wide |

**Role separation, not dual control.** The four-role split is *role separation*: no single seat can both administer other seats and sign an export profile. It is **not** dual control. A tenant that requires dual control — that is, an export whose approval is provided by two independently authenticated humans — must use the platform's two-person export-approval flow (see [[Guidelines/03 The reviewer]]), which requires two distinct authenticated principals whose approvals are signed by their own hardware-bound tokens. Allocating both a `signer` and an `admin` seat to the same person does *not* satisfy that requirement; the two seats are two audit identities on one human. Verification: the export-approval endpoint refuses a second approval whose bound WebAuthn credential id matches the first approval's.

## 2. Identity provider integration

The identity plane must support three integration modes; the choice is per-tenant, not per seat.

**Password login (default).** Every seat has an email and a password by default. When SSO is not configured for the tenant, password login must be MFA-protected (WebAuthn or TOTP; MFA required, not offered) and must be the primary login path.

**OpenID Connect (OIDC) single sign-on.** A tenant with an OIDC IdP configures a discovery URL, a client id, and a client secret. Seat provisioning must become just-in-time on first successful login; a role must be pre-set by an admin or the seat must land as `viewer`. Verification: a JIT-provisioned seat with no admin pre-assignment has zero effective scopes on its first API call.

**SAML 2.0 single sign-on.** A SAML profile must carry: (a) the IdP metadata URL or an equivalent locally-pinned metadata document; (b) the IdP entity id; (c) the platform's own SP entity id and Assertion Consumer Service URL; (d) at least one active signing certificate for the IdP with a documented rollover procedure (two overlapping certificates during rollover); (e) an attribute mapping from SAML attributes to the platform's seat identity and role; (f) an audience restriction that names the platform's SP entity id; (g) a recipient/destination restriction that names the ACS URL; (h) replay prevention via `InResponseTo` binding for SP-initiated flows and via `NotOnOrAfter` plus a per-response id set for IdP-initiated flows; (i) a clock-skew tolerance no wider than five minutes. Signature validation must require a certificate that appears in the pinned metadata; assertions that fail any of the above must be refused before the response is used to establish a session. Verification: the SAML integration test suite includes a replayed assertion, an assertion with a wrong `Destination`, an assertion signed by a certificate not in the pinned metadata, and an assertion older than the clock-skew tolerance; each is rejected.

**Break-glass, not password fallback.** SSO-enrolled tenants do not retain per-seat password login as a permanent fallback: a permanent password path outside the IdP defeats the tenant's centralised suspension, conditional-access, and phishing-resistant MFA policies. Instead, the platform must issue exactly one **break-glass account** per-tenant on request. The break-glass account (i) is MFA-protected with a hardware-bound credential distinct from the IdP's; (ii) has a time-limited activation window that defaults to four hours and is bounded above by the tenant profile; (iii) alerts the tenant admin and the platform on-call at activation and at every action while active; (iv) writes every action to the audit log with a distinct `principal_type=break_glass` marker; (v) is disabled by the tenant on rotation of the underlying credential. Verification: an activation event without a paired alert record fails the acceptance suite.

## 3. API keys

An API key is a bearer token issued to a specific seat, bound to a single scope set, and revocable independently of the seat's login credentials. The token format is prefixed by `omn_` and a two-character tenant environment tag (`_p_` for production, `_s_` for staging), so a token pasted into a public repository is trivially greppable.

Keys have three properties that never change after issuance: the tenant id, the seat id, and the scope set. Expiry can be shortened by an admin but never extended. A rotated key must be issued as a new token with an overlap window during which both tokens are accepted; the overlap defaults to seven days and is bounded by the tenant profile.

Neurosnap's public API uses an `X-API-KEY` header for authentication [2]. The Neurosnap page shows what Neurosnap does; it does not by itself establish that any other platform must adopt the same header. The design decision to use the same name is a local one and its justification here is limited to: (i) it is a header name that does not collide with the `Authorization` header some tenants reserve for a reverse-proxy handshake, and (ii) it is greppable in access logs. Access logs must redact the header value, not the header name; the token value must never appear in a log line, a URL, an error message, a trace span, an exception body, or a support export.

Every access-log line, trace, and support export that includes a request must strip the `X-API-KEY` header value at the ingress layer, before the log line is emitted. Verification: a fuzzing test replays known API keys through every endpoint and greps the platform's own log stream for the key value; a match fails the acceptance suite.

## 4. Tenant isolation

Isolation must be enforced at every layer below; storage prefixes are naming, not authorisation, and are called out as such wherever they appear.

**Authorisation at the data layer.**

- The object store must enforce per-tenant IAM: each write path resolves the writer's authenticated principal to a `tenant_id`, and the IAM policy is deny-by-default and scoped to the tenant's prefix. Verification: a signed request for a valid object path under `tenants/<other_tenant_id>/…` from a worker whose principal resolves to a different tenant is denied by the store, not by the application.
- The metadata database must enforce per-tenant row-level authorisation. Every table that carries tenant-owned rows has a `tenant_id` column that is set by a database trigger from the request's session context; every `SELECT`, `UPDATE`, and `DELETE` on such tables must be filtered by a policy that binds `tenant_id` to the session principal. Verification: an application-level bug that omits the `WHERE tenant_id = :tid` clause returns zero rows for another tenant's data, not the other tenant's data.
- Worker jobs must run under **per-job workload credentials** minted from the platform's identity service at job dispatch: short-lived (job wall-clock plus a small grace), scoped to the writing paths listed in the job's manifest, and revoked automatically at job exit or timeout. Verification: a captured worker credential replayed after job exit returns HTTP 401 from the store.
- Cloud metadata endpoints (`169.254.169.254`, imds/v1) must be blocked at the pod egress firewall of every worker; SSRF against the metadata service is a documented threat and the block is a specific control, not a byproduct of a generic egress rule. Verification: a job that attempts a `GET` to `169.254.169.254` fails at the socket level and the attempt is logged.
- Presigned URLs for object store access, if used, must be minted with the workload credential above, not with a shared service credential; a presigned URL that outlives its minting credential must be refused by the store, not merely by the application.

**Authorisation at the compute layer.**

- Each campaign job must run under a Linux user namespace whose UID range is tenant-scoped, with the mount allow-list restricted to paths under the tenant's storage prefix. See [[Technical stack/00 Stack Lock#5. Build preconditions and the reproducibility smoke-test]]. This control isolates local processes; it does not on its own isolate data.
- Every worker's egress must be governed by a per-job egress policy that names, by hostname and by IP-block, the destinations the worker is allowed to reach. Cross-tenant destinations are always denied. Verification: a worker that resolves a destination outside its policy fails DNS at the local resolver.
- Service-to-service calls between platform components must be authenticated by mutual TLS with per-service SPIFFE identities and must carry the propagating `tenant_id` in a signed request context that the callee verifies; a callee that receives a mismatched `tenant_id` must fail closed. Verification: a component that omits the signed context on an outbound call is refused by every other component.
- GPU memory and host caches must be isolated by job. A GPU that a completed job used must be wiped between assignments; the wipe procedure and its verification live in [[Hardware/01 NVIDIA Training and Inference Qualification]]. Verification: a residual-memory probe run at job start reads zeros or the platform's fill pattern, never another tenant's residue.

**Compute-fairness cross-reference.** Admission control, per-tenant concurrency caps, GPU allocation, storage quotas, and rate limits — the noisy-neighbour surface — are specified in [[SaaS/04 Job scheduling and metering]]. This file does not restate those rules; it names them here so that the opening claim about "compute or credit" is bound to the module that specifies the enforcement.

**Audit trail.** Every API call, every key mint, every seat provisioning, every artefact download, and every break-glass activation must write one record to a tenant-scoped audit log. The audit log must be tamper-evident, not merely append-only: every batch of records is chained by a Merkle hash whose root is signed daily by a platform-scoped audit key held in a hardware key module and published to the tenant admin as an inclusion proof. A retention job that removes records must itself sign a redaction record naming the retention policy that was invoked and the sequence of removed record ids. Records that carry raw sequences, credential values, or authentication headers must strip those values at write time; the stripped fields are hashed with a per-tenant pepper for later matching without revealing the value. Verification: a written record's Merkle proof is checked at every tenant admin read; a proof failure surfaces to the tenant admin and the platform on-call, not silently.

## 5. What tenant administrators cannot do

The list below is a set of platform-wide policies enforced at the authorisation layer of every internal service, background job, and operator tool, not merely the absence of an API endpoint. Endpoint absence is not enforcement; the same rule must hold for a database credential, an operator's kubectl session, and a future endpoint.

- Read another tenant's campaigns or artefacts. Enforced by the deny-by-default IAM on the object store and the row-level authorisation on the database (see §4).
- Change a signed export profile after signing. Enforced by object store object-lock on the profile's content-addressed path plus a database CHECK constraint on the profile row.
- Modify a tenant-scoped audit log. Enforced by tamper-evident chaining (§4). A platform operator with database write access still leaves a broken Merkle chain that the next tenant admin read surfaces.
- Assign the `signer` role to themselves; the assignment must be made by a different admin, and a tenant with only one admin cannot self-elevate to `signer`. Enforced at the role-mutation endpoint and separately by a database trigger on the role table.
- Disable the platform-scoped falsifier registry for their tenant (see [[SaaS/01 Service boundary#3. The falsifier registry is behind the boundary, not inside the tenant]]).

Each of these rules is covered by a negative test in the platform's acceptance suite (see [[Benchmarking/11 Acceptance tests]]) that exercises the rule from every access path the platform admits: tenant API, internal service, database credential, operator tool, and background job. A negative test whose failure would silently succeed against one of those paths is itself a defect.

## References

1. Tamarind Bio pricing page, retrieved 2026-08-27 from https://www.tamarind.bio/pricing ; local copy under `SaaS/_evidence/tamarind_pricing.txt`.
2. Neurosnap home page, retrieved 2026-08-27 from https://neurosnap.ai/ ; local copy under `SaaS/_evidence/neurosnap_home.txt` (documents `X-API-KEY` header in the example `POST https://neurosnap.ai/api/job/submit/<tool>`).
