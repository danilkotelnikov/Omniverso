"""Verification of the eight real PDB entries drawn in panel a of fig_evidence_h (run from the repo root):

    py -3 -B manuscript/figures/web/plots/fig_evidence_h_verify.py

1. Each identifier, chain, entity description, organism and deposition date is read from the RCSB data API (data.rcsb.org) and checked
   against the mmCIF file of files.rcsb.org (recvd_initial_deposition_date and the chain list).
2. For every pair of the eight entries the four leakage axes of section 204 are re-computed with plain tools (this is an illustration, not
   the pipeline's MMseqs2 and Foldseek clustering):
     A1 antigen sequence   local alignment (BLOSUM62), identity >= 40 % and coverage of both sequences >= 80 %
     A2 antigen structure  C-alpha superposition on the A1 alignment, TM-score (normalised by the longer antigen, a lower bound of the optimum)
                           >= 0.50 and coverage >= 80 %
     A3 epitope residues   antigen residues with any heavy atom (occupancy > 0.50) within 4.5 A of the antibody, mapped through the A1
                           alignment; Jaccard index >= 0.30
     A4 CDR-H3             sequence between the YxC motif and the W-G-x-G motif; local identity >= 80 % and coverage >= 80 %
3. Second, independent source for A1 and for the A4 link of 1MEL - 1XFP: the RCSB sequence search service (search.rcsb.org, not my alignment)
   is asked with the antigen sequence of each entry at 40 percent identity and with the 26-residue CDR-H3 at 80 percent identity, restricted
   to the eight entries; the hits must be exactly the entries of the same group (A1) and exactly 1MEL and 1XFP (A4). The CDR-H3 string must
   also occur verbatim in the entity sequences that data.rcsb.org gives for both entries.
4. The links drawn in the figure (LINKS below) must be exactly the pairs inside a group, with the axes that hold; every pair across groups
   must hold on no axis. Writes plots/fig_evidence_h_verify.json (read by plots/fig_evidence_h.py).
"""
import itertools
import json
import re
import sys
import tempfile
import urllib.request
from pathlib import Path

import gemmi
import numpy as np
from Bio import Align
from Bio.Align import substitution_matrices

HERE = Path(__file__).resolve().parent
CACHE = Path(tempfile.gettempdir()) / "omni_fig_evidence_h_cif"
CACHE.mkdir(exist_ok=True)

# id: (antibody chain, antigen chain, group)
ENTRIES = {
    "1MEL": ("A", "L", "lysozyme"), "1OP9": ("A", "B", "lysozyme"), "1XFP": ("A", "L", "lysozyme"),
    "3G9A": ("B", "A", "GFP"), "3K1K": ("C", "A", "GFP"),
    "6YZ5": ("F", "E", "RBD"), "7JVB": ("C", "A", "RBD"), "9LH2": ("B", "A", "RBD"),
}
T_STAR = "2025-01-01"
# expected links of the figure (pairs inside a group) and the axes that must hold for each
LINKS = {
    ("1MEL", "1XFP"): "A1 A2 A3 A4", ("1MEL", "1OP9"): "A1 A2", ("1XFP", "1OP9"): "A1 A2",
    ("3G9A", "3K1K"): "A1 A2",
    ("6YZ5", "7JVB"): "A1 A2 A3", ("6YZ5", "9LH2"): "A1 A2", ("7JVB", "9LH2"): "A1 A2",
}


def get_json(url):
    return json.loads(urllib.request.urlopen(url, timeout=60).read())


def cif_path(pid):
    p = CACHE / f"{pid}.cif"
    if not p.exists():
        urllib.request.urlretrieve(f"https://files.rcsb.org/download/{pid}.cif", p)
    return p


# ------------------------------------------------------------------ 1. records
def record(pid):
    ab, ag, group = ENTRIES[pid]
    e = get_json(f"https://data.rcsb.org/rest/v1/core/entry/{pid}")
    dep = e["rcsb_accession_info"]["deposit_date"][:10]
    ents = {}
    for eid in e["rcsb_entry_container_identifiers"]["polymer_entity_ids"]:
        p = get_json(f"https://data.rcsb.org/rest/v1/core/polymer_entity/{pid}/{eid}")
        for ch in p["rcsb_polymer_entity_container_identifiers"]["auth_asym_ids"]:
            org = [o.get("ncbi_scientific_name") for o in p.get("rcsb_entity_source_organism", [])]
            ents[ch] = dict(entity=eid, description=p["rcsb_polymer_entity"]["pdbx_description"], organism=org[0] if org else None,
                            length=len(p["entity_poly"]["pdbx_seq_one_letter_code_can"]))
    doc = gemmi.cif.read(str(cif_path(pid))).sole_block()
    dep_cif = doc.find_value("_pdbx_database_status.recvd_initial_deposition_date").strip("'")
    assert dep_cif == dep, (pid, dep_cif, dep)
    st = gemmi.read_structure(str(cif_path(pid)))
    chains = [c.name for c in st[0]]
    assert ab in ents and ag in ents and ab in chains and ag in chains, (pid, ab, ag, list(ents), chains)
    assert ents[ab]["entity"] != ents[ag]["entity"]
    return dict(id=pid, group=group, ab_chain=ab, ag_chain=ag, deposit_date=dep, title=e["struct"]["title"], method=e["exptl"][0]["method"],
                resolution=(e.get("rcsb_entry_info", {}).get("resolution_combined") or [None])[0],
                ab_description=ents[ab]["description"], ab_organism=ents[ab]["organism"],
                ag_description=ents[ag]["description"], ag_organism=ents[ag]["organism"], after_Tstar=dep >= T_STAR)


