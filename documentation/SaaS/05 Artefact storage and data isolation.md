# Artefact storage and data isolation

Storage in a hosted Omniverso consists of the object store that holds tenant artefacts and the metadata store that indexes them. **Every statement in this file is a requirement on a future hosted deployment, not a description of a running system**; the section uses "must" for controls and attaches a verification criterion to each one. Storage-prefix layout is naming and is called out as such wherever it appears; the enforcement that isolates one tenant's data from another's lives at the object-store IAM layer and the database row-level authorisation layer specified in [[SaaS/02 Multi-tenancy and identity#4. Tenant isolation]], not at the prefix layer alone.

## 1. Object store layout (naming, not isolation)

Every artefact must live under a tenant-scoped prefix:

```text
tenants/<tenant_id>/campaigns/<campaign_id>/<stage>/<artefact>
```

Examples:

```text
tenants/tnt-8f4a/campaigns/cmp-2a91/msa/spike-rbd/manifest.yaml
tenants/tnt-8f4a/campaigns/cmp-2a91/msa/spike-rbd/msa.a3m
tenants/tnt-8f4a/campaigns/cmp-2a91/proposals/manifest.json
tenants/tnt-8f4a/campaigns/cmp-2a91/portfolio/manifest.json
tenants/tnt-8f4a/campaigns/cmp-2a91/portfolio/INFEASIBLE_PORTFOLIO.json
tenants/tnt-8f4a/campaigns/cmp-2a91/benchmark/manifest.json
tenants/tnt-8f4a/campaigns/cmp-2a91/benchmark/fgate.json
tenants/tnt-8f4a/campaigns/cmp-2a91/reports/manifest.json
tenants/tnt-8f4a/campaigns/cmp-2a91/reports/report.html
tenants/tnt-8f4a/campaigns/cmp-2a91/reports/report.json
```

The layout must preserve the self-describing artefact-directory contract from [[Hardware/00 Compute Topology and Job Distribution#3. Artefact-directory contract]]. A tenant that downloads a full campaign must receive exactly the on-disk shape a self-hosted campaign would produce.

**The prefix is naming, not authorisation.** A worker with a shared credential, an internal service that bypasses the reverse proxy, or a caller-supplied `tenant_id` would still read across prefixes if the object store's IAM did not deny them. The IAM rules — deny-by-default, tenant-scoped, principal-derived — live in [[SaaS/02 Multi-tenancy and identity#4. Tenant isolation]] and are what actually isolate one tenant's data from another's. This file specifies the layout, not the enforcement.

## 2. Immutability

Every artefact must be content-addressed by SHA-256 at write time and stamped in the parent `manifest.json`. Once an artefact is committed, its bytes must not change. A subsequent write to the same path must be refused; a *replacement* is a new version under a new path, and the old version stays.

The rule must be enforced at two layers: the object store must use object-lock semantics with a per-object retention window, and the API must refuse `PUT` on any path that already resolves to a byte stream. A conflict returns HTTP 409 with `{"error":"artefact_immutable"}`. Verification: the acceptance suite attempts a second `PUT` to a committed path with both a tenant token and an operator credential; both must be refused, and the object store's own log must record the refusal.

## 3. Encryption

Data at rest must be encrypted with a per-tenant key hierarchy. Every tenant must have a data-encryption key that never leaves the platform's KMS boundary; every object must be encrypted with an object-scoped key wrapped by the tenant data-encryption key. Rotation of a tenant key must be a metadata-only operation; the underlying object-scoped keys must be re-wrapped, not re-derived.

Data in transit must be TLS 1.3 or higher. Older TLS versions must be refused by the gateway; the negotiation error must be visible in the tenant audit log. Verification: an integration test attempts a TLS 1.2 handshake and asserts that the gateway refuses before the request line is sent.

## 4. Data classes

Three classes of data cross the boundary:

| Class | Origin | Isolation model | Retention |
|---|---|---|---|
| Customer inputs (antigen FASTA, epitope mask, `campaign.yaml`) | tenant | tenant-scoped prefix, per-tenant encryption | until customer deletion, minimum retention 30 days after `EXPORTED` |
| Campaign outputs (proposals, judged, portfolio, benchmark, reports) | platform | tenant-scoped prefix, per-tenant encryption | until customer deletion, minimum retention 30 days after `EXPORTED` |
| Platform manifests (image digest, platform digest, weights digest) | platform | shared, immutable, integrity-hashed | permanent |

Neurosnap states unlimited data storage on every subscription tier [1] and Tamarind's Free tier is also stated as unlimited job data storage [2]. Those observations establish only that the two named comparators offer unlimited storage under their published tiers; they do not establish that any platform must do the same. Whether Omniverso adopts the same posture is a commercial decision recorded elsewhere; the storage layout does not depend on which tier the tenant is on.

## 5. Confidentiality posture

Two design commitments follow the same posture the comparators publish; the citations establish only what the two comparators say publicly, not that any platform inherits those claims by default.

- Customer data must not be shared with third parties. Neurosnap publishes this claim on its home page [1]; Omniverso must adopt the same posture and enforce it by the training-pipeline IAM rule described in [[SaaS/01 Service boundary#4. What the platform must never do on behalf of a tenant]] and the connector-refusal rule in §7 below. Verification: a static analysis of the training pipeline's IAM policy refuses to build if a tenant prefix appears as a source.
- Customer IP must remain customer-owned. Tamarind publishes this posture on its home page as *You own your inputs and their derivatives, we provide the software* [3]; Omniverso must adopt the same posture and enforce it by contract and by the training-pipeline rule above. Verification: the platform's terms of service explicitly disclaim any claim over customer inputs or derivatives.

Both commitments are load-bearing for a hosted Omniverso serving pharmaceutical customers, because a customer that cannot certify sole ownership of the outputs of a design campaign cannot use the outputs to enter a preclinical programme.

## 6. Deletion

A tenant admin must be able to request deletion of a campaign after the minimum retention window has elapsed. Deletion is a single API call:

```text
DELETE /v1/campaigns/{id}
```

The endpoint must return HTTP 202 and enqueue a deletion job. The job must remove every object under the campaign prefix, record the manifest hash of every deleted object in the tenant audit log, and mark the campaign record as `deleted`. A campaign in `deleted` state must not be re-created; the campaign id is retired for the tenant. The platform must not keep hidden backups of customer data past the retention window. Verification: the deletion job's completion writes a signed record naming the retention policy that applied, the count of removed objects, and the count of removed backup copies; an internal auditor reads that record on request from the tenant admin.

## 7. Data-processing boundary

Every tenant's data must be processed exclusively by the platform's own workers in the platform's own containers. The rule is a subset of the *no third-party sharing* posture of §5 and covers the specific case of an MCP connector. A connector call that would send tenant data to a third-party endpoint must be refused unless the tenant has explicitly enabled that connector in the tenant profile. Verification: the MCP gateway rejects any tool call whose destination hostname is not on the tenant's enabled-connector list; the rejection is written to the tenant audit log with a `denied_reason=connector_not_enabled` marker.

## References

1. Neurosnap home page, retrieved 2026-08-27 from https://neurosnap.ai/ ; local copy under `SaaS/_evidence/neurosnap_home.txt`.
2. Tamarind Bio pricing page, retrieved 2026-08-27 from https://www.tamarind.bio/pricing ; local copy under `SaaS/_evidence/tamarind_pricing.txt`.
3. Tamarind Bio home page, retrieved 2026-08-27 from https://www.tamarind.bio/ ; local copy under `SaaS/_evidence/tamarind_home.txt`.
