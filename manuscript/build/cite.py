#!/usr/bin/env python3
"""Citation processor for the Omniverso manuscript (Python 3.11, standard library only).

Pandoc-style citations in Markdown, [@key], [@key1; @key2], [@key, p. 4], become Vancouver numbers in order of
first appearance: [3], [3, 5], [3–6] (en dash for three or more consecutive numbers). Fenced code, inline code and
math are left alone. The numbered Vancouver list is built from manuscript/ledger/references.json plus any
manuscript/ledger/references-added-*.json.

    python cite.py                         run the self-test
    python cite.py a.md b.md -o outdir     number citations across the files in the order given,
                                           write outdir/<name> for each and outdir/references.md
"""
from __future__ import annotations

import json
import re
import sys
import warnings
from pathlib import Path

LEDGER = Path(__file__).resolve().parents[1] / 'ledger'
EN_DASH = '–'


class MissingKeysError(KeyError):
    """Raised when citations name keys that are not in the bibliography. Lists every missing key."""

    def __init__(self, keys):
        self.keys = sorted(set(keys))
        super().__init__('citation keys not found in the bibliography: ' + ', '.join(self.keys))

    def __str__(self):
        return self.args[0]


class UnverifiedKeysError(ValueError):
    """Raised when a cited entry is not a verified reference (status other than ok). See AUTHORITY.md section 11."""

    def __init__(self, items):
        self.items = dict(items)
        super().__init__('cited references that are not verified (AUTHORITY section 11): '
                         + ', '.join('%s (%s)' % kv for kv in sorted(self.items.items())))


# --------------------------------------------------------------------------- bibliography loading

def _norm_doi(d):
    return (d or '').strip().lower().removeprefix('https://doi.org/').removeprefix('doi:') or None


def _norm_arxiv(a):
    a = (a or '').strip().lower().removeprefix('arxiv:')
    return re.sub(r'v\d+$', '', a) or None


def is_verified(entry):
    """status ok; entries from references-added-*.json carry no status and count as verified when the
    resolver fields are filled in (resolver, resolved_title, resolved_on)."""
    st = entry.get('status')
    if st is not None:
        return st == 'ok'
    return bool(entry.get('resolver') and entry.get('resolved_title') and entry.get('resolved_on'))


def load_bib(ledger=LEDGER, use_aliases=True):
    """Return {key: entry}. Merges references.json and references-added-*.json (de-duplicated by doi/arxiv; a
    duplicate becomes an alias of the first entry). Old keys from reference-aliases.json also resolve."""
    ledger = Path(ledger)
    main = json.loads((ledger / 'references.json').read_text(encoding='utf-8'))
    bib, by_doi, by_arx = {}, {}, {}

    def add(e, origin):
        k = e['key']
        d, a = _norm_doi(e.get('doi')), _norm_arxiv(e.get('arxiv'))
        hit = by_doi.get(d) if d else None
        hit = hit or (by_arx.get(a) if a else None)
        if k in bib:
            old = bib[k]
            if (d and _norm_doi(old.get('doi')) not in (None, d)) or (a and _norm_arxiv(old.get('arxiv')) not in (None, a)):
                warnings.warn('%s: key %r is already defined with a different doi/arxiv; the first definition (%s) is kept'
                              % (origin, k, old.get('doi') or old.get('arxiv')), stacklevel=3)
            return
        if hit is not None:
            bib[k] = hit            # same work under another key: alias
            return
        bib[k] = e
        if d:
            by_doi[d] = e
        if a:
            by_arx[a] = e

    for e in main:
        add(e, 'references.json')
    for f in sorted(ledger.glob('references-added-*.json')):
        for e in json.loads(f.read_text(encoding='utf-8')):
            add(e, f.name)
    if use_aliases and (ledger / 'reference-aliases.json').exists():
        for old, new in json.loads((ledger / 'reference-aliases.json').read_text(encoding='utf-8')).items():
            if old not in bib and new in bib:
                bib[old] = bib[new]
    return bib


# --------------------------------------------------------------------------- finding citations

_KEY = r'[A-Za-z0-9_](?:[A-Za-z0-9_]|[:.#$%&+?<>~/-](?=[A-Za-z0-9_]))*'
_ITEM = re.compile(r'^\s*[^@]*?(?<![\w])-?@(' + _KEY + r')(?:[,\s].*)?$', re.S)
_BRACKET = re.compile(r'\[([^\[\]]*@[^\[\]]*)\](?!\()')

