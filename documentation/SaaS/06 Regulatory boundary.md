# Regulatory boundary

The regulatory boundary names what a hosted Omniverso must *not* claim under law and what it must be able to demonstrate to a customer, an auditor, or a regulator. **Every statement in this file is a requirement on a future hosted deployment, not a description of a running system.** The section uses "must" for controls and attaches a verification criterion to each one where a mechanical check is available.

The claim strength is deliberately weak. Regulatory framing is jurisdiction-specific and moves faster than any documentation set. Every claim below is a *design intent*, not a legal opinion. A tenant that requires a legal opinion consults counsel; the platform provides evidence, not the opinion.

## 1. Platform posture

A hosted Omniverso is a research computational-biology platform whose outputs feed *downstream* wet-lab, regulatory-affairs, and CMC work under the customer's own quality system. Its regulatory posture excludes medical-device status, clinical laboratory information system status, and any role as a validated component of a GxP pipeline; the terms of service and the ingest layer enforce this by refusing clinical annotations at admission (see §4). The two named comparators publish a comparable non-regulated posture: Neurosnap's stated purpose is *Powering Discovery Across Biology, Chemistry & Materials* [1] and Tamarind's is *AI Infrastructure for Biotech R&D* [2]; neither claims a regulated-device status. Those citations establish only what the two comparators publicly say; Omniverso's own posture is a design commitment enforced by the mechanisms named above.

## 2. What the platform must be able to demonstrate

Three attestations are within scope and are the minimum an enterprise customer will ask for.

**SOC 2 Type II.** The platform must complete a yearly SOC 2 Type II audit of the security, availability, confidentiality, and integrity controls. Tamarind publishes a SOC 2 posture on its home page (*hosted on our SOC 2 compliant, secure cloud* [2]); that citation establishes only that Tamarind publishes such a posture. Omniverso must commit to the same audit cadence and provide the report to the tenant under NDA on request. Verification: an internal control-inventory review runs quarterly; a missing yearly audit is a governance finding, not a technical one.

**ISO/IEC 27001 information-security management.** The platform must operate a certified information-security management system covering the platform infrastructure and the tenant-management processes. Certification is optional in the first commercial year and required for the enterprise tier by year two.

**Penetration test summary.** A third-party penetration test must be commissioned at least once per year. The summary (not the full report) must be available to tenants on request.

## 3. Data residency

Data residency is deferred. A single-region hosted Omniverso is admissible for the first commercial phase; a multi-region deployment is a separate engineering programme. When multi-region becomes real, three facts must be true before a tenant is offered a region choice:

1. The tenant's `campaign.yaml`, all inputs, all outputs, all manifests, and every entry in the tenant audit log are stored only in the tenant-chosen region.
2. Compute for the tenant's campaigns runs only in the tenant-chosen region.
3. The tenant can show (2) through the platform digest: the digest is region-bound at qualification time and every campaign's report names the qualifying region.

Until (1), (2), and (3) are all in place, the tenant profile does not include a region field, and the platform does not advertise a multi-region posture.

## 4. Sensitive customer data

An antigen sequence or an epitope mask may be commercially sensitive even when it does not identify a natural person. The platform's default posture treats every customer sequence as commercially sensitive and encrypts, isolates, and audits it as described in [[SaaS/05 Artefact storage and data isolation]]. Data identifying a natural person is out of scope: the platform does not accept, store, or process such data as part of a campaign, and the API refuses uploads that carry patient identifiers, sample identifiers, or clinical annotations by rejecting any FASTA header that resembles a known identifier pattern.

The last sentence is a design intent, not a mechanically verifiable claim; a comprehensive detector is out of scope. What the platform commits to is:

- The API's upload endpoints strip standard identifying comments from FASTA headers on ingest.
- The tenant admin can enable a stricter ingest filter that rejects any header longer than the antigen identifier plus a whitespace-delimited note field.
- The audit log records the SHA-256 of every uploaded input, so a customer who accidentally uploaded regulated content has a trail to follow when reporting the incident to their compliance officer.

## 5. Export control

Some antigen sequences (for example, sequences from Select Agents in the United States, or sequences on the Australia Group control lists) are subject to export control. The platform does not offer to determine whether a customer's specific sequence is controlled; that determination is the customer's responsibility. What the platform can do is refuse to accept sequences that match a curated list of pathogen accessions when the tenant profile declares a jurisdiction under which those accessions are controlled.

The refuse-list is prospective; a first release does not ship one. The mechanism exists so that a future release can be turned on without a schema change.

## 6. Audit trail

Every regulatory attestation depends on an audit trail the tenant can inspect. The audit trail must be the per-tenant tamper-evident log described in [[SaaS/02 Multi-tenancy and identity#4. Tenant isolation]]. Every log entry must be chained by a Merkle hash whose root is signed daily by a platform-scoped audit key held in a hardware key module and published to the tenant admin as an inclusion proof. A tampering attempt on the log breaks the Merkle chain and must be surfaced to the tenant admin and the platform on-call at the next read, not silently absorbed.

## References

1. Neurosnap home page, retrieved 2026-08-27 from https://neurosnap.ai/ ; local copy under `SaaS/_evidence/neurosnap_home.txt`.
2. Tamarind Bio home page, retrieved 2026-08-27 from https://www.tamarind.bio/ ; local copy under `SaaS/_evidence/tamarind_home.txt`.
