#!/usr/bin/env python3
"""Write the latest published gold/silver rate (data/gold-silver.json) into gold-silver-price/index.html
as crawlable text, plus the title/description. The page's JavaScript still loads the same file for
the calculator. Idempotent. Fails closed: bad or missing data leaves the page untouched."""
import json, html, re, os, sys, datetime as dt
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
P = os.path.join(ROOT, 'gold-silver-price', 'index.html')
d = json.load(open(os.path.join(ROOT, 'data', 'gold-silver.json'), encoding='utf-8'))
g, s_ = d['gold_per_tola'], d['silver_per_tola']
day = dt.date.fromisoformat(d['date'])
if not (10_000 <= g <= 2_000_000 and 100 <= s_ <= 100_000): sys.exit('implausible data')
TOLA = 11.6638038
def inr(x):  # Indian digit grouping, e.g. 2,51,000
    x = str(int(round(x))); h, t = x[:-3], x[-3:]
    return (re.sub(r'\B(?=(\d{2})+(?!\d))', ',', h) + ',' + t) if h else t
def chg(now, prev):
    if not prev: return ''
    diff = now - prev
    return '' if diff == 0 else f" ({'up' if diff > 0 else 'down'} Rs {inr(abs(diff))} from the previous rate)"
D = f"{day.strftime('%B')} {day.day}, {day.year}"
blk = f'''<!-- gold:start -->
  <section class="gold-now" style="margin:16px 0;padding:14px 16px;border:1px solid #e2e8f0;border-radius:12px;background:#fff;line-height:1.7">
    <h2 style="font-size:1.15rem;margin:0 0 .4rem">Gold and silver rate in Nepal: {D}</h2>
    <p style="margin:0"><strong>Gold (hallmarked, per tola): Rs {inr(g)}</strong>{html.escape(chg(g, d.get('gold_per_tola_previous')))}<br>
    Gold per 10 grams: Rs {inr(d.get('gold_per_10g') or g / TOLA * 10)}<br>
    <strong>Silver per tola: Rs {inr(s_)}</strong>{html.escape(chg(s_, d.get('silver_per_tola_previous')))}<br>
    Silver per 10 grams: Rs {inr(d.get('silver_per_10g') or s_ / TOLA * 10)}</p>
    <p style="margin:.5rem 0 0;font-size:.88rem;color:#64748b">Rate published by the Federation of Nepal Gold and Silver Dealers' Association (FENEGOSIDA) for {D}. The federation does not publish a new rate on Saturdays and public holidays. Prices exclude making charges and taxes.</p>
  </section>
  <!-- gold:end -->'''
s = open(P, encoding='utf-8').read(); o = s
if '<!-- gold:start -->' in s:
    s = re.sub(r'<!-- gold:start -->.*?<!-- gold:end -->', lambda m: blk, s, count=1, flags=re.S)
else:
    a = re.search(r'<p class="lead">.*?</p>', s, re.S); assert a
    s = s[:a.end()] + '\n  ' + blk + s[a.end():]
title = f"Gold Price in Nepal Today: Rs {inr(g)} per Tola | Silver Rate"
desc = f"Gold price in Nepal: Rs {inr(g)} per tola, silver Rs {inr(s_)} per tola (FENEGOSIDA rate for {D}). Per 10 gram price and a gold and silver value calculator."
s = re.sub(r'<title>.*?</title>', lambda m: f'<title>{title}</title>', s, count=1)
s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(desc, quote=True), s, count=1)
if s != o: open(P, 'w', encoding='utf-8').write(s)
print('gold page', 'changed' if s != o else 'unchanged', '|', title)
