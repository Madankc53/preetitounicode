#!/usr/bin/env python3
"""Write the latest published gold/silver rate (data/gold-silver.json) into the rate cards of
gold-silver-price/index.html as crawlable text (the page's JavaScript re-fills the same cards), plus
the heading, status line, title and description. Idempotent. Fails closed: bad or missing data leaves
the page untouched."""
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
D = f"{day.strftime('%B')} {day.day}, {day.year}"
g10 = d.get('gold_per_10g') or g / TOLA * 10
s10 = d.get('silver_per_10g') or s_ / TOLA * 10

def chip(idv, now, prev):
    if not prev or prev == now: return f'<span class="chg" id="{idv}" hidden></span>'
    up = now > prev
    return f'<span class="chg {"up" if up else "dn"}" id="{idv}" title="Change from the previous published rate">{"▲" if up else "▼"} Rs. {inr(abs(now - prev))}</span>'

s = open(P, encoding='utf-8').read(); o = s
def sub(pattern, repl):
    global s
    s, n = re.subn(pattern, lambda m: repl, s, count=1, flags=re.S); assert n == 1, pattern
sub(r'<h2 class="rate-h" id="rate-h">.*?</h2>', f'<h2 class="rate-h" id="rate-h">Gold and silver rate in Nepal: {D}</h2>')
sub(r'<b id="g1">.*?</b>', f'<b id="g1">Rs. {inr(g)}</b>')
sub(r'<span id="g10">.*?</span>', f'<span id="g10">Rs. {inr(g10)}</span>')
sub(r'<span class="chg[^"]*" id="gchg"[^>]*></span>|<span class="chg[^"]*" id="gchg"[^>]*>.*?</span>', chip('gchg', g, d.get('gold_per_tola_previous')))
sub(r'<b id="s1">.*?</b>', f'<b id="s1">Rs. {inr(s_)}</b>')
sub(r'<span id="s10">.*?</span>', f'<span id="s10">Rs. {inr(s10)}</span>')
sub(r'<span class="chg[^"]*" id="schg"[^>]*></span>|<span class="chg[^"]*" id="schg"[^>]*>.*?</span>', chip('schg', s_, d.get('silver_per_tola_previous')))
sub(r'<p class="status" id="status"[^>]*>.*?</p>', f'<p class="status" id="status" aria-live="polite">Rate date: {day.isoformat()} · source: FENEGOSIDA · per tola, excluding making charges and taxes</p>')
sub(r'<p class="status" id="rate-note">.*?</p>', "<p class=\"status\" id=\"rate-note\">Hallmarked (chhapawal) gold and silver rate published by the Federation of Nepal Gold and Silver Dealers' Association (FENEGOSIDA). No new rate is published on Saturdays and public holidays.</p>")
s = s.replace('<div class="stat rates" id="stat" hidden>', '<div class="stat rates" id="stat">')
title = f"Gold Price in Nepal Today: Rs {inr(g)} per Tola | Silver Rate"
desc = f"Gold price in Nepal: Rs {inr(g)} per tola, silver Rs {inr(s_)} per tola (FENEGOSIDA rate for {D}). Per 10 gram price and a gold and silver value calculator."
sub(r'<title>.*?</title>', f'<title>{title}</title>')
s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(desc, quote=True), s, count=1)
if s != o: open(P, 'w', encoding='utf-8').write(s)
print('gold page', 'changed' if s != o else 'unchanged', '|', title)
