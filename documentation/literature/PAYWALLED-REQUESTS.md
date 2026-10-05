# Paywalled sources requiring institutional access

Screened: the 70-entry Vancouver ledger of `documentation/literature/REFERENCES.md` — 47 DOIs and 23 arXiv preprints. Access status from Unpaywall; every closed result then checked for a free route via arXiv, PMC and the preprint-server API; citations built from Crossref records.

## Request through your institution (2)

46. Robert PA, Akbar R, Frank R, Pavlović M, Widrich M, Snapkov I, et al. Unconstrained generation of synthetic antibody–antigen structures to guide machine learning methodology for antibody specificity prediction. Nat Comput Sci. 2022;2(12):845-865. doi:10.1038/s43588-022-00372-4

    - Why it is needed: The synthetic antibody-antigen benchmark the documentation leans on for specificity-prediction methodology. Searched arXiv by title and PMC by DOI: no free version.
    - Free routes checked: arXiv title search: no hit. PMC DOI search: no hit. No OA location in Unpaywall.

62. Wong B. Points of view: Color blindness. Nat Methods. 2011;8(6):441-441. doi:10.1038/nmeth.1618

    - Why it is needed: The colour-blindness palette source underpinning the project's accessibility claims for figures. The audit already flagged this one as abstract_only with no OA route.
    - Free routes checked: arXiv title search: no hit. PMC DOI search returned two ids, both verified by summary fetch to be unrelated 2025 papers, not this 2011 note.

## Closed at the publisher, but free elsewhere — no request needed (4)

38. North B, Lehmann A, Dunbrack RL. A New Clustering of Antibody CDR Loop Conformations. Journal of Molecular Biology. 2011;406(2):228-256. doi:10.1016/j.jmb.2010.10.030

    - PMC3065967 — verified by summary fetch: title and journal match the paper exactly.

41. Peyré G, Cuturi M. Computational Optimal Transport with Applications to Data Sciences. Foundations and Trends® in Machine Learning. 2019;11(5-6):355-607. doi:10.1561/2200000073

    - arXiv:1803.00567, the preprint of the same work, already cited in this ledger. The published version is the one the audit superseded to.

59. Wang R, Ramdas A. False Discovery Rate Control with E-values. Journal of the Royal Statistical Society Series B: Statistical Methodology. 2022;84(3):822-852. doi:10.1111/rssb.12489

    - arXiv:2009.02824, the preprint of the same work, already in this ledger and one of the five applied supersessions.

34. Levine S, King JE, Stern J, Grayson D, Wang R, Yin R, et al. Origin-1: a generative AI platform for de novo antibody design against novel epitopes. 2026. doi:10.64898/2026.01.14.699389

    - bioRxiv preprint, confirmed present via the bioRxiv API. Unpaywall reports it closed with no OA location, which is wrong for posted-content on a preprint server — worth noting as a screening limitation rather than treating the tool's verdict as final.

## Not resolvable by the screen (2)

10. `10.5281/zenodo.15870002` — Unpaywall 404. Zenodo DOIs are not indexed there; Zenodo deposits are open by default.

47. `10.5281/zenodo.17978681` — Unpaywall 404, same reason. Neither needs institutional access.

## Screening limitations

- Unpaywall's verdict is not authoritative for preprint servers: it reported the bioRxiv entry as closed with no OA location when the preprint is freely readable. Four of the six closed results had a free route the tool did not surface.

- A PMC id-list hit does not mean the paper is in PMC. Two of four candidate hits were papers citing the target. Every hit here was verified by summary fetch.

- Sources with no resolvable identifier (102 of 236 audit records) could not be screened. They are mostly abstract-only notes already recorded for removal, so they are not project-essential, but this is a coverage gap rather than a clean bill.

## What was not screened

The wider audit holds 236 source records. 102 carry no resolvable identifier and could not be screened; they are predominantly abstract-only notes already recorded for removal, so they are not project-essential, but that is a coverage gap rather than a clean result. The 23 arXiv-only ledger entries were each queried for a published DOI on their arXiv record; none has one, so all 23 are free in the form the documentation cites.