# regions that are never touched: fenced code, display math, inline code, inline math
_PROTECT = re.compile(
    r'^[ \t]{0,3}(?P<f1>`{3,})[^\n]*\n[\s\S]*?(?:^[ \t]{0,3}(?P=f1)`*[ \t]*$|\Z)'
    r'|^[ \t]{0,3}(?P<f2>~{3,})[^\n]*\n[\s\S]*?(?:^[ \t]{0,3}(?P=f2)~*[ \t]*$|\Z)'
    r'|\$\$[\s\S]+?\$\$'
    r'|(?<!`)(?P<b>`+)(?!`)(?:[^\n]|\n(?!\n))+?(?<!`)(?P=b)(?!`)'
    r'|(?<![\\$])\$(?![\s$])(?:\\.|[^$\\\n]|\n(?!\n))+?(?<![\s\\])\$(?![\d$])',
    re.M)


def _split_protected(text):
    """Yield (is_protected, chunk) covering the whole text."""
    pos = 0
    for m in _PROTECT.finditer(text):
        if m.start() > pos:
            yield False, text[pos:m.start()]
        yield True, m.group(0)
        pos = m.end()
    if pos < len(text):
        yield False, text[pos:]


def _format_numbers(nums):
    nums = sorted(set(nums))
    parts, i = [], 0
    while i < len(nums):
        j = i
        while j + 1 < len(nums) and nums[j + 1] == nums[j] + 1:
            j += 1
        if j - i >= 2:
            parts.append('%d%s%d' % (nums[i], EN_DASH, nums[j]))
        else:
            parts.extend(str(n) for n in nums[i:j + 1])
        i = j + 1
    return '[' + ', '.join(parts) + ']'


def new_state():
    return {'order': [], 'num': {}}


def process(text, bib, numbering_state=None, strict=True):
    """Replace Pandoc citations by Vancouver numbers.

    Numbers follow the first appearance of each reference across every text passed with the same
    numbering_state (a dict from new_state(); updated in place on success). Returns
    (text_with_numbers, ordered_keys) where ordered_keys is the cumulative list of canonical keys.
    Raises MissingKeysError (all missing keys at once) and, if strict, UnverifiedKeysError for cited
    entries whose status is not ok."""
    state = numbering_state if numbering_state is not None else new_state()
    order, num = list(state['order']), dict(state['num'])
    missing, unverified = [], {}

    def repl(m):
        items = m.group(1).split(';')
        keys = []
        for it in items:
            im = _ITEM.match(it)
            if not im:
                return m.group(0)       # not a citation (e.g. an e-mail address in brackets)
            keys.append(im.group(1))
        numbers = []
        for k in keys:
            if k not in bib:
                missing.append(k)
                continue
            canon = bib[k]['key']
            if strict and not is_verified(bib[k]):
                unverified[canon] = bib[k].get('status') or 'no resolver data'
            if canon not in num:
                num[canon] = len(order) + 1
                order.append(canon)
            numbers.append(num[canon])
        return _format_numbers(numbers) if numbers else m.group(0)

    out = []
    for protected, chunk in _split_protected(text):
        out.append(chunk if protected else _BRACKET.sub(repl, chunk))
    if missing:
        raise MissingKeysError(missing)
    if unverified:
        raise UnverifiedKeysError(unverified)
    state['order'], state['num'] = order, num
    return ''.join(out), list(order)


# --------------------------------------------------------------------------- Vancouver formatting

def _initials(given):
    given = (given or '').strip()
    if not given:
        return ''
    toks = [t for t in re.split(r'[\s.]+', given) if t]
    out = ''
    for t in toks:
        if t.isupper() and len(t) <= 4:
            out += t                                   # already initials ("RTQ")
        else:
            out += ''.join(p[0] for p in t.split('-') if p)   # "Jean-Antoine" -> "JA"
    return out.upper()


def _author(a):
    fam, giv = a.get('family', '').strip(), _initials(a.get('given'))
    return (fam + ' ' + giv).strip()


def _authors(authors):
    names = [_author(a) for a in (authors or []) if a.get('family')]
    if len(names) > 6:
        names = names[:6] + ['et al']
    return ', '.join(names)


_ESC = re.compile(r'([\\`*_\[\]<>$])')


def _esc(s, on):
    return _ESC.sub(r'\\\1', s) if on else s


def _end(s):
    s = s.strip()
    return s if s.endswith(('.', '?', '!')) else s + '.'


def _month_name(n):
    return ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][n - 1]


