#!/usr/bin/env python3
"""Write today's Nepal Rastra Bank rate into the HTML of each currency page, so the rate is
crawlable (not only loaded by JavaScript). Reads data/nrb-rates.json; run after update_nrb.py.
Idempotent: the block lives between <!-- nrb:start --> and <!-- nrb:end -->. Fails closed:
if the data file is missing or invalid, no page is touched."""
import json, re, sys, html, datetime as dt, os
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
d = json.load(open(os.path.join(ROOT, 'data/nrb-rates.json'), encoding='utf-8'))
rates = {r['iso3']: r for r in d['rates']}
if len(rates) < 5 or not re.match(r'\d{4}-\d{2}-\d{2}', d.get('date', '')): sys.exit('invalid nrb-rates.json')
day = dt.date.fromisoformat(d['date'][:10]); DATE = f"{day.strftime('%B')} {day.day}, {day.year}"

def n2(x): return f"{x:,.2f}"
def block_pair(iso):
    r = rates[iso]; u = r['unit']; lab = f"{u} {iso}"; AMTS = [1, 10, 100, 500, 1000, 5000]
    rows = ''.join(f"<tr><td>{a*u:,} {iso}</td><td>Rs {n2(a*r['buy'])}</td><td>Rs {n2(a*r['sell'])}</td></tr>" for a in AMTS)
    return f'''<!-- nrb:start -->
  <section class="nrb-now" style="margin:18px 0;padding:14px 16px;border:1px solid #e2e8f0;border-radius:12px;background:#fff;line-height:1.6">
    <h2 style="font-size:1.15rem;margin:0 0 .4rem">{iso} to NPR today: Nepal Rastra Bank rate</h2>
    <p style="margin:0 0 .6rem"><strong>{lab} = Rs {n2(r['buy'])}</strong> (buying rate) and Rs {n2(r['sell'])} (selling rate), for {DATE}. The buying rate is what a bank pays you when you sell {iso}, for example when you send money home. Source: <a href="https://www.nrb.org.np/forex/" rel="noopener">Nepal Rastra Bank</a>.</p>
    <div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:.92rem;min-width:300px"><thead><tr><th style="text-align:left;padding:6px;border-bottom:1px solid #e2e8f0">Amount</th><th style="text-align:left;padding:6px;border-bottom:1px solid #e2e8f0">NPR (buying)</th><th style="text-align:left;padding:6px;border-bottom:1px solid #e2e8f0">NPR (selling)</th></tr></thead><tbody>{rows}</tbody></table></div>
    <p style="margin:.6rem 0 0;font-size:.85rem;color:#64748b">Banks and money transfer companies add their own margin and fees, so the amount you receive may be lower. The converter above uses a separate public mid-market rate.</p>
  </section>
  <!-- nrb:end -->'''

def block_hub():
    rows = ''
    for iso in ['USD','AED','SAR','QAR','KWD','MYR','EUR','GBP','AUD','JPY','INR','OMR','BHD','KRW','CAD','SGD']:
        if iso not in rates: continue
        r = rates[iso]; link = os.path.exists(os.path.join(ROOT, f'currency/{iso.lower()}-to-npr.html'))
        nm = f'<a href="/currency/{iso.lower()}-to-npr">{iso}</a>' if link else iso
        rows += f"<tr><td>{nm} {html.escape(r['name'])}</td><td>{r['unit']}</td><td>{n2(r['buy'])}</td><td>{n2(r['sell'])}</td></tr>"
    return f'''<!-- nrb:start -->
  <section class="nrb-now" style="margin:18px 0;padding:14px 16px;border:1px solid #e2e8f0;border-radius:12px;background:#fff;line-height:1.6">
    <h2 style="font-size:1.25rem;margin:0 0 .4rem">Nepal Rastra Bank exchange rates today ({DATE})</h2>
    <p style="margin:0 0 .6rem">Official NPR buying and selling rates from <a href="https://www.nrb.org.np/forex/" rel="noopener">Nepal Rastra Bank</a>. Some currencies are quoted per 10 or 100 units. See all currencies on the <a href="/nrb-exchange-rates/">NRB exchange rates</a> page.</p>
    <div style="overflow-x:auto"><table style="width:100%;border-collapse:collapse;font-size:.92rem;min-width:360px"><thead><tr><th style="text-align:left;padding:6px">Currency</th><th style="text-align:left;padding:6px">Unit</th><th style="text-align:left;padding:6px">Buy (NPR)</th><th style="text-align:left;padding:6px">Sell (NPR)</th></tr></thead><tbody>{rows}</tbody></table></div>
  </section>
  <!-- nrb:end -->'''

def put(s, blk, anchor_re):
    if '<!-- nrb:start -->' in s:
        return re.sub(r'<!-- nrb:start -->.*?<!-- nrb:end -->', lambda m: blk, s, flags=re.S)
    m = re.search(anchor_re, s, re.S); assert m, 'anchor'
    return s[:m.end()] + '\n  ' + blk + s[m.end():]

changed = []
for iso in rates:
    p = os.path.join(ROOT, f'currency/{iso.lower()}-to-npr.html')
    if not os.path.exists(p): continue
    s = open(p, encoding='utf-8').read(); o = s
    anchor = r'<p class="lead">.*?</p>' if 'class="lead"' in s else r'<h1>.*?</h1>'
    s = put(s, block_pair(iso), anchor)
    r = rates[iso]; lab = f"{r['unit']} {iso}"
    if iso != 'INR':
        s = re.sub(r'<title>.*?</title>', lambda m: f"<title>{iso} to NPR Today: {lab} = Rs {n2(r['buy'])} (NRB Rate) | Converter</title>", s, 1)
        desc = f"{lab} = Rs {n2(r['buy'])} (buying) and Rs {n2(r['sell'])} (selling) at Nepal Rastra Bank on {DATE}. {iso} to NPR converter with quick amounts and remittance notes."
        s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(desc, quote=True), s, 1)
    if s != o: open(p, 'w', encoding='utf-8').write(s); changed.append(iso)
hp = os.path.join(ROOT, 'currency/index.html'); s = open(hp, encoding='utf-8').read(); o = s
s = put(s, block_hub(), r'<div class="hero">.*?</div>')
if s != o: open(hp, 'w', encoding='utf-8').write(s); changed.append('hub')
print('updated', changed, 'for', d['date'][:10])
