"""Resolve DOIs against api.crossref.org and arXiv ids against export.arxiv.org.

Reads JSON list of {"doi_or_arxiv": "...", "for_claim": "..."} or plain
list of ids from stdin. Prints one JSON record per line.
"""
import json, sys, re, time, urllib.request, urllib.parse


def is_doi(s: str) -> bool:
    return bool(re.match(r"^10\.\d{4,9}/", s.strip()))


def is_arxiv(s: str) -> bool:
    s = s.strip()
    if s.lower().startswith("arxiv:"):
        s = s.split(":", 1)[1]
    if re.match(r"^\d{4}\.\d{4,6}(v\d+)?$", s):
        return True
    if re.match(r"^[a-z\-]+(\.[A-Z]{2})?/\d{7}(v\d+)?$", s):
        return True
    return False


def norm_arxiv(s: str) -> str:
    s = s.strip()
    if s.lower().startswith("arxiv:"):
        s = s.split(":", 1)[1]
    return s


def fetch_crossref(doi: str) -> dict:
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="")
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=25) as r:
        return json.loads(r.read().decode("utf-8"))


def fetch_arxiv(aid: str) -> str:
    aid = norm_arxiv(aid)
    url = "http://export.arxiv.org/api/query?id_list=" + aid
    with urllib.request.urlopen(url, timeout=25) as r:
        return r.read().decode("utf-8")


def resolve(entry):
    key = entry if isinstance(entry, str) else entry.get("doi_or_arxiv", "")
    key = key.strip().rstrip('.')
    m = re.search(r"(10\.\d{4,9}/\S+?)(?:$|\s|\))", key)
    if m:
        key = m.group(1)
    m = re.search(r"arxiv\.org/abs/(\S+?)(?:$|\s|\))", key.lower())
    if m:
        key = m.group(1)
    if is_doi(key):
        try:
            data = fetch_crossref(key)
            msg = data.get("message", {})
            title = (msg.get("title") or ["<no title>"])[0]
            date_parts = msg.get("issued", {}).get("date-parts", [[None]])
            year = date_parts[0][0] if date_parts and date_parts[0] else None
            venue = (msg.get("container-title") or ["<no venue>"])[0]
            return {"key": key, "kind": "doi", "status": "RESOLVED",
                    "title": title, "year": year, "venue": venue}
        except Exception as e:
            return {"key": key, "kind": "doi", "status": "UNRESOLVED",
                    "error": str(e)[:200]}
    if is_arxiv(key):
        try:
            text = fetch_arxiv(key)
            titles = re.findall(r"<title>([^<]+)</title>", text)
            if len(titles) > 1:
                title = titles[1].strip()
            elif titles:
                title = titles[0].strip()
            else:
                title = "<no title>"
            year_m = re.search(r"<published>(\d{4})", text)
            year = int(year_m.group(1)) if year_m else None
            status = "RESOLVED" if "<entry>" in text else "UNRESOLVED"
            return {"key": norm_arxiv(key), "kind": "arxiv", "status": status,
                    "title": title, "year": year}
        except Exception as e:
            return {"key": key, "kind": "arxiv", "status": "UNRESOLVED",
                    "error": str(e)[:200]}
    return {"key": key, "kind": "unknown", "status": "UNRESOLVED",
            "error": "not a DOI or arXiv id"}


if __name__ == "__main__":
    raw = sys.stdin.read().strip()
    try:
        entries = json.loads(raw)
    except Exception:
        entries = [ln for ln in raw.splitlines() if ln.strip()]
    for e in entries:
        r = resolve(e)
        print(json.dumps(r, ensure_ascii=False))
        time.sleep(0.4)
