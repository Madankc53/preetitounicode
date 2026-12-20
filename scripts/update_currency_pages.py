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
NRB_CSS = """<style>
.nrb-now{box-sizing:border-box;margin:20px 0;padding:18px;border:1px solid var(--line,rgba(127,127,127,.35));border-radius:16px;background:var(--card,rgba(127,127,127,.06));line-height:1.6;color:inherit}
.nrb-now h2{font-size:1.15rem;margin:0 0 .8rem;padding:0;border:0;color:inherit}
.nrb-now .t{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:0 0 .8rem}
.nrb-now .t div{background:var(--bg,rgba(127,127,127,.08));border:1px solid var(--line,rgba(127,127,127,.3));border-radius:12px;padding:12px 14px}
.nrb-now .t span{display:block;font-size:.72rem;font-weight:700;letter-spacing:.07em;text-transform:uppercase;opacity:.7}
.nrb-now .t b{display:block;font-size:1.45rem;line-height:1.3;font-variant-numeric:tabular-nums}
.nrb-now .t small{opacity:.7;font-size:.8rem}
.nrb-now p{margin:.5rem 0;color:inherit}
.nrb-now .m{font-size:.85rem;opacity:.75}
.nrb-now .w{overflow-x:auto;border:1px solid var(--line,rgba(127,127,127,.3));border-radius:12px}
.nrb-now table{width:100%;border-collapse:collapse;font-size:.92rem;min-width:300px;font-variant-numeric:tabular-nums}
.nrb-now th,.nrb-now td{text-align:left;white-space:nowrap;padding:8px 12px;border-bottom:1px solid var(--line,rgba(127,127,127,.25))}
.nrb-now tr:last-child td{border-bottom:0}
.nrb-now th{font-size:.74rem;text-transform:uppercase;letter-spacing:.05em;background:rgba(127,127,127,.1)}
@media (max-width:420px){.nrb-now{padding:14px}.nrb-now .t b{font-size:1.25rem}}
</style>"""

def block_pair(iso):
    r = rates[iso]; u = r['unit']; lab = f"{u} {iso}"; AMTS = [1, 10, 100, 500, 1000, 5000]
    rows = ''.join(f"<tr><td>{a*u:,} {iso}</td><td>Rs {n2(a*r['buy'])}</td><td>Rs {n2(a*r['sell'])}</td></tr>" for a in AMTS)
    return f'''<!-- nrb:start -->
  <section class="nrb-now" aria-labelledby="nrb-h">
    {NRB_CSS}
    <h2 id="nrb-h">{iso} to NPR today: Nepal Rastra Bank rate</h2>
    <div class="t"><div><span>Buying rate</span><b>Rs {n2(r['buy'])}</b><small>for {lab}</small></div><div><span>Selling rate</span><b>Rs {n2(r['sell'])}</b><small>for {lab}</small></div></div>
    <p>Official rate for {DATE}. The buying rate is what a bank pays you when you sell {iso}, for example when you send money home. Source: <a href="https://www.nrb.org.np/forex/" rel="noopener">Nepal Rastra Bank</a>.</p>
    <div class="w"><table><thead><tr><th>Amount</th><th>NPR (buying)</th><th>NPR (selling)</th></tr></thead><tbody>{rows}</tbody></table></div>
    <p class="m">Banks and money transfer companies add their own margin and fees, so the amount you receive may be lower. The converter above uses a separate public mid-market rate.</p>
  </section>
  <!-- nrb:end -->'''

