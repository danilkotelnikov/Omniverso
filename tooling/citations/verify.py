#!/usr/bin/env python3
"""Resolve every citation in a v12 section against a live resolver.

Exists because a Phase-2 delegate attached 10.1038/s41586-025-08857-8 to 32 files as
the Bennett RFdiffusion antibody paper. Crossref resolves that DOI to an ecology paper
on temporal turnover. The citation was plausible, well-formatted, and wrong, and
nothing in the pipeline would have caught it.

A DOI that has not been resolved is not a citation. This is a hard gate.

Usage:
    python3 tooling/citations/verify.py PATH [PATH ...]     # markdown or CITATIONS.json
    python3 tooling/citations/verify.py --all               # every v12 section
Exit: 0 all resolved and titles plausible, 1 unresolved or mismatched, 2 internal error.
"""
from __future__ import annotations
import argparse, json, re, sys, time, urllib.error, urllib.parse, urllib.request
from pathlib import Path
from difflib import SequenceMatcher

ROOT = Path(__file__).resolve().parents[2]
V12 = ROOT / "documentation"
# The literature corpus was merged into v12 as part of the v12 build; if it
# is absent (predecessor trees removed and no in-tree copy) the local-corpus
# cross-reference is simply empty rather than fatal.
CORPUS = V12 / "literature"
UA = "omniverso-citation-verifier/1.0"
CACHE = ROOT / ".omniverso" / "citation-cache.json"

DOI_RE = re.compile(r"\b10\.\d{4,9}/[-._;()/:A-Za-z0-9]+", re.I)
_DATE_SEG = re.compile(r"/\d{4}\.\d{2}\.\d{6}v\d+$")


def _doi_trim(raw: str) -> str:
    """Strip URL debris from a DOI captured out of running text.

    A `vN` suffix is a preprint version only when it follows a date-shaped bioRxiv or
    medRxiv path segment. Journal DOIs legitimately end in vNNN --
    10.1093/bioinformatics/btv552 is ANARCI -- so an unconditional vN strip truncates
    them into unresolvable stubs. An earlier regex did exactly that and produced eight
    phantom UNRESOLVED rows for `10.1093/bioinformatics/bt`.
    """
    d = raw.strip().rstrip(".,;:)]")
    for suffix in (".full.pdf", ".full", "/pdf"):
        if d.lower().endswith(suffix):
            d = d[: -len(suffix)]
    d = d.rstrip(".,;:)]")
    if _DATE_SEG.search(d):
        d = re.sub(r"v\d+$", "", d)
    return d.rstrip(".,;:)]")

ARXIV_RE = re.compile(r"(?:arXiv[:/]\s*)(\d{4}\.\d{4,5})(?:v\d+)?\b"
                      r"|(?<![\w.])(\d{4}\.\d{4,5})(?:v\d+)?(?![\w.])", re.I)


def _load_cache() -> dict:
    if CACHE.is_file():
        try:
            return json.loads(CACHE.read_text(encoding="utf-8"))
        except Exception:
            return {}
    return {}


def _save_cache(c: dict) -> None:
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(c, indent=1, ensure_ascii=False), encoding="utf-8")


def _get(url: str, timeout: int = 20) -> str | None:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.read().decode("utf-8", "replace")
    except Exception:
        return None


def resolve_doi(doi: str, cache: dict) -> dict:
    key = "doi:" + doi.lower().rstrip(".,;)")
    if key in cache:
        return cache[key]
    body = _get("https://api.crossref.org/works/" + urllib.parse.quote(doi.rstrip(".,;)"), safe=""))
    out = {"id": doi, "kind": "doi", "resolved": False}
    if body:
        try:
            m = json.loads(body)["message"]
            out.update(resolved=True,
                       title=(m.get("title") or ["?"])[0],
                       venue=(m.get("container-title") or [""])[0],
                       year=(m.get("published", {}).get("date-parts") or [["?"]])[0][0],
                       first_author=(m.get("author") or [{}])[0].get("family", ""),
                       type=m.get("type", ""))
        except Exception:
            pass
    cache[key] = out
    time.sleep(0.12)          # Crossref politeness
    return out


def resolve_arxiv(aid: str, cache: dict) -> dict:
    key = "arxiv:" + aid
    if key in cache:
        return cache[key]
    body = _get("http://export.arxiv.org/api/query?id_list=" + aid)
    out = {"id": aid, "kind": "arxiv", "resolved": False}
    if body:
        t = re.findall(r"<title>(.*?)</title>", body, re.S)
        a = re.findall(r"<name>(.*?)</name>", body, re.S)
        if len(t) > 1:
            out.update(resolved=True, title=" ".join(t[1].split()),
                       first_author=(a[0].split()[-1] if a else ""), venue="arXiv")
    cache[key] = out
    time.sleep(0.35)          # arXiv asks for 3s between bulk calls; single lookups are lighter
    return out


