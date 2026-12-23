#!/usr/bin/env python3
"""Write today's Nepali (BS) date into today-nepali-date/index.html as crawlable text and into the
meta description. The page's own JavaScript still shows the live date to visitors. Uses Nepal time
(UTC+5:45) and the canonical month table in scripts/bs_data.py. Idempotent; runs daily."""
import datetime as dt, html, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bs_data import CANONICAL, BASE_AD
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'today-nepali-date', 'index.html')
MONTH_NE = ['वैशाख','जेठ','आषाढ','श्रावण','भाद्र','असोज','कार्तिक','मंसिर','पौष','माघ','फाल्गुन','चैत्र']
MONTH_EN = ['Baisakh','Jestha','Ashadh','Shrawan','Bhadra','Ashwin','Kartik','Mangsir','Poush','Magh','Falgun','Chaitra']
DAY_NE = ['आइतबार','सोमबार','मंगलबार','बुधबार','बिहीबार','शुक्रबार','शनिबार']
DAY_EN = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday']
def ne(n): return str(n).translate(str.maketrans('0123456789', '०१२३४५६७८९'))

nst = dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=5, minutes=45)
ad = nst.date()
off = (ad - BASE_AD).days
if off < 0: sys.exit('date before table')
y = 2000
while y in CANONICAL and off >= sum(CANONICAL[y]): off -= sum(CANONICAL[y]); y += 1
if y not in CANONICAL: sys.exit('date beyond BS table')
m = 0
while off >= CANONICAL[y][m]: off -= CANONICAL[y][m]; m += 1
d = off + 1
dow = (ad.weekday() + 1) % 7  # Sunday = 0
adtxt = f"{ad.strftime('%B')} {ad.day}, {ad.year}"
en = f"Today is {DAY_EN[dow]}, {MONTH_EN[m]} {d}, {y} BS ({adtxt} AD) in Nepal."
nep = f"आज {DAY_NE[dow]}, {MONTH_NE[m]} {ne(d)} गते, {ne(y)} साल।"
blk = f'<!-- today:start --><p class="today-static" id="today-static" style="font-size:1.1rem;line-height:1.6;margin:.6rem 0 1rem;padding:12px 16px;border-left:4px solid #C0392B;border-radius:10px;background:rgba(127,127,127,.12);color:inherit"><strong>{html.escape(en)}</strong><br><span lang="ne">{nep}</span></p><!-- today:end -->'
desc = "Aaja ko miti (आजको मिति): see today's Nepali date in BS and AD, live in Nepal time, with weekday, tithi and a free BS to AD date converter."  # no date in the snippet: it answered the query and cost clicks

s = open(P, encoding='utf-8').read(); o = s
if '<!-- today:start -->' in s:
    s = re.sub(r'<!-- today:start -->.*?<!-- today:end -->', lambda mm: blk, s, flags=re.S)
else:
    a = re.search(r'(<div class="intro-box">\s*<h1>.*?</h1>)', s, re.S); assert a
    s = s[:a.end()] + '\n    ' + blk + s[a.end():]
s = re.sub(r'(<meta name="description" content=")[^"]*', lambda mm: mm.group(1) + html.escape(desc, quote=True), s, count=1)
if s != o: open(P, 'w', encoding='utf-8').write(s)
print(en, '|', 'changed' if s != o else 'unchanged')


# ---- also show today's date on the calendar pages for the current BS year ------------------------
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
MFILE = ['baishak','jestha','ashadh','shrawan','bhadra','ashoj','kartik','mangsir','poush','magh','falgun','chaitra']
HIDE = ("<script>(function(){var e=document.querySelector('.today-cal');if(!e)return;"
        "var n=new Date(Date.now()+(5*60+45)*6e4).toISOString().slice(0,10);if(e.getAttribute('data-ad')!==n)e.remove();})();</script>")
def cal_block(extra):
    return (f'<!-- todaycal:start --><p class="today-cal" data-ad="{ad.isoformat()}" style="margin:.6rem 0 1rem;padding:12px 16px;border-left:4px solid #C0392B;border-radius:10px;background:rgba(127,127,127,.12);color:inherit;line-height:1.6">'
            f'<strong>{html.escape(en)}</strong> {extra}</p>{HIDE}<!-- todaycal:end -->')
targets = [(f'nepali-calendar-{y}/index.html', 'See <a href="/today-nepali-date/">today\'s Nepali date</a> live.'),
           (f'nepali-calendar-{y}/{MFILE[m]}-{y}.html', 'See <a href="/today-nepali-date/">today\'s Nepali date</a> live.')]
for rel, extra in targets:
    fp = os.path.join(ROOT, rel)
    if not os.path.exists(fp): print('skip (missing)', rel); continue
    t = open(fp, encoding='utf-8').read(); o2 = t
    b = cal_block(extra)
    if '<!-- todaycal:start -->' in t:
        t = re.sub(r'<!-- todaycal:start -->.*?<!-- todaycal:end -->', lambda mm: b, t, flags=re.S)
    else:
        a = re.search(r'<h1[^>]*>.*?</h1>', t, re.S)
        if not a: print('skip (no h1)', rel); continue
        t = t[:a.end()] + '\n  ' + b + t[a.end():]
    if t != o2: open(fp, 'w', encoding='utf-8').write(t)
    print('calendar', rel, 'changed' if t != o2 else 'unchanged')

# remove the block from calendar pages that are no longer the current year/month page
import glob
keep = {os.path.normpath(os.path.join(ROOT, r)) for r, _ in targets}
for fp in glob.glob(os.path.join(ROOT, 'nepali-calendar-*', '*.html')):
    if os.path.normpath(fp) in keep: continue
    t = open(fp, encoding='utf-8').read()
    if '<!-- todaycal:start -->' in t:
        t2 = re.sub(r'\n?  <!-- todaycal:start -->.*?<!-- todaycal:end -->', '', t, flags=re.S)
        open(fp, 'w', encoding='utf-8').write(t2); print('removed stale block from', os.path.relpath(fp, ROOT))

# ---- date-converter: fill the "today" widgets in the HTML itself (they were "—" until JavaScript ran) -----
NP_M_NP_DC = ['बैशाख','जेष्ठ','आषाढ','श्रावण','भाद्र','आश्विन','कार्तिक','मंसिर','पौष','माघ','फाल्गुन','चैत्र']
dcp = os.path.join(ROOT, 'date-converter', 'index.html')
if os.path.exists(dcp):
    t = open(dcp, encoding='utf-8').read(); o3 = t
    longdate = f"{ad.strftime('%B')} {ad.day}, {ad.year}"
    vals = {
        'tw-bs': f"{d} {MONTH_EN[m]} {y} BS",
        'tw-np': f"{d} {NP_M_NP_DC[m]} {y}",
        'tw-ad': f"{ad.isoformat()} AD",
        'tw-day': f"{DAY_EN[dow]} · {longdate}",
        'sw-bs': f"{d} {MONTH_EN[m]} {y} BS",
        'sw-ad': f"{ad.isoformat()} AD",
        'sw-day': f"{DAY_EN[dow]} · {MONTH_EN[m]}",
    }
    for k, v in vals.items():
        t = re.sub(r'(id="%s"[^>]*>)[^<]*(</)' % k, lambda mm: mm.group(1) + v + mm.group(2), t, count=1)
    if t != o3: open(dcp, 'w', encoding='utf-8').write(t)
    print('date-converter', 'changed' if t != o3 else 'unchanged')