# ------------------------------------------------------------------ 2. axes
ALN = Align.PairwiseAligner()
ALN.mode = "local"
ALN.substitution_matrix = substitution_matrices.load("BLOSUM62")
ALN.open_gap_score, ALN.extend_gap_score = -10, -0.5


def seq_res(ch):
    res = [r for r in ch if (t := gemmi.find_tabulated_residue(r.name)) and t.is_amino_acid()]
    return "".join(gemmi.find_tabulated_residue(r.name).one_letter_code.upper() for r in res), res


def local_aln(a, b):
    al = ALN.align(a, b)[0]
    ra, rb = al.aligned
    pairs = [(i, j) for (a0, a1), (b0, b1) in zip(ra, rb) for i, j in zip(range(a0, a1), range(b0, b1))]
    ident = sum(a[i] == b[j] for i, j in pairs)
    cols = max(ra[-1][1] - ra[0][0], rb[-1][1] - rb[0][0])
    return pairs, ident / cols, len(pairs) / len(a), len(pairs) / len(b)


def kabsch(P, Q):
    Pc, Qc = P.mean(0), Q.mean(0)
    U, _, Vt = np.linalg.svd((P - Pc).T @ (Q - Qc))
    R = Vt.T @ np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]) @ U.T
    return R, Qc - R @ Pc


def tm_lower(pairs, caA, caB, L):
    pr = [(i, j) for i, j in pairs if caA[i] is not None and caB[j] is not None]
    P, Q = np.array([caA[i] for i, _ in pr]), np.array([caB[j] for _, j in pr])
    d0 = 1.24 * (L - 15) ** (1 / 3) - 1.8
    sel, best = np.arange(len(pr)), 0.0
    for _ in range(20):
        if len(sel) < 3:
            break
        R, t = kabsch(P[sel], Q[sel])
        d = np.linalg.norm(P @ R.T + t - Q, axis=1)
        best = max(best, float(np.sum(1 / (1 + (d / d0) ** 2)) / L))
        sel = np.where(d < max(d0 + 1.5, 4.0))[0]
    return best


def cdrh3(seq):
    m = None
    for mm in re.finditer(r"Y[YFHWR]C", seq):
        m = mm
    j = re.search(r"W[GS].G", seq[m.end():]) if m else None
    return seq[m.end(): m.end() + j.start()] if (m and j) else None


def load(pid):
    ab, ag, _ = ENTRIES[pid]
    st = gemmi.read_structure(str(cif_path(pid)))
    st.setup_entities()
    m = st[0]
    sag, rag = seq_res(m[ag])
    sab, _ = seq_res(m[ab])
    idx = {(r.seqid.num, r.seqid.icode): i for i, r in enumerate(rag)}
    ns = gemmi.NeighborSearch(m, st.cell, 6).populate()
    byimg = {}
    for r in m[ab]:
        for a in r:
            if a.occ <= 0.5:
                continue
            for mk in ns.find_atoms(a.pos, chr(0), radius=4.5):
                cra = mk.to_cra(m)
                k = (cra.residue.seqid.num, cra.residue.seqid.icode)
                if cra.chain.name == ag and cra.atom.occ > 0.5 and k in idx:
                    byimg.setdefault(mk.image_idx, set()).add(idx[k])
    ep = max(byimg.values(), key=len)       # the main interface (the symmetry image with the most epitope residues)
    ca = [np.array(r.find_atom("CA", "*").pos.tolist()) if r.find_atom("CA", "*") else None for r in rag]
    return dict(sag=sag, ca=ca, ep=ep, h3=cdrh3(sab))


def axes(a, b):
    pairs, ident, ca_, cb_ = local_aln(a["sag"], b["sag"])
    cov = min(ca_, cb_)
    A1 = ident >= 0.40 and cov >= 0.80
    tm = tm_lower(pairs, a["ca"], b["ca"], max(len(a["sag"]), len(b["sag"]))) if len(pairs) > 20 else 0.0
    A2 = tm >= 0.50 and cov >= 0.80
    inv = {j: i for i, j in pairs}
    ea = {("a", i) for i in a["ep"]}
    eb = {("a", inv[j]) if j in inv else ("b", j) for j in b["ep"]}
    jac = len(ea & eb) / len(ea | eb)
    A3 = jac >= 0.30
    _, i3, c3a, c3b = local_aln(a["h3"], b["h3"])
    A4 = i3 >= 0.80 and min(c3a, c3b) >= 0.80
    return dict(A1=bool(A1), A2=bool(A2), A3=bool(A3), A4=bool(A4), identity=round(ident, 3), coverage=round(cov, 3), tm_lower=round(tm, 3),
                jaccard=round(jac, 3), h3_identity=round(i3, 3), h3_coverage=round(min(c3a, c3b), 3))