def format_reference(e, escape=True):
    """One Vancouver reference (no list number)."""
    x = lambda s: _esc(str(s), escape)
    typ = e.get('type') or 'article'
    year = e.get('year')
    vol, iss, pages = e.get('volume'), e.get('issue'), e.get('pages')
    if pages:
        pages = re.sub(r'(?<=\w)\s*[-‐-‒]\s*(?=\w)', EN_DASH, str(pages))   # page ranges use an en dash
    container, publisher = e.get('container'), e.get('publisher')
    doi, arxiv, url = e.get('doi'), e.get('arxiv'), e.get('url')
    au = _authors(e.get('authors'))
    head = (x(_end(au)) + ' ') if au else ''
    title = x(_end(e.get('title') or ''))
    parts = [head + title]
    if typ == 'preprint':
        if arxiv and not doi:
            parts.append('arXiv:%s.' % arxiv + ((' %s.' % year) if year else ''))
        else:
            parts.append(x(_end(container or 'Preprint')) + ((' %s.' % year) if year else ''))
            if doi:
                parts.append('doi:%s' % x(doi))
    elif typ == 'book':
        seg = ''
        if container:
            seg = ('In: %s. ' % x(container)) if pages else ('%s. ' % x(container))
        if publisher:
            seg += x(publisher) + (('; %s' % year) if year else '') + '.'
        elif year:
            seg += '%s.' % year
        parts.append(seg.strip())
        if pages:
            parts.append('p. %s.' % x(pages))
        if doi:
            parts.append('doi:%s' % x(doi))
    elif typ == 'dataset':
        parts[0] = head + x(_end(e.get('title') or '').rstrip('.')) + ' [dataset].'
        pub = container or publisher
        if pub or year:
            parts.append(((x(pub) + ('; ' if year else '')) if pub else '') + (str(year) if year else '') + '.')
        if doi:
            parts.append('doi:%s' % x(doi))
    elif typ in ('software', 'webpage'):
        parts[0] = head + x(_end(e.get('title') or '').rstrip('.')) + (' [software].' if typ == 'software' else ' [Internet].')
        seg = (x(container) if container else '') + (('; ' + str(year)) if (container and year) else (str(year) if year else ''))
        ro = e.get('resolved_on') or ''
        mo = re.match(r'(\d{4})-(\d{2})-(\d{2})', ro)
        if mo:
            seg += ' [cited %s %s %d]' % (mo.group(1), _month_name(int(mo.group(2))), int(mo.group(3)))
        if seg.strip():
            parts.append(seg.strip() + '.')
        if url:
            parts.append('Available from: %s' % x(url))
    else:                                               # article (journal, proceedings)
        seg = x(_end(container)) if container else ''
        if year or vol or pages:
            ys = str(year) if year else ''
            if vol:
                ys += ';' + x(vol) + ('(%s)' % x(iss) if iss else '')
            if pages:
                ys += ':' + x(pages)
            seg = (seg + ' ' if seg else '') + ys + '.'
        if seg:
            parts.append(seg.strip())
        if doi:
            parts.append('doi:%s' % x(doi))
        elif arxiv:
            parts.append('arXiv:%s.' % arxiv)
        elif url:
            parts.append('Available from: %s' % x(url))
    return re.sub(r'\s+', ' ', ' '.join(p for p in parts if p)).strip()


def references_markdown(ordered_keys, bib, escape=True):
    """Numbered Vancouver list in Markdown: '1. Family GN, ... Title. Container. Year;Vol(Issue):Pages. doi:...'"""
    miss = [k for k in ordered_keys if k not in bib]
    if miss:
        raise MissingKeysError(miss)
    return '\n'.join('%d. %s' % (i, format_reference(bib[k], escape)) for i, k in enumerate(ordered_keys, 1)) + '\n'


# --------------------------------------------------------------------------- self-test

