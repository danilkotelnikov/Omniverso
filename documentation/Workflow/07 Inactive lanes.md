# Inactive lanes

Certain platform capabilities are defined but held out of the current
configuration. The re-entry condition for each is registered here so a
future admission is a mechanical check, not a design decision. Each
lane below is `inactive` in the capability manifest until its exact
re-entry conditions are met [1].

## 1. Deterministic sampling is the only active sampling lane

The deterministic sampler is the only sampling lane eligible for
activation, and it still requires the runtime, model, hardware and
fixture records named in G1..G4 [1].

## 2. Stochastic sampler and sequential Monte Carlo

The stochastic sampler and sequential Monte Carlo — a particle method
that reweights a population of trajectories — remain `inactive` until
a complete stochastic transition profile defines the noise process,
endpoint treatment, transition density (or a valid approximation),
support conditions, potential and resampling rule [1].

SMC needs the transition step to carry a probability density, which a
deterministic step does not have. The re-entry gate includes numerical
tests of the transition law, the weighting, a zero-weight failure and
a matched deterministic comparison. The profile registers per-block
bridge-noise profiles $(\gamma_x, \gamma_z)$ and diffusion profiles
$(\epsilon_x, \epsilon_z)$; one scalar is not accepted for both clocks
[1, 2, 3].

## 3. Triangular pair-update arm

The triangular pair-update arm remains `inactive` until the exact
implementation passes the full optimizer-step memory trace on the
selected hardware — a trace covering all training allocations, not
merely the persistent parameter state. Until that trace passes, the
measured architectural comparison (9 M parameters for 6.6 co-
designability points) remains a capacity ablation whose local fit is
not yet admitted [1, 4].

## 4. Well-tempered metadynamics

Well-tempered metadynamics remains `inactive` because no admitted
OpenMM–PLUMED dependency closure exists. The upstream release page
lists `openmm-plumed` v2.1 (2024-11-14) as latest; there is no
approved 2.3 artefact for the existing lock. The adapter, OpenMM and
PLUMED must therefore be solved together against the declared OpenMM
runtime, with the solver result, image digest and reference-system
tests recorded before the lane may re-enter [1].

## 5. Optional co-folding, numbering, data-versioning and external model lanes

Optional co-folding, numbering, data-versioning and external model
lanes remain `inactive` until their executable, reference or weight
assets, licences and digests are recorded; they are never silently
substituted into an active profile [1].

## 6. Re-entry contract

Every inactive lane follows the same re-entry contract:

1. Register the missing profile, license or digest in the capability
   manifest under an explicit `inactive` state, naming the exact
   artefact that would flip the state to `active`.
2. Author the negative fixture that must be rejected before the lane
   becomes admissible.
3. Run the qualification fixtures under G1 (runtime), G4 (model)
   and G5 (selection) as needed.
4. Emit a `gate_pass` event on the lane's own gate id with the
   `capability_state` field updated to `active`.
5. Update every downstream consumer's disposition in the same commit.

A lane that clears its re-entry contract stays `active` under the
same rollback rule as every other gate: a change to any identity-
bearing input returns it to qualification.

## References

1. Development plan (10.5 ch28) §28.7.1 unavailable sampling and
   physics lanes. `Omniverso-production-10.5-latex.pdf` pp. 353–354.
2. Albergo et al., Stochastic Interpolants: A Unifying Framework for
   Flows and Diffusions, arXiv:2303.08797.
   `literature/full-text/stochastic-interpolants_2303.08797.md`.
3. Holderrieth et al., Generator Matching: Generative modeling with
   arbitrary Markov processes, arXiv:2410.20587.
   `literature/full-text/generator-matching_2410.20587.md`.
4. Geffner et al., La-Proteina: Atomistic Protein Generation via
   Partially Latent Flow Matching, arXiv:2507.09466, ICLR 2026.
   `literature/full-text/la-proteina_2507.09466.md`.