def block_hub():
    rows = ''
    for iso in ['USD','AED','SAR','QAR','KWD','OMR','BHD','MYR','KRW','EUR','GBP','AUD','CAD','SGD','JPY','CNY','THB','CHF','INR']:
        if iso not in rates: continue
        r = rates[iso]; link = os.path.exists(os.path.join(ROOT, f'currency/{iso.lower()}-to-npr.html'))
        nm = f'<a href="/currency/{iso.lower()}-to-npr">{iso}</a>' if link else iso
        rows += f"<tr><td>{nm} <span style=\"opacity:.7\">{html.escape(r['name'])}</span></td><td>{r['unit']}</td><td>{n2(r['buy'])}</td><td>{n2(r['sell'])}</td></tr>"
    return f'''<!-- nrb:start -->
  <section class="nrb-now" aria-labelledby="nrb-h">
    {NRB_CSS}
    <h2 id="nrb-h">Nepal Rastra Bank exchange rates today ({DATE})</h2>
    <p>Official NPR buying and selling rates from <a href="https://www.nrb.org.np/forex/" rel="noopener">Nepal Rastra Bank</a>. Some currencies are quoted per 10 or 100 units. See all currencies on the <a href="/nrb-exchange-rates/">NRB exchange rates</a> page.</p>
    <div class="w"><table><thead><tr><th>Currency</th><th>Unit</th><th>Buy (NPR)</th><th>Sell (NPR)</th></tr></thead><tbody>{rows}</tbody></table></div>
  </section>
  <!-- nrb:end -->'''

def put(s, blk, anchor_re):
    if '<!-- nrb:start -->' in s:
        return re.sub(r'<!-- nrb:start -->.*?<!-- nrb:end -->', lambda m: blk, s, flags=re.S)
    m = re.search(anchor_re, s, re.S); assert m, 'anchor'
    return s[:m.end()] + '\n  ' + blk + s[m.end():]

CNAME = {'USD':'US Dollar','EUR':'Euro','GBP':'British Pound','AUD':'Australian Dollar','CAD':'Canadian Dollar','SGD':'Singapore Dollar','JPY':'Japanese Yen','CNY':'Chinese Yuan','AED':'UAE Dirham','SAR':'Saudi Riyal','QAR':'Qatari Riyal','KWD':'Kuwaiti Dinar','MYR':'Malaysian Ringgit','KRW':'South Korean Won','THB':'Thai Baht','OMR':'Omani Rial','BHD':'Bahraini Dinar','CHF':'Swiss Franc'}
changed = []
for iso in rates:
    p = os.path.join(ROOT, f'currency/{iso.lower()}-to-npr.html')
    if not os.path.exists(p): continue
    s = open(p, encoding='utf-8').read(); o = s
    anchor = r'<p class="lead">.*?</p>' if 'class="lead"' in s else r'<h1>.*?</h1>'
    s = put(s, block_pair(iso), anchor)
    r = rates[iso]; lab = f"{r['unit']} {iso}"
    if iso != 'INR':
        nm = CNAME.get(iso)
        if nm:
            # No rate in the snippet: it answered the query and cost clicks (AED page: 5.1K impressions, 1 click)
            s = re.sub(r'<title>.*?</title>', lambda m: f"<title>{iso} to NPR Converter: {nm} to Nepali Rupee Today</title>", s, 1)
            desc = f"Convert {nm} ({iso}) to Nepali rupees with today's NRB buying and selling rates. Amount calculator, quick table and remittance tips. Updated daily."
        else:
            s = re.sub(r'<title>.*?</title>', lambda m: f"<title>{iso} to NPR Today: {lab} = Rs {n2(r['buy'])} (NRB Rate) | Converter</title>", s, 1)
            desc = f"{lab} = Rs {n2(r['buy'])} (buying) and Rs {n2(r['sell'])} (selling) at Nepal Rastra Bank on {DATE}. {iso} to NPR converter with quick amounts and remittance notes."
        s = re.sub(r'(<meta name="description" content=")[^"]*', lambda m: m.group(1) + html.escape(desc, quote=True), s, 1)
    if s != o: open(p, 'w', encoding='utf-8').write(s); changed.append(iso)
hp = os.path.join(ROOT, 'currency/index.html'); s = open(hp, encoding='utf-8').read(); o = s
s = put(s, block_hub(), r'<div class="hero">.*?</div>')
if s != o: open(hp, 'w', encoding='utf-8').write(s); changed.append('hub')
print('updated', changed, 'for', d['date'][:10])
