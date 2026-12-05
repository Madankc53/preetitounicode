#!/usr/bin/env python3
"""Generate currency/<iso>-to-npr.html for more currencies, using aed-to-npr.html as the template,
then refresh the 'More currency converters' pill list on every pair page, the hub cards and the
site search. Re-run scripts/update_currency_pages.py afterwards (it adds the NRB rate block).
Idempotent."""
import re, os, glob, html
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); os.chdir(ROOT)

# iso: (flag, English name, Nepali name, about paragraph, quick-amount list)
NEW = {
 'OMR': ('🇴🇲', 'Omani rial', 'ओमानी रियाल',
   "Oman is a destination for Nepali migrant workers, and money sent home is converted from rials to rupees. The Omani rial is one of the highest-valued currencies per unit, so even a small amount in rials becomes a large amount in rupees. It is pegged to the US dollar, so its rate against the rupee mostly follows the dollar.", [1,5,10,50,100,500,1000]),
 'BHD': ('🇧🇭', 'Bahraini dinar', 'बहराइनी दिनार',
   "Bahrain is a destination for Nepali migrant workers, and money sent home is converted from dinars to rupees. The Bahraini dinar is one of the highest-valued currencies per unit. It is pegged to the US dollar, so its rate against the rupee mostly follows the dollar.", [1,5,10,50,100,500,1000]),
 'KRW': ('🇰🇷', 'South Korean won', 'दक्षिण कोरियाली वन',
   "South Korea is a destination for Nepali workers, including those placed through the government's Employment Permit System, and for students. One won is worth very little, so rates are usually quoted for 1,000 or 100 won; Nepal Rastra Bank quotes the won per 100 units. The won floats freely against other currencies.", [1000,5000,10000,50000,100000,500000,1000000]),
 'CAD': ('🇨🇦', 'Canadian dollar', 'क्यानेडियन डलर',
   "Canada is a popular destination for Nepali students and migrants, and tuition, rent and family remittances are often converted between Canadian dollars and rupees. The Canadian dollar floats against other currencies, so its rate changes with the market.", [1,10,50,100,500,1000,5000]),
 'SGD': ('🇸🇬', 'Singapore dollar', 'सिङ्गापुर डलर',
   "Many Nepalis work and study in Singapore, and money sent home is converted from Singapore dollars to rupees. The Singapore dollar is managed against a basket of currencies, and its rate against the rupee changes through the day.", [1,10,50,100,500,1000,5000]),
 'CNY': ('🇨🇳', 'Chinese yuan', 'चिनियाँ युआन',
   "China is Nepal's northern neighbour and a major trading partner, and the yuan is used for trade, study and travel payments. The yuan (renminbi) is managed by China's central bank, and its rate against the rupee follows its moves against the dollar and the Indian rupee.", [1,10,50,100,500,1000,5000]),
 'THB': ('🇹🇭', 'Thai baht', 'थाई बाहत',
   "Thailand is a popular destination for Nepali travellers and traders, so many people check the baht rate before a trip or a purchase. The baht floats against other currencies, and one baht is worth only a few rupees, so amounts are usually in the hundreds or thousands.", [1,10,50,100,500,1000,5000]),
 'CHF': ('🇨🇭', 'Swiss franc', 'स्विस फ्रांक',
   "The Swiss franc is used in Switzerland and Liechtenstein, and Nepali students, travellers and workers there convert francs to rupees. The franc is among the highest-valued major currencies per unit, so a small amount in francs becomes a large amount in rupees.", [1,10,50,100,500,1000,5000]),
}
FLAGS = {'USD':'🇺🇸','AED':'🇦🇪','SAR':'🇸🇦','QAR':'🇶🇦','KWD':'🇰🇼','MYR':'🇲🇾','EUR':'🇪🇺','GBP':'🇬🇧','AUD':'🇦🇺','JPY':'🇯🇵','INR':'🇮🇳'}
NAMES = {'USD':'US dollar','AED':'UAE dirham','SAR':'Saudi riyal','QAR':'Qatari riyal','KWD':'Kuwaiti dinar','MYR':'Malaysian ringgit','EUR':'Euro','GBP':'British pound','AUD':'Australian dollar','JPY':'Japanese yen','INR':'Indian rupee'}
for k, v in NEW.items(): FLAGS[k] = v[0]; NAMES[k] = v[1]
ORDER = ['USD','AED','SAR','QAR','KWD','OMR','BHD','MYR','KRW','EUR','GBP','AUD','CAD','SGD','JPY','CNY','THB','CHF','INR']

