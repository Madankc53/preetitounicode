#!/usr/bin/env python3
"""Make next year's page for a fixed-date festival from last year's page.

Fixed-date festivals (same BS date every year, or fixed in the AD calendar):
prithvi-jayanti (Poush 27), shahid-diwas (Magh 16), prajatantra-diwas (Falgun 7),
maghe-sankranti (Magh 1), christmas-nepal (Dec 25).
Lunar festivals (Holi, Shivaratri, Lhosar, Dashain, Tihar...) are NOT handled:
their dates come from the government holiday list.

Two steps, so nothing wrong can go live by accident:

  1. DRAFT (default)   python3 scripts/make_festival_year.py prithvi-jayanti 2084
       Writes 2084/prithvi-jayanti.html with robots "noindex, nofollow", all dates,
       weekdays, years, JSON-LD and the countdown target updated from scripts/bs_data.py.
       Anything that needs a human is marked <!--REVIEW: ...--> and listed in the report:
         - sentences about holiday lists, weekends or working days
         - links to pages that do not exist for the new year (those are removed/unwrapped)
       Edit the draft until no REVIEW markers remain.

  2. PUBLISH           python3 scripts/make_festival_year.py prithvi-jayanti 2084 --publish
       Refuses while any REVIEW marker remains. Otherwise sets "index, follow", adds the
       page to sitemap.xml, and adds a "Next year" link on last year's page.
       Add --holiday-confirmed only after the new year's holiday list is published and
       you have checked that the page's holiday wording matches it.

Use the word `all` instead of a festival name to do every festival at once:
  python3 scripts/make_festival_year.py all 2084
"""
import argparse, datetime, html, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'scripts'))
from bs_data import CANONICAL as C  # noqa: E402

SITE = 'https://converter.thenepal.io'
FEST = {  # slug: (kind, month, day, short name)
    'prithvi-jayanti': ('bs', 9, 27, 'Prithvi Jayanti'),
    'shahid-diwas': ('bs', 10, 16, "Martyrs' Day"),
    'prajatantra-diwas': ('bs', 11, 7, 'Democracy Day'),
    'maghe-sankranti': ('bs', 10, 1, 'Maghe Sankranti'),
    'christmas-nepal': ('ad', 12, 25, 'Christmas'),
}
BS_EPOCH = datetime.date(1943, 4, 14)  # 2000-01-01 BS
MN = ['Baishakh', 'Jestha', 'Ashadh', 'Shrawan', 'Bhadra', 'Ashwin', 'Kartik', 'Mangsir', 'Poush', 'Magh', 'Falgun', 'Chaitra']
MNE = ['बैशाख', 'जेठ', 'असार', 'श्रावण', 'भाद्र', 'असोज', 'कार्तिक', 'मंसिर', 'पौष', 'माघ', 'फाल्गुन', 'चैत्र']
WD = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']  # python weekday()
WDNE = ['सोमबार', 'मङ्गलबार', 'बुधबार', 'बिहीबार', 'शुक्रबार', 'शनिबार', 'आइतबार']
DEV = str.maketrans('0123456789', '०१२३४५६७८९')
REVIEW_RE = re.compile(r'holiday list|weekend|weekly holiday|working day|regular working|Holiday status|public holiday', re.I)


def bs_to_date(y, m, d):
    n = sum(sum(C[i]) for i in range(2000, y)) + sum(C[y][:m - 1]) + d - 1
    return BS_EPOCH + datetime.timedelta(days=n)


def date_to_bs(dt):
    n = (dt - BS_EPOCH).days
    y = 2000
    while n >= sum(C[y]):
        n -= sum(C[y]); y += 1
    m = 0
    while n >= C[y][m]:
        n -= C[y][m]; m += 1
    return y, m + 1, n + 1


def occurrence(slug, bs_year):
    kind, m, d, _ = FEST[slug]
    if kind == 'bs':
        dt = bs_to_date(bs_year, m, d)
    else:  # fixed AD date; December falls in BS year = AD year + 57
        dt = datetime.date(bs_year - 57, m, d)
    by, bm, bd = date_to_bs(dt)
    assert by == bs_year, (slug, bs_year, by)
    return dict(dt=dt, by=by, bm=bm, bd=bd)


def page_path(year, slug):
    return os.path.join(ROOT, str(year), slug + '.html')


