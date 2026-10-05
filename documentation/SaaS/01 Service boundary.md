# Service boundary

The service boundary names what a hosted platform would make visible to a paying customer and what it would deliberately hide. **Every statement in this file is a requirement on a future hosted deployment, a specification rather than a description of a running system**; the section uses "must" for controls and states the verification criterion each one is judged against. The shape of the boundary is a consequence of two facts. First, the primary artefact of the platform is a *campaign*: the sequence of `sample`, `judge`, `select`, `benchmark`, and `report` stages documented in [[Architecture/02 Campaign Execution]], invoked as one bundled run rather than as individual tool calls. Second, the campaign's admissibility depends on evidence that only the customer's environment can supply, notably signed export profiles, admitted source assets, and calibrated evidence contracts.

The boundary must project three surfaces outward and hide three surfaces.

## 1. Visible surfaces

**Campaign lifecycle API.** A customer creates a campaign, uploads a `campaign.yaml`, uploads or references an antigen FASTA and an optional epitope mask, dispatches stages, monitors progress, and downloads the report bundle. Every method on this API corresponds one-to-one to a subcommand of `omniverso` documented in [[Hardware/00 Compute Topology and Job Distribution#1. Cluster roles and subcommand map]]. The API's names, parameters, and error codes are covered in [[SaaS/03 API surface]].

**Tenant management API.** A customer administrator creates seats, assigns roles, sets per-seat quotas, invalidates API keys, and reads the audit log. This surface is a separate authentication scope from the campaign API and never mixes with it. See [[SaaS/02 Multi-tenancy and identity]] for the identity model.

**Read-only artefact download.** The report `.html`, canonical `report.json`, `manifest.json`, and per-directory manifests of a completed campaign are downloadable through short-lived signed URLs bound to the tenant. The exact byte-for-byte contents match what a self-hosted campaign would produce. There is no server-side augmentation of the report; the artefact is what the customer would obtain if they ran the same campaign on their own cluster.

## 2. Hidden surfaces

**Weights, image, and platform digest.** The container image, the model weights, and the qualified platform record are all owned by the platform operator. Customers see the image digest and the platform digest as text strings inside the report; they never see the underlying files. This is analogous to Neurosnap's home-page positioning of its stack as an online bioinformatics-tools service, accessed through a web workspace and an API rather than as distributable binaries [3].

**Inter-cluster storage.** The platform runs Cluster A and Cluster B behind the boundary, and the customer never addresses either directly. Job placement is a scheduling problem for the platform (see [[SaaS/04 Job scheduling and metering]]) and the customer sees only queue depth, elapsed time, and progress.

**Third-party MCP connectors.** Tamarind exposes an *MCP Server* endpoint in its product menu [2], and Omniverso already carries an MCP boundary in [[Technical stack/00 Stack Lock#Stack Lock]]. A hosted deployment would place customer-facing MCP tools behind the same tenant scope as the campaign API and record every connector call in the tenant audit log. No connector is enabled by default; enabling one is a per-tenant decision recorded in the tenant profile.

## 3. The falsifier registry is behind the boundary, not inside the tenant

The falsifier registry is the platform's scientific spine; see [[Benchmarking/03 Falsifier registry]] for its structure. In a hosted deployment, the registry is *shared* infrastructure: every tenant sees the same registry, the same 53 falsifier ids, and the same `propertyNames.enum` in every acceptance record. A tenant cannot silently disable a falsifier because the acceptance record is signed by the platform, not by the tenant. What a tenant *can* do is present a signed export profile whose `release_disposition` field marks a specific falsifier as `feature_conditional`, `diagnostic`, or `not_applicable` for that campaign, following the state model documented in [[Benchmarking/03 Falsifier registry#Falsifier registry]].

## 4. What the platform must never do on behalf of a tenant

- It must not sign an export profile. Signing is the tenant's action, and the signature must be bound to a tenant-owned key not stored on the platform. Verification: the platform key management service refuses any signing request whose key material was minted inside the platform.
- It must not modify a `campaign.yaml` in flight. A change requires a new campaign record. The rule preserves the frozen-config semantics documented in [[Architecture/02 Campaign Execution#3. Campaign configuration]]. Verification: the campaign store enforces an object-lock on the `campaign.yaml` blob from the moment the campaign is dispatched.
- It must not propose a portfolio size. `--output-count` must be committed by the tenant before scores are inspected; the API must enforce the same pre-commit rule the TUI enforces (see [[TUI/03 State machine#4. The modal invariant]]). Verification: the score-read endpoint refuses to return score fields for a campaign whose `output_count` field is unset.
- It must not blur falsifier verdicts across tenants. A tenant sees only their own campaigns' verdicts. Verification: the per-tenant IAM in [[SaaS/02 Multi-tenancy and identity#4. Tenant isolation]] refuses a cross-tenant verdict read at the object store, not merely at the application.
- It must not reuse tenant data to improve platform models. Neurosnap publishes this posture on its home page (*we do not share data with any third parties* [3]) and Tamarind states on its home page (*You own your inputs and their derivatives, we provide the software* [1]); those citations establish that the two comparators publish a matching posture, not that the posture is universally observed. The platform's own posture is a design commitment that is enforced by: (a) tenant data prefixes are not readable by any training or evaluation pipeline (a deny-by-default IAM rule); (b) an internal review is required to add any read path that touches a tenant prefix. Verification: a linter run against the training pipeline's IAM policy refuses to build if a tenant prefix appears as a source.

## 5. Where the boundary must be enforced

The boundary must be enforced by four cumulative mechanisms; missing any one is a boundary breach.

1. **Container containment profile.** Customer campaigns must run in the containment profile documented in [[Architecture/02 Campaign Execution]]: the monitor endpoint bound to loopback only, the platform reverse-proxying to it under an authenticated path, and no non-loopback listener spawned by the workload.
2. **Kernel namespaces and per-job egress policy.** Every tenant workload must run under a Linux namespace set that isolates PIDs, filesystem mounts, and network interfaces; the mount fixture rules are inherited from [[Technical stack/00 Stack Lock#5. Build preconditions and the reproducibility smoke-test]]. Egress must be governed by a per-job egress policy that names allowed hostnames and IP ranges; cloud-metadata endpoints (imds/v1) are always denied. See [[SaaS/02 Multi-tenancy and identity#4. Tenant isolation]].
3. **Authorisation at the data layer.** The object store and the metadata database must enforce per-tenant IAM and row-level authorisation; storage prefixes are naming, not authorisation. This mechanism lives in [[SaaS/02 Multi-tenancy and identity#4. Tenant isolation]] and is required here, not restated.
4. **Tenant token scope.** The tenant token must name a single tenant identifier, a single seat identifier, and a single set of allowed API scopes. A token that names two tenants must be refused at the gateway and never reach the campaign lifecycle API.

Violating any of the four is a boundary breach; the platform's own falsifier registry (`F-PLATFORM-BOUNDARY`, a new falsifier this section proposes) refuses an admissible run under a documented breach. Verification: the acceptance suite in [[Benchmarking/11 Acceptance tests]] exercises each mechanism from every access path (tenant API, internal service, operator tool, background job) and each mechanism's negative case is a required test.

## References

1. Tamarind Bio home page, retrieved 2026-08-27 from https://www.tamarind.bio/ ; local copy under `SaaS/_evidence/tamarind_home.txt`.
2. Tamarind Bio pricing page, retrieved 2026-08-27 from https://www.tamarind.bio/pricing ; local copy under `SaaS/_evidence/tamarind_pricing.txt`.
3. Neurosnap home page, retrieved 2026-08-27 from https://neurosnap.ai/ ; local copy under `SaaS/_evidence/neurosnap_home.txt`.
