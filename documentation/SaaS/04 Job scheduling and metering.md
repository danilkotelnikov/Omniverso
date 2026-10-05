# Job scheduling and metering

The scheduler must place customer jobs onto Cluster A (`acquire`, `curate`, `msa`, `pack-shards`, `build-image`) and Cluster B (everything else, per [[Hardware/00 Compute Topology and Job Distribution#1. Cluster roles and subcommand map]]). The metering system must count what a customer consumed and by what unit.

**Every statement in this file is a requirement on a future hosted deployment, not a description of a running system.** The section uses "must" for controls and attaches a verification criterion to each one; it exists so a reviewer can compare a proposed implementation against a stated contract.

This file is where the noisy-neighbour claim in [[SaaS/02 Multi-tenancy and identity]] is actually specified: admission control, concurrency limit, cgroup enforcement, GPU allocation rule, storage quota, and rate limit. The multi-tenancy module names the surface; this file specifies its enforcement.

## 1. Job shape

A job is a single execution of one subcommand in one campaign under one image digest. Every job has a `job_id`, a `campaign_id`, a `tenant_id`, a `stage` from the fixed set (`msa`, `sample`, `judge`, `select`, `benchmark`, `report`), and a fixed set of inputs and outputs bound by the artefact-directory contract.

A job is a set of stages bound to a `campaign.yaml`. Wall-clock time is a *derived* quantity of scheduling; the customer supplies the campaign configuration, and the scheduler produces the wall-clock envelope from it. The fields of `campaign.yaml` relevant to scheduling are frozen (see [[Architecture/02 Campaign Execution#3. Campaign configuration]]).

## 2. Placement policy

Cluster A is CPU-only in the platform planning envelope (see [[Hardware/00 Compute Topology and Job Distribution]]). Cluster B carries the GPU nodes. Placement is deterministic:

- Cluster A carries `msa`, `pack-shards`, and `curate`.
- Cluster B carries `sample`, `judge`, `select`, `benchmark`, `report`, `verify-image`, and `qualify-platform`.
- The `acquire` and `build-image` subcommands are platform-operator actions, not tenant actions; they never appear as jobs on the tenant API.

Within Cluster B, placement chooses one host from a pool matching the `qualified_gpu_id` field of the platform-qualified record. A campaign that is bound to a specific GPU class (for example, `A100-40GB`) is refused if the platform has no free host in that class at the moment; the API returns HTTP 409 with `Retry-After` naming the estimated seconds until a host of that class is likely to be free. The estimate is a *floor*, not an expectation; the actual wait may be longer.

## 3. Queueing and admission control

Every job must enter a per-tenant queue. A global fairness scheduler must drain queues under a weighted-fair-queueing policy whose weight per-tenant is a function of the tenant's paid tier; the function must be monotonically non-decreasing in tier and must be published in the tenant profile.

The scheduler must never violate the following four rules; each rule carries a verification criterion:

1. A job must not start before its inputs are complete. The scheduler must wait for the artefact-directory contract, not for the tenant to say the inputs are ready. Verification: the scheduler polls the input manifest hashes and refuses to dispatch when any input manifest is absent or unfinished.
2. A job must not start on a host that has not passed `verify-image` for the current image digest. A failed verification is a per-host quarantine event, not a per-job event. Verification: the dispatch call reads the host's `verify-image` record and refuses if the recorded digest differs.
3. A job must not start on a host that has not passed `qualify-platform` within `platform.max_age_seconds`. See [[Hardware/01 NVIDIA Training and Inference Qualification]]. Verification: the dispatch call reads the host's `qualify-platform` timestamp and refuses if it is older than the site-signed threshold.
4. Two jobs of the same campaign must not be scheduled onto two hosts of different platform digests. The rule preserves the invariant that a campaign's report names one platform. Verification: the campaign record binds `platform_digest` on first dispatch and every subsequent dispatch of the same campaign is refused on a host with a different digest.

**Concurrency and cgroup enforcement.**

- Every job must run under a cgroup v2 hierarchy with CPU, memory, PID, and I/O controllers enabled. The cgroup must be created by the platform's job-launcher, not by the workload. Verification: the launcher writes the cgroup path into the job's `run-card.json` and the acceptance suite asserts that the workload's own `/proc/self/cgroup` matches.
- CPU is allocated by `cpu.max` (quota, period) in the cgroup, not by `cpu.shares`; a job whose registered CPU allocation is exceeded is throttled by the kernel, never OOM-killed for CPU.
- Memory is allocated by `memory.max` and `memory.high`; exceeding `memory.max` triggers OOM-killer scoped to the cgroup, not to the host. `memory.high` is a soft throttle set below `memory.max` to slow the workload before it hits the hard limit.
- GPUs are allocated whole (no MIG or MPS in the first commercial phase; the option is documented as a future planning envelope but must not be enabled without an additional isolation review). Verification: `nvidia-smi -L` inside the container lists exactly the GPUs the platform assigned; the container's device cgroup denies access to every other GPU on the host.
- Per-tenant concurrent GPU allocation is capped by the tenant tier (see §6). Reaching the cap queues, it must not error.

## 4. Metering

The metering system records four independent quantities per job.

- **wall_clock_seconds.** From dispatch to exit. Excludes queue time.
- **gpu_seconds.** Sum of per-GPU-second occupancy over the job. A single-GPU job on 40 GB has one GPU-second per wall-clock second; a four-GPU job has four.
- **cpu_core_seconds.** Sum of per-CPU-core occupancy over the job.
- **bytes_written.** Total bytes written to the tenant's storage prefix during the job, counted at the storage layer, not by the job's own reports.

The four quantities are the base of the tenant bill. The bill itself is computed from a tariff that maps a tuple `(stage, gpu_class, region)` to a per-second price, times `gpu_seconds`, plus a storage per-byte-month price times `bytes_stored_seconds`, plus a per-job fixed price. The tariff is a tenant-visible object and is versioned; a price change requires a new tariff version and a customer notification.

Neurosnap's public model uses a *credit* abstraction: one credit is USD 1.00 for pay-as-you-go and each tool's *credit usage rate* determines the number of credits a job consumes [1]. The design above is compatible with a credit abstraction: the metering emits the four quantities, and a credit engine converts them to credits under a tariff. Tamarind's public model does not publish a credit rate, but its Free tier is stated as *10 Jobs Per Month, Access to All Models, Unlimited Job Data Storage* [2], which corresponds to a per-job quota with unbounded runtime and unbounded storage.

## 5. Rate limits

The API must be rate-limited per-tenant per second by a token-bucket. Buckets and default capacities are:

| Bucket | Refill (tokens/s) | Burst | Applies to |
|---|---|---|---|
| `read` | 20 | 60 | any `GET` |
| `write` | 4 | 12 | any `POST`, `PUT`, `PATCH`, `DELETE` on the campaign lifecycle API |
| `dispatch` | 0.2 | 3 | any `POST` that dispatches a stage |
| `key_mint` | 0.02 | 5 | any `POST /v1/tenants/{id}/keys` |

An admin must be able to raise a tenant's buckets in the tenant profile; the platform must not lower them without a customer notification. Verification: the acceptance suite exercises each bucket at 2× its refill rate and asserts that HTTP 429 is returned after the burst is exhausted.

## 6. Quotas

Every tenant must have a hard quota on concurrent GPU jobs, per-tenant storage, and per-seat monthly `gpu_seconds`. Reaching a hard quota must queue new jobs and must not silently drop them. Verification: a job dispatched with the tenant's `gpu_seconds` quota already exhausted returns HTTP 202 with a `queued_reason=tenant_quota_exhausted` field, not HTTP 200 or an error.

Reaching a *soft* quota must trigger a warning in the tenant admin's dashboard but must not block dispatch. The two comparators do not publish the same quota model: Tamarind's public tiers are described by job count and open-API access rather than GPU-second budget [2], and Neurosnap combines a monthly credit allocation with a per-tier parallel-job cap (14 parallel jobs on `Standard`, 30 on `Academic`, 60 on `Professional`) [1]. The comparator observations here establish that both comparators use a parallel-job cap; they do not by themselves establish that any specific cap is right for Omniverso. The design decision to adopt a parallel-job cap follows those observations because the mechanism degrades transparently: exceeding the cap queues, it does not error.

## References

1. Neurosnap home page, retrieved 2026-08-27 from https://neurosnap.ai/ ; local copy under `SaaS/_evidence/neurosnap_home.txt` (states credit unit, subscription tiers, parallel-job limits).
2. Tamarind Bio pricing page, retrieved 2026-08-27 from https://www.tamarind.bio/pricing ; local copy under `SaaS/_evidence/tamarind_pricing.txt` (states Free tier with 10 Jobs Per Month, Access to All Models, Unlimited Job Data Storage).
