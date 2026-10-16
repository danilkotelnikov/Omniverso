# fig_state: content moved out of the figure (2026-10-16)

Panel b of the design E page ("Data pipeline: source bytes to shards", dropped title) is a linear chain of eight named steps with no drawn object. It fails the drop test of the figure grammar (rule 4: a chain of at most 6 named steps with no branch, loop or drawn object; here 8, with one return route that only wraps the chain onto a second row). The manuscript already carries the chain in words: the first paragraph of section 204 (`sec_data`) reads "Source bytes arrive in quarantine. A source enters curation only after the admission check D0 passes. Curation then removes duplicate structures, numbers the antibody domains, applies structural quality control, annotates contacts, assigns each record to four leakage groups, applies the temporal holdout, freezes the splits and packs shards."

The manuscript states no counts of examples per split (train, validation, holdout) anywhere, so no split bar could be drawn. The only number of this panel is the cut-off T* = 2025-01-01 (section 204, `sec_data_leakage`), which `fig_evidence` panel b already draws against published cut-offs.

Suggested place: a table in section 204 directly under that paragraph (or a supplementary table), with the text below unchanged. The status column keeps the band of the E page: "Full system" is the dashed white chevron, "Base model" the indigo chevron, and Source bytes carried no status (plain text in the original).

| No. | Step (title of the box) | Text in the box | Status band in the E page | Defined in section 204 |
|---:|---|---|---|---|
| 1 | Source bytes | admitted at D0: checksum, licence | none | `sec_data_sources`, `sec_data_qc` (D0) |
| 2 | Number + QC | IMGT numbering, structure QC | Full system | `sec_data_qc` |
| 3 | Contacts | 4.5 Å antibody–antigen rule | Full system | `sec_data_qc` |
| 4 | Leakage groups | A1 antigen sequence; A2 antigen structure; A3 contact-set overlap; A4 CDR-H3 sequence | Full system | `sec_data_leakage` (tab_204_axes) |
| 5 | Temporal holdout | deposited on or after T* = 2025-01-01 | Full system | `sec_data_leakage` |
| 6 | Freeze splits | split list, hashed | Full system | `sec_data_leakage` (split freezing) |
| 7 | Pack shards | packed shards + manifest | Full system | `sec_data_shards` |
| 8 | Shard reader | checks hashes, shapes, types | Base model | `sec_data_shards` |

Order of the chain in the E page: 1 to 2 to 3 to 4 on the first row (arrow from 1 to 2 solid, the others dashed); a dashed return route from 4 to 5 around the left margin; 5 to 6 to 7 to 8 on the second row (dashed). In the E page the first row sat under a "Full system" chevron (steps 2 to 4), the second row under a "Full system" chevron (steps 5 to 7) and a "Base model" chevron (step 8).

Legend of panel a in the E page (replaced by the chevron lanes of panel b of the new figure): swatch indigo "base model", swatch dashed white "full system".


## fig_state_h: sets, loops and gaps of 1MEL chain A, with letters (2026-10-16)

Content demoted from `figs/fig_state_h.html`. Entity sequence of 1MEL entity 1 (148 residues; RCSB data API, read 2026-10-16): DVQLQASGGGSVQAGGSLRLSCAASGYTIGPYCMGWFRQAPGKEREGVAAINMGGGITYYADSVKGRFTISQDNAKNTVYLLMNSLEPEDTAIYYCAADSTIYASYYECGHGLSTGGYGYDSWGQGTQVTVSSGRYPYDVPDYGSGRA. Sets m, e and d are chosen for the illustration with the manuscript counts; they are not annotation of 1MEL.

| Item | Positions (sequence index = label_seq_id = author number of chain A) | Count | Letters |
|---|---|---:|---|
| m, rebuild | 2 to 131 | 130 | VQLQASGGGSVQAGGSLRLSCAASGYTIGPYCMGWFRQAPGKEREGVAAINMGGGITYYADSVKGRFTISQDNAKNTVYLLMNSLEPEDTAIYYCAADSTIYASYYECGHGLSTGGYGYDSWGQGTQVTV |
| e, move | 27 to 31, 52 to 56, 97 to 106 | 20 | YTIGP, NMGGG, AADSTIYASY |
| d, redesign | 28 to 29, 54 to 55, 99 to 106 | 12 | TI, GG, DSTIYASY |
| loop H1 (chosen span) | 26 to 32 | 7 | GYTIGPY |
| loop H2 (chosen span) | 52 to 57 | 6 | NMGGGI |
| loop H3 (chosen span) | 99 to 122 | 24 | DSTIYASYYECGHGLSTGGYGYDS |
| coordinates, occupancy above 0 | 2 to 72, 78 to 133 | 127 | |
| coordinates, occupancy 0 | 73 to 77 | 5 | DNAKN |
| no coordinates | 1, 134 to 148 | 16 | D, GRYPYDVPDYGSGRA |
| coordinates, outside m | 132 to 133 | 2 | SS |

Nesting: d is inside e, e is inside m (asserted in the page and in `struct/render_fig_state_h.py`). The e run 97 to 106 begins two residues before H3 by choice, so positions 97 and 98 (AA) belong to e and not to a loop span. Drawn in a: residues with coordinates only (positions 2 to 133).