tpl = open('currency/aed-to-npr.html', encoding='utf-8').read()
tpl = re.sub(r'\s*<!-- nrb:start -->.*?<!-- nrb:end -->', '', tpl, flags=re.S)

def esc(s): return html.escape(s, quote=True).replace('&#x27;', '&#x27;')
for iso, (flag, name, ne, about, amts) in NEW.items():
    s = tpl
    s = s.replace('aed-to-npr', f'{iso.lower()}-to-npr')
    s = s.replace('यूएई दिर्हम', ne)
    s = s.replace('🇦🇪', flag)
    s = s.replace('UAE dirham', name)
    if iso == 'KRW': s = s.replace('step="any" value="1"', 'step="any" value="1000"')  # 1 won is tiny; start at 1,000
    s = s.replace("var AMOUNTS = [1, 10, 50, 100, 500, 1000, 5000];", "var AMOUNTS = [%s];" % ', '.join(map(str, amts)))
    s = s.replace("var CODE = 'AED';", f"var CODE = '{iso}';")
    s = s.replace('AED', iso)
    # replace the About paragraph (the first <p> after the About heading)
    s, n = re.subn(r'(<h2>About the .*?</h2>\s*<p>).*?(</p>)', lambda m: m.group(1) + html.escape(about, quote=False) + m.group(2), s, 1, flags=re.S)
    assert n == 1
    assert 'AED' not in s and 'dirham' not in s.lower() and 'Emirates' not in s, iso
    open(f'currency/{iso.lower()}-to-npr.html', 'w', encoding='utf-8').write(s)

# refresh pills on every pair page that has them
for p in glob.glob('currency/*-to-npr.html'):
    s = open(p, encoding='utf-8').read()
    me = os.path.basename(p)[:3].upper()
    if 'class="pills"' not in s: continue
    links = ''.join(f'\n    <a href="/currency/{c.lower()}-to-npr">{FLAGS[c]} {c} → NPR</a>' for c in ORDER if c != me)
    new = f'<div class="pills">{links}\n    <a href="/currency/">All currencies</a>\n  </div>'
    s2 = re.sub(r'<div class="pills">.*?</div>', lambda m: new, s, 1, flags=re.S)
    if s2 != s: open(p, 'w', encoding='utf-8').write(s2)

# hub cards
hp = 'currency/index.html'; h = open(hp, encoding='utf-8').read()
for iso in NEW:
    if f'/currency/{iso.lower()}-to-npr' in h: continue
    card = f'      <a class="popular-card" href="/currency/{iso.lower()}-to-npr" style="text-decoration:none;color:inherit"><div class="currency-pair">{FLAGS[iso]} {iso} → NPR</div><div class="rate-value" style="font-size:.9rem">{NAMES[iso]}</div></a>\n'
    anchor = re.search(r'      <a class="popular-card" href="/currency/inr-to-npr".*?</a>\n', h, re.S)
    h = h[:anchor.start()] + card + h[anchor.start():]
open(hp, 'w', encoding='utf-8').write(h)

# site search
sp = 'search-database.js'; sd = open(sp, encoding='utf-8').read()
for iso in NEW:
    if f"/currency/{iso.lower()}-to-npr" in sd: continue
    entry = f"""    {{ 
        title: '{iso} to NPR', 
        url: '/currency/{iso.lower()}-to-npr', 
        category: 'Finance', 
        icon: '💱',
        keywords: ['{iso.lower()} to npr', '{NAMES[iso].lower()}', 'currency', 'exchange rate', 'nepali rupee']
    }},
"""
    a = sd.index("    { \n        title: 'KWD to NPR'")
    sd = sd[:a] + entry + sd[a:]
open(sp, 'w', encoding='utf-8').write(sd)
print('generated', ', '.join(NEW))