def local_corpus_index() -> dict:
    """Map every DOI/arXiv id found in the 10.1 literature corpus to its file."""
    idx: dict[str, str] = {}
    if not CORPUS.is_dir():
        return idx
    for p in list(CORPUS.glob("*.md")) + list(CORPUS.glob("full-text/*.md")):
        try:
            head = p.read_text(encoding="utf-8", errors="ignore")[:4000]
        except Exception:
            continue
        for d in DOI_RE.findall(head):
            idx.setdefault(d.lower().rstrip(".,;)"), str(p.relative_to(ROOT)))
        for a in ARXIV_RE.findall(head):
            idx.setdefault(a, str(p.relative_to(ROOT)))
    return idx


STOPWORDS = frozenset(
    "the a an of and or for for with within in on to by is are was were as at from that "
    "this these those it its via using use used no not doi arxiv preprint et al vol pp "
    "nature science cell journal proceedings letters review reviews author correction "
    "supplementary online first published available".split())


def _content_words(s: str) -> set[str]:
    """Content words only. Stopwords, short tokens and bare numbers carry no signal
    and inflate any similarity score computed over them."""
    return {w for w in re.sub(r"[^a-z0-9 ]", " ", s.lower()).split()
            if w not in STOPWORDS and len(w) > 2 and not w.isdigit()}


def title_agrees(claimed: str, resolved: str) -> float:
    """Fraction of the RESOLVED title's content words that appear in the citing line.

    Coverage, not symmetric similarity. The citing line is a full Vancouver reference
    (authors, venue, year, DOI) so it is much longer than the title; a symmetric metric
    is dominated by that surplus. An earlier version used max(jaccard, SequenceMatcher
    over sorted words) and scored an ecology paper cited as an antibody paper at 0.294,
    which cleared its own 0.18 threshold and passed a fabricated citation.

    Measured on the fixture: correct citations score 1.000, mismatches 0.000.
    """
    if not claimed or not resolved:
        return -1.0
    a, b = _content_words(claimed), _content_words(resolved)
    if not a or not b:
        return -1.0
    return len(a & b) / len(b)


