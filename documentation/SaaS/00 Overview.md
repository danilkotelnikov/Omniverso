# Prospective SaaS layer

The section is marked **prospective** in its entirety. No capability described here is built. The design exists to name the boundaries a hosted deployment of Omniverso would have to cross, the interfaces it would have to preserve, and the two commercial comparators an operator or a reviewer would compare it against.

The comparators are Tamarind Bio and Neurosnap. Both are hosted computational-biology platforms that expose published tools through a browser and an API. Neither is Omniverso, and neither is used here as a template. They appear because a hosted Omniverso would face the same design decisions that they have already visibly resolved, and the resolutions are documented.

## 1. Scope of this document

The section covers the service boundary, the multi-tenancy model, the job queue and scheduler, the artefact-storage layer, the API surface, authentication and identity, metering, data isolation for customer sequences, and the regulatory boundary. It does not cover pricing, sales, or contract terms.

Where a design point is *chosen*, the choice is stated with the alternative it excludes. Where a design point is *deferred* (for example, per-region residency), the deferral is stated with the fact that would have to be true before it could be resolved.

The section is organised into three panels — client and identity boundary; API surface and connector plane; platform lane and data plane — matching the earlier `v11-saas-service-topology` layout skeleton. The three panels are the reading order for this section.

## 2. Comparators — what they actually offer

Both comparators are named in the requirement. Their public offerings were retrieved directly during authoring and are recorded verbatim under the retrieval evidence recorded during authoring. Only claims present on those pages are used below; nothing is inferred.

### 2.1 Tamarind Bio

Tamarind exposes a catalogue of protein-engineering tools through a web interface and a JSON API. The public site names the tools it hosts explicitly; a partial list observed on the home page includes AlphaFold, RFdiffusion (and variants), ProteinMPNN, LigandMPNN, GROMACS, Boltz Mol-1, Boltz Prot-1, Boltz-2, BoltzGen, Chai-1, ImmuneBuilder, TAP2, ADMET, and around a hundred other models [1]. The company describes itself as *AI Infrastructure for Biotech R&D* and states that it handles high-performance compute, parallelisation, and GPU orchestration on the customer's behalf [1]. The stated commercial posture is a three-tier plan: **Free** (10 jobs per month, all models, unlimited job data storage, email support), **Premium** (unlimited runtime, open API access, org-wide admin controls, listed as *Book A Meeting* pricing), and **Enterprise** (custom model hosting, custom security audits, an SLA agreement, and SAML SSO) [2]. Data ownership is asserted on the customer side; the security posture is described as *SOC 2 compliant, secure cloud* [1].

### 2.2 Neurosnap

Neurosnap is a browser-based platform for computational biology and cheminformatics, and it publishes a Python SDK (`Neurosnap SDK`) that wraps the same API [3]. The documentation names five service areas: structure prediction, binder design, docking, screening, and downstream analysis workflows [3]. Public statistics on the home page report over 5 000 organisations, over 50 000 scientists, over 100 recent citations, and over 1 000 000 jobs submitted [4]. Pricing is stated as a mixed subscription-and-credit model: a **Pay As You Go** tier at USD 1.00 per credit (USD 0.90 for verified academics), a subscription ladder (**Standard** USD 13.99 per month, **Academic** USD 24.99 per month, **Professional** USD 129.99 per month, with 14/25/75 monthly credits and 14/30/60 parallel-job limits respectively), a free academic tier with 1 credit and 2 parallel jobs, and an **Enterprise** tier for custom deployment [4]. The commercial documentation describes the API surface with an explicit HTTP submit endpoint of the form `POST https://neurosnap.ai/api/job/submit/<tool>` authenticated with an `X-API-KEY` header [4].

### 2.3 What both share, and what Omniverso must add

Both comparators exposes three things: a curated catalogue of published tools, a browser interface for exploratory use, and a JSON API for programmatic use. Both are single-region hosted services. Neither, as offered on the public site, exposes the release-critical objects that Omniverso's scientific contract requires: a signed run card, a manifest-hashed evidence bundle, a portfolio-size commitment before scores are inspected, and a falsifier registry with resolved-versus-open verdicts. A hosted Omniverso is *not* a tool catalogue; it is a *campaign* platform whose primary output is the report artefact described in [[Architecture/02 Campaign Execution#2. The report artefact and the live surfaces]]. The service boundary in [[SaaS/01 Service boundary]] preserves that difference.

## 3. Reading order

- Service boundary: [[SaaS/01 Service boundary]].
- Multi-tenancy and identity: [[SaaS/02 Multi-tenancy and identity]].
- API surface: [[SaaS/03 API surface]].
- Job scheduling and metering: [[SaaS/04 Job scheduling and metering]].
- Artefact storage and data isolation: [[SaaS/05 Artefact storage and data isolation]].
- Regulatory and data-residency boundary: [[SaaS/06 Regulatory boundary]].

## References

1. Tamarind Bio home page. Retrieved 2026-08-27 from https://www.tamarind.bio/ ; local copy under `SaaS/_evidence/tamarind_home.txt`.
2. Tamarind Bio pricing page. Retrieved 2026-08-27 from https://www.tamarind.bio/pricing ; local copy under `SaaS/_evidence/tamarind_pricing.txt`.
3. Neurosnap documentation home. Retrieved 2026-08-27 from https://neurosnap.ai/docs/ ; local copy under `SaaS/_evidence/neurosnap_docs.txt`.
4. Neurosnap home page. Retrieved 2026-08-27 from https://neurosnap.ai/ ; local copy under `SaaS/_evidence/neurosnap_home.txt`.
