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
blk = f'<!-- today:start --><p class="today-static" id="today-static" style="font-size:1.1rem;line-height:1.6;margin:.4rem 0 .8rem"><strong>{html.escape(en)}</strong><br><span lang="ne">{nep}</span></p><!-- today:end -->'
desc = f"Today: {DAY_EN[dow]}, {MONTH_EN[m]} {d}, {y} BS = {adtxt} AD. Aaja ko miti (आजको मिति) live in Nepal time, with tithi and a free BS to AD converter."

s = open(P, encoding='utf-8').read(); o = s
if '<!-- today:start -->' in s:
    s = re.sub(r'<!-- today:start -->.*?<!-- today:end -->', lambda mm: blk, s, flags=re.S)
else:
    a = re.search(r'(<div class="intro-box">\s*<h1>.*?</h1>)', s, re.S); assert a
    s = s[:a.end()] + '\n    ' + blk + s[a.end():]
s = re.sub(r'(<meta name="description" content=")[^"]*', lambda mm: mm.group(1) + html.escape(desc, quote=True), s, count=1)
if s != o: open(P, 'w', encoding='utf-8').write(s)
print(en, '|', 'changed' if s != o else 'unchanged')
