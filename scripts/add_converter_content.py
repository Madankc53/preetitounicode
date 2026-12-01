#!/usr/bin/env python3
"""Add the text sections, FAQs and FAQPage/BreadcrumbList JSON-LD to
land-converter/index.html and unit-converter/index.html. Idempotent (marker: seo-extra)."""
import json, re, html
SQM = 0.09290304
def f(x, d=2):
    s = f"{x:,.{d}f}"
    return s.rstrip('0').rstrip('.') if '.' in s else s

CSS = """<style>
.seo-extra{box-sizing:border-box;width:100%;max-width:900px;margin:2rem auto;padding:0 16px;color:#1f2937;line-height:1.7;font-size:.97rem}
.seo-extra h2{font-size:1.25rem;margin:1.8rem 0 .6rem;color:#0f172a}
.seo-extra .tw{overflow-x:auto;border:1px solid #e2e8f0;border-radius:12px;margin:.8rem 0}
.seo-extra table{width:100%;border-collapse:collapse;font-size:.9rem;min-width:420px}
.seo-extra th,.seo-extra td{padding:9px 10px;text-align:left;border-bottom:1px solid #e2e8f0}
.seo-extra th{background:#f1f5f9}
.seo-extra details{border:1px solid #e2e8f0;border-radius:10px;padding:10px 14px;margin:8px 0;background:#fff}
.seo-extra summary{cursor:pointer;font-weight:600}
.seo-extra details p{margin:.5rem 0 0}
</style>"""

def table(head, rows):
    h = ''.join(f'<th>{c}</th>' for c in head)
    r = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in row) + '</tr>' for row in rows)
    return f'<div class="tw"><table><thead><tr>{h}</tr></thead><tbody>{r}</tbody></table></div>'

def faq_html(faqs):
    return ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in faqs)

def ld(faqs, name, path):
    base = "https://converter.thenepal.io"
    data = [
     {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
        {"@type":"Question","name":re.sub('<[^>]+>','',q),"acceptedAnswer":{"@type":"Answer","text":re.sub('<[^>]+>','',a)}} for q,a in faqs]},
     {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":"Home","item":base+"/"},
        {"@type":"ListItem","position":2,"name":name,"item":base+path}]}]
    return ''.join(f'<script type="application/ld+json">{json.dumps(d,ensure_ascii=False)}</script>' for d in data)

# ---------------- LAND ----------------
ropani=5476; aana=ropani/16; paisa=ropani/64; daam=ropani/256
bigha=72900; kattha=bigha/20; dhur=bigha/400
ex1=3*ropani+8*aana; ex2=5*kattha+10*dhur
land_faqs=[
 ("How many square feet are in 1 ropani?", f"1 ropani = 5,476 square feet = {f(ropani*SQM)} square metres. It is made of 16 aana, 64 paisa or 256 daam."),
 ("How many square feet are in 1 aana?", f"1 aana = {f(aana)} square feet = {f(aana*SQM)} square metres. 16 aana make 1 ropani."),
 ("How many square feet are in 1 bigha?", f"1 bigha = 72,900 square feet = {f(bigha*SQM)} square metres. It equals 20 kattha or 400 dhur."),
 ("How many kattha are in 1 bigha?", "1 bigha = 20 kattha. 1 kattha = 20 dhur, so 1 bigha = 400 dhur."),
 ("How many ropani are in 1 bigha?", f"1 bigha is about {f(bigha/ropani)} ropani (72,900 ÷ 5,476). In the other direction, 1 ropani is about {f(ropani/bigha,4)} bigha."),
 ("Which system is used where in Nepal?", "The ropani-aana-paisa-daam system is used in the hill and mountain districts, including the Kathmandu valley. The bigha-kattha-dhur system is used in the Terai. This converter has a tab for each."),
 ("Is this converter accurate for land registration?", "It uses the standard conversion factors, so the maths is exact. For a sale, registration or tax matter, always follow the area written on the lalpurja (land ownership certificate) and confirm it with the Land Revenue (Malpot) office."),
]
land_body = f"""<section class="seo-extra">
<h2>Ropani, Aana, Paisa, Daam to square feet and square metres</h2>
<p>The hill system of Nepal (used in the Kathmandu valley and the hill districts) counts land in ropani, aana, paisa and daam.</p>
{table(['Unit','Equals','Square feet','Square metres'],[
 ['1 ropani','16 aana = 64 paisa = 256 daam','5,476',f(ropani*SQM)],
 ['1 aana','4 paisa = 16 daam',f(aana),f(aana*SQM)],
 ['1 paisa','4 daam',f(paisa),f(paisa*SQM)],
 ['1 daam','',f(daam),f(daam*SQM)]])}
<h2>Bigha, Kattha, Dhur to square feet and square metres</h2>
<p>The Terai system counts land in bigha, kattha and dhur.</p>
{table(['Unit','Equals','Square feet','Square metres'],[
 ['1 bigha','20 kattha = 400 dhur','72,900',f(bigha*SQM)],
 ['1 kattha','20 dhur',f(kattha),f(kattha*SQM)],
 ['1 dhur','',f(dhur),f(dhur*SQM)]])}
<h2>Hill and Terai units compared</h2>
{table(['Convert','Result'],[
 ['1 bigha in ropani',f"{f(bigha/ropani)} ropani"],
 ['1 kattha in ropani',f"{f(kattha/ropani,3)} ropani"],
 ['1 ropani in kattha',f"{f(ropani/kattha,3)} kattha"],
 ['1 ropani in bigha',f"{f(ropani/bigha,4)} bigha"]])}
<h2>Worked examples</h2>
<ul>
<li><strong>3 ropani 8 aana in square feet:</strong> 3 × 5,476 + 8 × {f(aana)} = 16,428 + 2,738 = <strong>{f(ex1)} sq ft</strong> ({f(ex1*SQM)} m²).</li>
<li><strong>5 kattha 10 dhur in square feet:</strong> 5 × 3,645 + 10 × {f(dhur)} = 18,225 + 1,822.5 = <strong>{f(ex2)} sq ft</strong> ({f(ex2*SQM)} m²).</li>
<li><strong>2,000 sq ft in ropani:</strong> 2,000 ÷ 5,476 = <strong>{f(2000/ropani,3)} ropani</strong>, about {f(2000/aana,2)} aana.</li>
</ul>
<h2>Frequently asked questions</h2>
{faq_html(land_faqs)}
<p>Related: <a href="/unit-converter/">Unit converter</a> · <a href="/emi-calculator/">EMI calculator</a> · <a href="/today-nepali-date/">Today's Nepali date</a></p>
</section>
"""