def second_source():
    """RCSB sequence search restricted to the eight entries; the antigen entity of each entry and the CDR-H3 of 1MEL / 1XFP."""
    ids = list(ENTRIES)

    def hits(sequence, identity):
        body = {"query": {"type": "group", "logical_operator": "and", "nodes": [
            {"type": "terminal", "service": "sequence", "parameters": {"evalue_cutoff": 1, "identity_cutoff": identity, "sequence_type": "protein", "value": sequence}},
            {"type": "terminal", "service": "text", "parameters": {"attribute": "rcsb_entry_container_identifiers.entry_id", "operator": "in", "value": ids}}]},
            "return_type": "entry", "request_options": {"paginate": {"start": 0, "rows": 50}}}
        req = urllib.request.Request("https://search.rcsb.org/rcsbsearch/v2/query", data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        r = urllib.request.urlopen(req, timeout=60)
        return sorted(x["identifier"] for x in json.loads(r.read()).get("result_set", [])) if r.status != 204 else []

    def entity_seq(pid, ch):
        for eid in get_json(f"https://data.rcsb.org/rest/v1/core/entry/{pid}")["rcsb_entry_container_identifiers"]["polymer_entity_ids"]:
            p = get_json(f"https://data.rcsb.org/rest/v1/core/polymer_entity/{pid}/{eid}")
            if ch in p["rcsb_polymer_entity_container_identifiers"]["auth_asym_ids"]:
                return p["entity_poly"]["pdbx_seq_one_letter_code_can"]

    out = {"A1_hits_at_40_percent": {}, "A4": {}}
    for pid, (ab, ag, grp) in ENTRIES.items():
        h = hits(entity_seq(pid, ag), 0.40)
        same = sorted(q for q, v in ENTRIES.items() if v[2] == grp)
        assert h == same, (pid, h, same)
        out["A1_hits_at_40_percent"][pid] = h
    h3 = "AADSTIYASYYECGHGLSTGGYGYDS"
    assert all(h3 in entity_seq(p, ENTRIES[p][0]) for p in ("1MEL", "1XFP"))
    out["A4"] = {"cdr_h3": h3, "verbatim_in_RCSB_entity_sequences": ["1MEL", "1XFP"], "hits_at_80_percent": hits(h3, 0.80)}
    assert out["A4"]["hits_at_80_percent"] == ["1MEL", "1XFP"], out["A4"]
    return out


def main():
    recs = [record(p) for p in ENTRIES]
    data = {p: load(p) for p in ENTRIES}
    pairs = {}
    for p, q in itertools.combinations(ENTRIES, 2):
        r = axes(data[p], data[q])
        held = " ".join(k for k in ("A1", "A2", "A3", "A4") if r[k])
        same = ENTRIES[p][2] == ENTRIES[q][2]
        if same:
            assert (p, q) in LINKS or (q, p) in LINKS, (p, q)
            want = LINKS.get((p, q)) or LINKS.get((q, p))
            assert held == want, (p, q, held, want)
        else:
            assert held == "", ("a link across groups", p, q, held)
        pairs[f"{p}-{q}"] = dict(r, group_pair=same, axes_held=held)
    # the crossing group: one entry on or after T*, the others before; the other two groups are wholly before T*
    for g in ("lysozyme", "GFP", "RBD"):
        after = [r["id"] for r in recs if r["group"] == g and r["after_Tstar"]]
        print(g, "entries on or after T*:", after)
        assert (after == ["9LH2"]) if g == "RBD" else (after == [])
    second = second_source()
    print("second source (RCSB sequence search):", json.dumps(second))
    out = HERE / "fig_evidence_h_verify.json"
    out.write_text(json.dumps(dict(T_star=T_STAR, records=recs, pairs=pairs, second_source=second), indent=1), encoding="utf-8")
    print(f"{'id':5}{'ab':3}{'ag':3}{'deposited':11}{'method':18}{'res':5} antibody chain | antigen chain")
    for r in recs:
        print(f"{r['id']:5}{r['ab_chain']:3}{r['ag_chain']:3}{r['deposit_date']:11}{r['method'][:16]:18}{str(r['resolution']):5} "
              f"{r['ab_description']} ({r['ab_organism']}) | {r['ag_description']} ({r['ag_organism']})")
    print()
    for k, v in pairs.items():
        print(f"{k:10} group={v['group_pair']!s:5} held=[{v['axes_held']:11}] id={v['identity']:.2f} cov={v['coverage']:.2f} TM>={v['tm_lower']:.2f} "
              f"J={v['jaccard']:.2f} H3id={v['h3_identity']:.2f}/cov={v['h3_coverage']:.2f}")
    print("all asserts passed; wrote", out)


if __name__ == "__main__":
    main()