def _selftest():
    bib = {
        'zeta2020first': dict(key='zeta2020first', type='article', title='A first study of citation numbering', year=2020,
                              authors=[dict(family='Zeta', given='Anna B.'), dict(family='Beta', given='Jean-Pierre')],
                              container='Journal of Tests', volume='12', issue='3', pages='45' + EN_DASH + '67',
                              doi='10.1000/xyz.1', status='ok'),
        'alpha2021second': dict(key='alpha2021second', type='preprint', title='A second study, on arXiv only', year=2021,
                                authors=[dict(family='Alpha', given='Carl')] + [dict(family='Auth%d' % i, given='X') for i in range(1, 8)],
                                container='arXiv', arxiv='2101.00001', status='ok'),
        'gamma2022third': dict(key='gamma2022third', type='preprint', title='A third study on bioRxiv', year=2022,
                               authors=[dict(family='Gamma', given='R T Q')], container='bioRxiv',
                               doi='10.1101/2022.01.01.000001', status='ok'),
    }
    text = (
        'First [@zeta2020first]. Second [@alpha2021second, p. 4]. Both [@zeta2020first; @gamma2022third]. '
        'All [@gamma2022third; @alpha2021second; @zeta2020first].\n\n'
        '```python\nprint("[@zeta2020first]")\n```\n\n'
        'Code `[@alpha2021second]` and math $a[@nope2000x]b$ stay. An address [mail@example.org] and a link [@zeta2020first](http://x) stay.\n'
    )
    out, order = process(text, bib)
    print(out)
    assert 'First [1]. Second [2]. Both [1, 3]. All [1' + EN_DASH + '3].' in out, out
    assert order == ['zeta2020first', 'alpha2021second', 'gamma2022third'], order
    assert 'print("[@zeta2020first]")' in out and '`[@alpha2021second]`' in out and '$a[@nope2000x]b$' in out
    assert '[mail@example.org]' in out and '[@zeta2020first](http://x)' in out
    assert 'p. 4' not in out
    assert _format_numbers([3, 4, 5, 6]) == '[3' + EN_DASH + '6]' and _format_numbers([3, 5]) == '[3, 5]' and _format_numbers([1, 2]) == '[1, 2]'
    assert _format_numbers([1, 2, 3, 5, 7, 8, 9]) == '[1' + EN_DASH + '3, 5, 7' + EN_DASH + '9]'
    # numbering continues across files with a shared state
    st = new_state()
    t1, _ = process('x [@gamma2022third]', bib, st)
    t2, order2 = process('y [@zeta2020first; @gamma2022third]', bib, st)
    assert (t1, t2) == ('x [1]', 'y [1, 2]') and order2 == ['gamma2022third', 'zeta2020first']
    # missing keys: all are listed
    try:
        process('bad [@nope2020a; @zeta2020first] and [@nope2021b]', bib)
        raise AssertionError('expected MissingKeysError')
    except MissingKeysError as err:
        assert err.keys == ['nope2020a', 'nope2021b'], err.keys
        print('MissingKeysError ->', err)
    # an entry whose status is not ok is refused unless strict=False
    bib2 = dict(bib, gamma2022third=dict(bib['gamma2022third'], status='unresolved'))
    try:
        process('page [@gamma2022third]', bib2)
        raise AssertionError('expected UnverifiedKeysError')
    except UnverifiedKeysError as err:
        print('UnverifiedKeysError ->', err)
    assert process('page [@gamma2022third]', bib2, strict=False)[0] == 'page [1]'
    md = references_markdown(order, bib)
    print(md)
    lines = md.strip().split('\n')
    assert lines[0] == '1. Zeta AB, Beta JP. A first study of citation numbering. Journal of Tests. 2020;12(3):45' + EN_DASH + '67. doi:10.1000/xyz.1', lines[0]
    assert lines[1] == '2. Alpha C, Auth1 X, Auth2 X, Auth3 X, Auth4 X, Auth5 X, et al. A second study, on arXiv only. arXiv:2101.00001. 2021.', lines[1]
    assert lines[2] == '3. Gamma RTQ. A third study on bioRxiv. bioRxiv. 2022. doi:10.1101/2022.01.01.000001', lines[2]
    print('self-test passed')


def _cli(argv):
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='*', help='Markdown files, numbered in the order given')
    ap.add_argument('-o', '--out', default='cite-out', help='output directory')
    ap.add_argument('--ledger', default=str(LEDGER))
    ap.add_argument('--lenient', action='store_true', help='allow entries whose status is not ok')
    a = ap.parse_args(argv)
    if not a.files:
        _selftest()
        return 0
    bib = load_bib(a.ledger)
    state, out = new_state(), Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for f in a.files:
        txt, order = process(Path(f).read_text(encoding='utf-8'), bib, state, strict=not a.lenient)
        (out / Path(f).name).write_text(txt, encoding='utf-8')
    (out / 'references.md').write_text(references_markdown(state['order'], bib), encoding='utf-8')
    print('%d files, %d references -> %s' % (len(a.files), len(state['order']), out))
    return 0


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    raise SystemExit(_cli(sys.argv[1:]))