# ---------------- UNIT ----------------
unit_faqs=[
 ("How many centimetres are in an inch?", "1 inch = 2.54 centimetres exactly. 1 foot = 12 inches = 30.48 cm."),
 ("How do I convert Fahrenheit to Celsius?", "°C = (°F − 32) × 5/9. For example, 98.6 °F = 37 °C. To go the other way, °F = °C × 9/5 + 32."),
 ("How many pounds are in a kilogram?", "1 kg = 2.20462 lb. 1 lb = 0.45359237 kg (453.59 g)."),
 ("How many square feet are in a square metre?", "1 m² = 10.7639 sq ft. 1 sq ft = 0.092903 m². For Nepali land units such as ropani or bigha, use the land converter."),
 ("How many kilometres are in a mile?", "1 mile = 1.609344 km. 1 km = 0.621371 mile."),
 ("How many millilitres are in a litre and a US gallon?", "1 litre = 1,000 ml. 1 US gallon = 3.78541 litres."),
 ("How many grams are in a tola?", "In Nepal, gold and silver are sold by the tola: 1 tola = 11.664 grams. See today's rates on the gold and silver price page."),
]
unit_body=f"""<section class="seo-extra">
<h2>Common conversions</h2>
{table(['Type','Conversion'],[
 ['Length','1 inch = 2.54 cm · 1 foot = 30.48 cm · 1 yard = 0.9144 m · 1 mile = 1.609344 km'],
 ['Weight','1 kg = 2.20462 lb · 1 lb = 453.59 g · 1 oz = 28.35 g'],
 ['Temperature','°F = °C × 9/5 + 32 · K = °C + 273.15'],
 ['Area','1 m² = 10.7639 sq ft · 1 hectare = 10,000 m² · 1 acre = 4,046.86 m²'],
 ['Volume','1 litre = 1,000 ml · 1 US gallon = 3.78541 litres']])}
<h2>Temperature quick reference</h2>
{table(['Celsius','Fahrenheit','Meaning'],[
 ['0 °C','32 °F','Water freezes'],['20 °C','68 °F','Room temperature'],['37 °C','98.6 °F','Normal body temperature'],['100 °C','212 °F','Water boils (sea level)']])}
<h2>Nepal-specific units</h2>
<p>Land in Nepal is measured in ropani, aana, bigha and kattha: use the <a href="/land-converter/">land converter</a>. Gold and silver are sold by the tola (1 tola = 11.664 g): see <a href="/gold-silver-price/">today's gold and silver price</a>.</p>
<h2>Frequently asked questions</h2>
{faq_html(unit_faqs)}
</section>
"""

JOBS=[("land-converter/index.html","Land Converter","/land-converter/",land_faqs,land_body,
        None),
      ("unit-converter/index.html","Unit Converter","/unit-converter/",unit_faqs,unit_body,
        ("Unit Converter: Length, Weight, Temperature, Area | एकाई रूपान्तरण"))]
for path,name,url,faqs,body,newtitle in JOBS:
    s=open(path,encoding='utf-8').read()
    if 'class="seo-extra"' in s: print('skip',path); continue
    s=s.replace('</head>',CSS+ld(faqs,name,url)+'</head>',1)
    m=re.search(r'<!-- =+ AUTOMATIC FOOTER',s); assert m,path
    s=s[:m.start()]+body+s[m.start():]
    if newtitle: s=re.sub(r'<title>.*?</title>',f'<title>{newtitle}</title>',s,1)
    open(path,'w',encoding='utf-8').write(s); print('ok',path)
