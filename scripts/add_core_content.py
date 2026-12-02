#!/usr/bin/env python3
"""FAQ sections + FAQPage/BreadcrumbList/WebApplication JSON-LD for the core legacy-font pages.
Idempotent (marker 'seo-extra' for body sections, 'FAQPage' for schema)."""
import re, json, html, importlib.util, sys
spec = importlib.util.spec_from_file_location('c', 'scripts/add_converter_content.py')
src = open('scripts/add_converter_content.py', encoding='utf-8').read()
# reuse CSS/table/faq_html/ld helpers only (everything before the LAND section)
ns = {}
exec(src.split('# ---------------- LAND ----------------')[0], ns)
CSS, faq_html, ld = ns['CSS'], ns['faq_html'], ns['ld']
BASE = "https://converter.thenepal.io"

def webapp(name, desc, url):
    return '<script type="application/ld+json">' + json.dumps({"@context":"https://schema.org","@type":"WebApplication","name":name,"description":desc,"url":BASE+url,"applicationCategory":"UtilitiesApplication","operatingSystem":"Any","isAccessibleForFree":True,"offers":{"@type":"Offer","price":"0","priceCurrency":"NPR"}},ensure_ascii=False) + '</script>'

uni_faqs = [
 ("Why does the Preeti output look like English letters?", "Preeti is a legacy font. The text is stored as ordinary keyboard characters and shows as Nepali only when the Preeti font is applied. Paste the output into your document and set its font to Preeti (the font must be installed on the computer)."),
 ("Which fonts can I convert Unicode to?", "Choose Preeti or Kantipur in the font menu. Select the one your document, template or print workflow uses."),
 ("Can I convert an existing Word file from Unicode to Preeti?", "This page accepts TXT files for batch conversion and can export a new DOCX. It does not convert an existing DOCX. For a Word file, copy the text, convert it here, then paste it back and apply the Preeti font."),
 ("Is my text uploaded anywhere?", "No. Conversion runs in your browser, and pasted text and chosen files are not sent to a server."),
 ("Are conjuncts and vowel signs converted correctly?", "The converter handles the short-i vowel sign (ि), reph (र्) and common conjuncts, including ra conjuncts. Still check names, numbers and punctuation against your original before you print or publish."),
 ("Why would I convert Unicode back to Preeti?", "Unicode is better for websites, email and search. Reverse conversion is useful when an older Word template, print job or publishing system requires text encoded for the Preeti font."),
 ("Where can I get the Preeti font?", "See the Preeti font download page, then install the font and apply it to the converted text."),
]
uni_body = f"""<section class="seo-extra">
<h2>Frequently asked questions</h2>
{faq_html(uni_faqs)}
<p>Related: <a href="/preeti-to-unicode-converter/">Preeti to Unicode converter</a> · <a href="/download-preeti-font">Download Preeti font</a> · <a href="/nepali-font-conversion-guide/">Nepali font conversion guide</a></p>
</section>
"""

kan_faqs = [
 ("What is the difference between Kantipur and Preeti?", "Both are legacy Nepali fonts with almost the same keyboard layout for everyday letters. A few special keys, such as F and X, and some conjunct glyphs produce different characters, so choose the font that was used in the original text."),
 ("How do I know if my text is Kantipur or Preeti?", "Select some of the text in Word and read the font name in the font box. If you only have copied text, try both fonts and compare with the source. The Nepali font conversion guide shows how to tell them apart."),
 ("Why does my Nepali text look like English letters or symbols?", "Legacy fonts store Nepali as ordinary keyboard characters. Without the matching font the text looks like gibberish. Converting it to Unicode makes it display correctly everywhere."),
 ("Can I convert Unicode to Kantipur as well?", "Yes. Use the Unicode to Kantipur switch above the input box to go the other way."),
 ("Does this page keep my Word formatting?", "No. The upload box here extracts plain text from .docx files and downloads TXT. To convert a Word file and keep headings, bold and tables, use the Word upload on the main Preeti to Unicode converter, which also converts text set in a Kantipur font."),
 ("Is my text uploaded?", "No. Text and files are converted in your browser and are not sent to a server."),
 ("Why switch from Kantipur to Unicode?", "Unicode Nepali works on websites, email, social media, search and phones without installing any font, and it is easier to edit and share."),
]
kan_body = f"""<section class="seo-extra">
<h2>Frequently asked questions</h2>
{faq_html(kan_faqs)}
<p>Related: <a href="/preeti-to-unicode-converter/">Preeti to Unicode converter</a> · <a href="/unicode-to-preeti-converter/">Unicode to Preeti converter</a> · <a href="/nepali-font-conversion-guide/">Nepali font conversion guide</a></p>
</section>
"""

def guide_faqs(s):
    out=[]
    for m in re.finditer(r'<details class="faq-item">\s*<summary>(.*?)</summary>\s*<p>(.*?)</p>', s, re.S):
        out.append((html.unescape(re.sub(r'<[^>]+>','',m.group(1))).strip(), html.unescape(re.sub(r'<[^>]+>','',m.group(2))).strip()))
    return out

def patch(path, name, url, faqs=None, body=None, webapp_ld=None):
    s = open(path, encoding='utf-8').read()
    changed = False
    if body and 'class="seo-extra"' not in s:
        m = re.search(r'<!-- =+ AUTOMATIC FOOTER', s) or re.search(r'<div id="footer"', s); assert m, path
        s = s[:m.start()] + body + s[m.start():]
        s = s.replace('</head>', CSS + '</head>', 1); changed = True
    if faqs and 'FAQPage' not in s:
        s = s.replace('</head>', ld(faqs, name, url) + '</head>', 1); changed = True
    elif 'BreadcrumbList' not in s:
        s = s.replace('</head>', ld(faqs or [("x","y")], name, url).split('</script>')[1] + '</head>', 1); changed = True
    if webapp_ld and 'WebApplication' not in s:
        s = s.replace('</head>', webapp_ld + '</head>', 1); changed = True
    if changed: open(path, 'w', encoding='utf-8').write(s)
    print('ok' if changed else 'skip', path)

patch('unicode-to-preeti-converter/index.html', 'Unicode to Preeti Converter', '/unicode-to-preeti-converter/', uni_faqs, uni_body)
patch('preeti-to-unicode-converter/kantipur-to-unicode.html', 'Kantipur to Unicode Converter', '/preeti-to-unicode-converter/kantipur-to-unicode', kan_faqs, kan_body,
      webapp('Kantipur to Unicode Converter', 'Convert Kantipur or Preeti legacy font text to Nepali Unicode, and back, in your browser.', '/preeti-to-unicode-converter/kantipur-to-unicode'))
g = open('preeti-unicode-guide/index.html', encoding='utf-8').read()
patch('preeti-unicode-guide/index.html', 'Preeti to Unicode Guide', '/preeti-unicode-guide/', guide_faqs(g))