def forms(o):
    """Every way a date is written on these pages: ordered most specific first."""
    dt = o['dt']; wd = dt.weekday(); M = dt.strftime('%B'); m3 = dt.strftime('%b'); D = dt.day
    bsm = MN[o['bm'] - 1]; bsd = o['bd']; by = o['by']
    ne = f"{MNE[o['bm']-1]} {str(bsd).translate(DEV)} गते, {WDNE[wd]}"
    return [
        ('wd_long', f'{WD[wd]}, {M} {D}, {dt.year}'),
        ('wd_short', f'{WD[wd][:3]}, {m3} {D}, {dt.year}'),
        ('ne_head', ne),
        ('bs_full_bs', f'{bsm} {bsd}, {by} BS'),
        ('bs_full', f'{bsm} {bsd}, {by}'),
        ('ad_long', f'{M} {D}, {dt.year}'),
        ('ad_short_y', f'{m3} {D}, {dt.year}'),
        ('iso', dt.isoformat()),
        ('ad_dm', f'{D} {M} {dt.year}'),
        ('ad_short', f'{m3} {D}'),
        ('ad_long_nd', f'{M} {D}'),
        ('bs_short', f'{bsm} {bsd}'),
    ]


def exists_for(href):
    """Does the page a link points to exist in the repo?"""
    h = re.sub(r'^(https?:)?//converter\.thenepal\.io', '', href).split('#')[0].split('?')[0]
    if not h.startswith('/'):
        return True
    if re.search(r'\.(png|jpg|jpeg|svg|webp|ico|css|js|json|xml|txt|ics)$', h):
        return os.path.exists(os.path.join(ROOT, h.lstrip('/')))
    p = h.strip('/')
    cands = [p + '.html', os.path.join(p, 'index.html')] if p else ['index.html']
    return any(os.path.exists(os.path.join(ROOT, c)) for c in cands)