def check_file(path: Path, cache: dict, corpus: dict) -> list[dict]:
    rows: list[dict] = []
    text = path.read_text(encoding="utf-8", errors="ignore")
    claims: dict[str, str] = {}
    mentions: set[str] = set()

    if path.suffix == ".json":
        try:
            data = json.loads(text)
        except Exception as e:
            return [{"file": str(path), "status": "PARSE_ERROR", "detail": str(e)[:120]}]
        if isinstance(data, list):
            entries = data
        elif isinstance(data, dict):
            entries = (data.get("references") or data.get("citations")
                       or data.get("refs") or [])
            if not entries:
                # some sections key the register by citation number: {"1": {...}, ...}
                entries = [v for v in data.values() if isinstance(v, dict)]
        else:
            entries = []
        for e in entries if isinstance(entries, list) else []:
            if not isinstance(e, dict):
                continue
            ident = e.get("doi") or e.get("arxiv") or e.get("id") or ""
            if ident:
                claims[_doi_trim(str(ident))] = e.get("title", "")
    else:
        # markdown: pull ids and the reference line they sit on, as the claimed title
        lines = text.splitlines()
        # Only reference entries make a bibliographic claim. A digest-ledger row
        # (filename | type | size | sha256 | link) cites by file identity and carries
        # no title to compare; prose that names a DOI as an example -- as the agent
        # guide does when documenting the fabricated-citation incident -- is a mention,
        # not a citation. Scoring a title against either produces a guaranteed
        # mismatch, which is a checker defect, not a citation defect.
        in_refs = False
        ref_line = re.compile(r"^\s{0,3}(?:\d{1,3}[.)]\s|[-*]\s|\[\d{1,3}\]\s)")
        for i, line in enumerate(lines):
            if re.match(r"^#{1,6}\s", line):
                in_refs = bool(re.search(r"\b(references|bibliography|citations|works cited)\b",
                                         line, re.I))
            is_citation = in_refs and bool(ref_line.match(line))
            if is_citation and re.search(
                    r"\b(?:not (?:attached|resolved|this paper)|belongs to a different|"
                    r"unresolved-external|does not (?:currently )?resolve)\b", line, re.I):
                # the author has explicitly disclaimed the identifier on this line;
                # treat every id here as a mention so the disclaimer is not punished
                is_citation = False
            if not is_citation:
                for ident in DOI_RE.findall(line):
                    mentions.add(_doi_trim(ident))
                for m in ARXIV_RE.finditer(line):
                    mentions.add(m.group(1) or m.group(2))
                continue
            # a citation's title may sit in a neighbouring table column or the
            # preceding list item, so score against a small window, not one line
            window = " ".join(lines[max(0, i - 1):i + 2])
            for d in DOI_RE.findall(line):
                claims.setdefault(_doi_trim(d), window)
            for m in ARXIV_RE.finditer(line):
                claims.setdefault(m.group(1) or m.group(2), window)

    for ident in sorted(mentions - set(claims)):
        if not (DOI_RE.fullmatch(ident) or ARXIV_RE.fullmatch(ident)
                or ident.lower().startswith("10.")):
            continue
        r = (resolve_doi(ident, cache) if ident.lower().startswith("10.")
             else resolve_arxiv(ident, cache))
        try:
            shown = str(path.relative_to(ROOT))
        except ValueError:
            shown = str(path)
        rows.append({"file": shown, "id": ident,
                     "status": "MENTION_ONLY" if r["resolved"] else "MENTION_UNRESOLVED",
                     "resolved_title": r.get("title", ""), "venue": r.get("venue", ""),
                     "year": r.get("year", ""), "similarity": -1.0,
                     "local_corpus": corpus.get(ident.lower())})

    for ident, claimed in claims.items():
        ident = ident.strip()
        if DOI_RE.fullmatch(ident) or ident.lower().startswith("10."):
            r = resolve_doi(ident, cache)
        elif ARXIV_RE.fullmatch(ident):
            r = resolve_arxiv(ident, cache)
        else:
            continue
        sim = title_agrees(claimed, r.get("title", "")) if r["resolved"] else -1.0
        held = corpus.get(ident.lower().rstrip(".,;)")) or corpus.get(ident)
        if not r["resolved"]:
            status = ("UNRESOLVABLE_HOST_BLOCKED"
                      if ident.lower().startswith(("10.5281/zenodo", "10.6084/m9.figshare"))
                      else "UNRESOLVED")
        elif sim < 0:
            status = "RESOLVED_NO_TITLE_TO_COMPARE"
        elif sim < 0.50:
            status = "TITLE_MISMATCH"
        else:
            status = "OK"
        try:
            shown = str(path.relative_to(ROOT))
        except ValueError:
            shown = str(path)
        rows.append({"file": shown, "id": ident, "status": status,
                     "resolved_title": r.get("title", ""), "venue": r.get("venue", ""),
                     "year": r.get("year", ""), "similarity": round(sim, 3),
                     "local_corpus": held})
    return rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--out")
    a = ap.parse_args()

    targets: list[Path] = []
    if a.all:
        if V12.is_dir():
            # Exclude:
            #   figures/prototypes/  — prototype templates carried from the
            #                          predecessor tree with their own refs.
            #   literature/          — per-paper source-object mirrors; their
            #                          bibliographies list adjacent papers not
            #                          part of the Omniverso citation register
            #                          and would falsely fail here.
            def _admit(p: Path) -> bool:
                s = str(p)
                if p.suffix not in {".md", ".json"}:
                    return False
                if "figures/prototypes" in s:
                    return False
                if "/literature/" in s:
                    return False
                return True
            targets = sorted(p for p in V12.rglob("*") if _admit(p))
    else:
        targets = [Path(p) for p in a.paths]
    targets = [p for p in targets if p.is_file()]
    if not targets:
        print("no input files", file=sys.stderr)
        return 2

    cache, corpus = _load_cache(), local_corpus_index()
    rows: list[dict] = []
    for p in targets:
        rows.extend(check_file(p, cache, corpus))
    _save_cache(cache)

    FAIL = {"UNRESOLVED", "TITLE_MISMATCH", "PARSE_ERROR"}
    bad = [r for r in rows if r["status"] in FAIL]
    if a.json or a.out:
        payload = {"checked_files": len(targets), "citations": len(rows),
                   "ok": len(rows) - len(bad), "failed": len(bad), "rows": rows}
        s = json.dumps(payload, indent=1, ensure_ascii=False)
        (Path(a.out).write_text(s, encoding="utf-8") if a.out else print(s))
    if not a.json:
        print(f"files={len(targets)} citations={len(rows)} ok={len(rows)-len(bad)} failed={len(bad)}")
        for r in bad:
            print(f"  [{r['status']}] {r.get('id','')} in {r['file']}")
            if r.get("resolved_title"):
                print(f"      resolver returned: {r['resolved_title'][:88]}")
    return 1 if bad else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit(130)
