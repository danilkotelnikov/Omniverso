# Primary evidence map

| Validation claim | Original source | Source information used | Disposition |
|---|---|---|---|
| Co-fold confidence requires a specificity experiment | Smorodina et al., [smorodina-iptm-cognate-discrimination.pdf](../../literature/full-text/smorodina-iptm-cognate-discrimination.md) | Cognate-versus-shuffled VHH–antigen benchmark and source-reported discrimination results. | Defines the motivation for F-JUDGE and F-SPEC; Omniverso thresholds remain registry values. |
| Sampling and ranking require separate measurements | Fromm et al., [fromm-elofsson-abag-structure-prediction.pdf](../../literature/full-text/fromm-elofsson-abag-structure-prediction.md) | Best-of-many and top-ranked DockQ results in the source benchmark. | Defines the reranking comparison used by the judge; Omniverso results require its own fixed manifest. |
## Additional evidence-row semantics (from 10.5 ch23 §23.8)

Every claim row binds its estimand, comparator, uncertainty rule, and disposition before outcomes are read. The six fields are:

| Field | Definition |
|---|---|
| Hypothesis | claim class and population |
| Comparator | unguided, null, shuffled, or baseline arm |
| Metric | terminal statistic and unit |
| Uncertainty | one-sided bound, alpha, and multiplicity |
| Falsifier | condition that would refute the row |
| Disposition | required, feature-conditional, diagnostic, or not-applicable |

Inactive feature rows stay absent from the capability manifest.