def make_draft(slug, year, out=None, holiday_confirmed=False):
    old, new = occurrence(slug, year - 1), occurrence(slug, year)
    src = page_path(year - 1, slug)
    if not os.path.exists(src):
        sys.exit(f'No page to copy from: {src}')
    s = open(src, encoding='utf8').read()

    # protect the "last reviewed" stamp and the by-year table from the global year swap
    s = re.sub(r'Last reviewed [A-Z][a-z]{2,8} \d{4}', '@@REVIEWED@@', s)

    # 1. composite date strings (old -> new), most specific first
    for (kn, ov), (_, nv) in zip(forms(old), forms(new)):
        if ov != nv:
            # ISO dates are followed by "T00:00:00+05:45" in the countdown script, so only digits may not touch them
            pat = (r'(?<!\d)' + re.escape(ov) + r'(?!\d)') if kn == 'iso' else (r'(?<![\w])' + re.escape(ov) + r'(?![\w])')
            s = re.sub(pat, nv, s)
    # 2. weekday phrases tied to the date ("falls on a Monday")
    s = re.sub(r'\b(falls on a|is on a|it is on a|on a) ' + WD[old['dt'].weekday()] + r'\b',
               lambda m: f"{m.group(1)} {WD[new['dt'].weekday()]}", s)
    s = re.sub(r'\b' + WD[old['dt'].weekday()] + r'\b(?=, which is)', WD[new['dt'].weekday()], s)
    # 3. years: BS year and (for AD-based festivals or AD mentions) the AD year
    s = s.replace(str(old['by']), str(new['by'])).replace(str(old['by']).translate(DEV), str(new['by']).translate(DEV))
    if old['dt'].year != new['dt'].year:
        s = s.replace(str(old['dt'].year), str(new['dt'].year))
    # 4. links to the new year's pages: drop what does not exist yet
    def fix_li(m):
        hrefs = re.findall(r'href="([^"]+)"', m.group(0))
        return '' if any(not exists_for(h) for h in hrefs) else m.group(0)
    s = re.sub(r'[ \t]*<li>(?:(?!</li>).)*</li>\n?', fix_li, s, flags=re.S)
    def unwrap(m):
        return m.group(2) if not exists_for(m.group(1)) else m.group(0)
    s = re.sub(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', unwrap, s, flags=re.S)
    # 5. "Last reviewed"
    today = datetime.date.today()
    s = s.replace('@@REVIEWED@@', f'Last reviewed {today.strftime("%b %Y")}')
    # 6. previous-year link at the top of the related list
    short = FEST[slug][3]
    prev = f'      <li>Previous year: <a href="{SITE}/{year-1}/{slug}">{short} {year-1}</a></li>\n'
    s = re.sub(r'(<h2 id="related">[^<]*</h2>\s*<ul>\n)', lambda m: m.group(1) + prev, s, 1)
    # 7. by-year table (Prithvi Jayanti style pages)
    s = rebuild_table(s, slug, year)
    # 8. keep it out of search until reviewed
    s = re.sub(r'<meta name="robots" content="[^"]*">', '<meta name="robots" content="noindex, nofollow">', s, 1)
    # 9. REVIEW markers
    n = 0
    def mark(m):
        nonlocal n
        txt = re.sub(r'<[^>]+>', ' ', m.group(0))
        if REVIEW_RE.search(txt):
            if holiday_confirmed and re.search(r'holiday list|Holiday status|public holiday', txt, re.I) \
                    and not re.search(r'weekend|weekly holiday|working day', txt, re.I):
                return m.group(0)
            n += 1
            return '<!--REVIEW: check holiday / weekday wording for the new year-->' + m.group(0)
        return m.group(0)
    s = re.sub(r'<(p|dd|li|summary)\b[^>]*>(?:(?!</\1>).)*</\1>', mark, s, flags=re.S)
    # self-check: the countdown target, JSON-LD dates and visible date must all be the new date
    iso = new['dt'].isoformat()
    bad = [x for x in re.findall(r'(?:new Date\("|"startDate": "|"endDate": ")(\d{4}-\d\d-\d\d)', s) if x != iso]
    if bad or iso not in s:
        sys.exit(f'{slug} {year}: ERROR date self-check failed (expected {iso}, found {bad or "none"}). Not written.')
    dest = out or page_path(year, slug)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    open(dest, 'w', encoding='utf8').write(s)
    leftovers = sorted({x for x in re.findall(r'\b(?:%d|%s)\b' % (old['by'], old['dt'].year), re.sub(r'<script.*?</script>', '', s, flags=re.S))})
    print(f'{slug} {year}: {new["dt"].strftime("%A, %B %d, %Y")} = {MN[new["bm"]-1]} {new["bd"]}, {new["by"]} BS  ->  {os.path.relpath(dest, ROOT)}')
    print(f'   REVIEW markers: {n} | leftover old-year tokens: {leftovers or "none"} (some are legitimate history)')
    return dest


def rebuild_table(s, slug, year):
    m = re.search(r'(<h2 id="years">.*?<tbody>\s*)(.*?)(\s*</tbody>)', s, re.S)
    if not m:
        return s
    rows = ''
    for y in range(year - 2, year + 5):
        dt = occurrence(slug, y)['dt']
        cur = ' <strong>(this page)</strong>' if y == year else ''
        rows += f'<tr><td>{y}{cur}</td><td>{dt.strftime("%A")}, {dt.strftime("%B")} {dt.day}, {dt.year}</td></tr>\n        '
    return s[:m.start(2)] + rows.strip() + s[m.end(2):]


def publish(slug, year, holiday_confirmed=False):
    p = page_path(year, slug)
    if not os.path.exists(p):
        sys.exit(f'Make the draft first: {p}')
    s = open(p, encoding='utf8').read()
    if '<!--REVIEW' in s:
        sys.exit(f'{slug}: {s.count("<!--REVIEW")} REVIEW marker(s) left. Fix the wording, delete the markers, then publish.')
    if not holiday_confirmed:
        ld = ' '.join(re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S))
        if re.search(r'holiday list', re.sub(r'<[^>]+>', ' ', s) + ld, re.I):
            sys.exit(f'{slug}: the page mentions the {year} holiday list. After the government publishes it and you have '
                     f'checked the wording (page text AND JSON-LD), re-run with --holiday-confirmed.')
    s = re.sub(r'<meta name="robots" content="[^"]*">',
               '<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large, max-video-preview:-1">', s, 1)
    open(p, 'w', encoding='utf8').write(s)
    # sitemap
    sm = os.path.join(ROOT, 'sitemap.xml'); x = open(sm, encoding='utf8').read()
    loc = f'{SITE}/{year}/{slug}'
    if loc not in x:
        entry = f'  <url>\n    <loc>{loc}</loc>\n    <lastmod>{datetime.date.today().isoformat()}</lastmod>\n  </url>\n'
        x = x.replace('</urlset>', entry + '</urlset>'); open(sm, 'w', encoding='utf8').write(x)
    # "Next year" link on last year's page
    q = page_path(year - 1, slug); t = open(q, encoding='utf8').read()
    if f'/{year}/{slug}' not in t:
        nxt = f'      <li>Next year: <a href="{loc}">{FEST[slug][3]} {year}</a></li>\n'
        t2 = re.sub(r'(<h2 id="related">[^<]*</h2>\s*<ul>\n)', lambda m: m.group(1) + nxt, t, 1)
        if t2 != t:
            open(q, 'w', encoding='utf8').write(t2)
    print(f'{slug} {year}: published (index, follow), added to sitemap, linked from {year-1}')


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('slug', nargs='?', help='one of: ' + ', '.join(FEST) + ', or all')
    ap.add_argument('year', type=int, help='BS year to create, e.g. 2084')
    ap.add_argument('--publish', action='store_true')
    ap.add_argument('--holiday-confirmed', action='store_true')
    ap.add_argument('--out', help='write the draft here instead of <year>/<slug>.html (testing)')
    a = ap.parse_args()
    slugs = list(FEST) if a.slug == 'all' else [a.slug]
    for sl in slugs:
        if sl not in FEST:
            sys.exit(f'Unknown festival: {sl}')
        if a.publish:
            publish(sl, a.year, a.holiday_confirmed)
        else:
            make_draft(sl, a.year, a.out and os.path.join(a.out, sl + '.html'), a.holiday_confirmed)
