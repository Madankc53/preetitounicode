#!/usr/bin/env python3
"""Adds (1) 'Next holiday' box + .ics download to 2083/nepal-public-holidays.html and
(2) 'Add to calendar (.ics)' button to single-event festival pages (uses their Event JSON-LD).
Idempotent. Run from repo root. Also see scripts/make_event_pages.py (festival template emits the same button)."""
import glob, re

ICS_JS = r"""
function icsEsc(t){return String(t).replace(/\\/g,'\\\\').replace(/;/g,'\;').replace(/,/g,'\\,').replace(/\r?\n/g,'\\n');}
function icsDate(iso){return iso.replace(/-/g,'');}
function icsNext(iso){var d=new Date(iso+'T00:00:00Z');d.setUTCDate(d.getUTCDate()+1);return d.toISOString().slice(0,10).replace(/-/g,'');}
function icsBuild(ev,cal){
  var stamp=new Date().toISOString().replace(/[-:]|\.\d{3}/g,''),L=['BEGIN:VCALENDAR','VERSION:2.0','PRODID:-//converter.thenepal.io//Nepal festivals//EN','CALSCALE:GREGORIAN','X-WR-CALNAME:'+icsEsc(cal)];
  ev.forEach(function(e,i){L.push('BEGIN:VEVENT','UID:'+icsDate(e.start)+'-'+i+'-'+e.name.replace(/[^a-z0-9]+/gi,'-').toLowerCase()+'@converter.thenepal.io','DTSTAMP:'+stamp,'DTSTART;VALUE=DATE:'+icsDate(e.start),'DTEND;VALUE=DATE:'+icsNext(e.end||e.start),'SUMMARY:'+icsEsc(e.name),'DESCRIPTION:'+icsEsc((e.desc?e.desc+'\n':'')+e.url),'URL:'+e.url,'BEGIN:VALARM','ACTION:DISPLAY','DESCRIPTION:'+icsEsc(e.name+' is tomorrow'),'TRIGGER:-P1D','END:VALARM','END:VEVENT');});
  L.push('END:VCALENDAR');return L.join('\r\n');}
function icsDownload(text,name){var b=new Blob([text],{type:'text/calendar;charset=utf-8'}),a=document.createElement('a');a.href=URL.createObjectURL(b);a.download=name;document.body.appendChild(a);a.click();setTimeout(function(){URL.revokeObjectURL(a.href);a.remove();},500);}
"""

# ---------- festival pages ----------
BTN = ('<div class="wrap addcal-wrap" id="addcalw" hidden style="margin-top:14px"><button type="button" id="addcal" '
       'style="font:inherit;font-weight:700;padding:11px 16px;border-radius:10px;border:1.5px solid #c0392b;background:#fff;color:#c0392b;cursor:pointer;min-height:44px">'
       '📅 Add to calendar (.ics) · reminder the day before</button></div>\n<script>\n(function(){\n'
       + ICS_JS +
       r"""  var w=document.getElementById('addcalw'),b=document.getElementById('addcal'),ev=null;
  try{[].forEach.call(document.querySelectorAll('script[type="application/ld+json"]'),function(s){var j=JSON.parse(s.textContent);(Array.isArray(j)?j:(j['@graph']||[j])).forEach(function(o){if(o&&o['@type']==='Event'&&!ev)ev=o;});});}catch(e){}
  if(!ev||!ev.startDate)return;
  var today=new Date(Date.now()+5.75*3600e3).toISOString().slice(0,10);if((ev.endDate||ev.startDate)<today)return;
  w.hidden=false;
  b.addEventListener('click',function(){icsDownload(icsBuild([{name:ev.name,start:ev.startDate,end:ev.endDate,desc:ev.description||'',url:location.href.split('#')[0]}],'Nepal festivals'),(location.pathname.split('/').pop()||'event')+'.ics');});
})();
</script>
""")
n = 0
for f in glob.glob('2083/*.html') + glob.glob('2084/*.html') + glob.glob('2083/tihar/*.html'):
    s = open(f, encoding='utf-8').read()
    if 'id="addcalw"' in s or '"@type": "Event"' not in s or '<main id="main-content"' not in s: continue
    if f.endswith('nepal-public-holidays.html'): continue
    s = s.replace('<main id="main-content"', BTN + '<main id="main-content"', 1)
    open(f, 'w', encoding='utf-8').write(s); n += 1
print('festival pages patched:', n)

# ---------- public holidays page ----------
p = '2083/nepal-public-holidays.html'
s = open(p, encoding='utf-8').read()
BOX = ('''<section id="nexthol" hidden aria-live="polite" style="margin:0 0 18px;padding:16px 18px;border:1.5px solid var(--border);border-left:6px solid var(--red);border-radius:var(--radius);background:var(--card);box-shadow:var(--shadow)">
  <div style="font-size:.8rem;font-weight:800;letter-spacing:.06em;text-transform:uppercase;color:var(--red)">Next public holiday</div>
  <div id="nhname" style="font-size:1.25rem;font-weight:800;margin:4px 0 2px"></div>
  <div id="nhdate" style="color:var(--ink2);font-size:1.02rem"></div>
  <div id="nhleft" style="font-weight:800;margin-top:6px"></div>
  <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:12px">
    <button type="button" id="nhone" style="font:inherit;font-weight:700;padding:10px 14px;border-radius:10px;border:1.5px solid var(--red);background:#fff;color:var(--red);cursor:pointer;min-height:44px">📅 Add this to calendar</button>
    <button type="button" id="nhall" style="font:inherit;font-weight:700;padding:10px 14px;border-radius:10px;border:1.5px solid var(--red);background:var(--red);color:#fff;cursor:pointer;min-height:44px">⬇ All 2083 holidays (.ics)</button>
  </div>
  <p style="margin:8px 0 0;font-size:.85rem;color:var(--ink3)">The calendar file adds a reminder the day before each holiday. Holidays with an unconfirmed date are left out.</p>
</section>
''')
JS = ('<script>\n(function(){\n' + ICS_JS + r"""  function ready(){
    if(typeof HOLIDAYS==='undefined')return;
    var ok=HOLIDAYS.filter(function(h){return /,/.test(h.adDate)&&!/TBC/i.test(h.adDate);}).sort(function(a,b){return a.adISO<b.adISO?-1:1;});
    var url='https://converter.thenepal.io/2083/nepal-public-holidays';
    function item(h){return {name:h.nameEn.replace(/\s+⭐/,''),start:h.adISO,desc:(h.note||'')+(h.scope&&h.scope!=='national'&&h.scope!=='festival'&&h.scope!=='community'?' ('+h.badgeTxt+')':''),url:url};}
    var today=new Date(Date.now()+5.75*3600e3).toISOString().slice(0,10),sec=document.getElementById('nexthol');
    var nx=ok.filter(function(h){return h.adISO>=today&&['national','festival','community'].indexOf(h.scope)>-1;})[0];
    if(nx){
      var days=Math.round((new Date(nx.adISO+'T00:00:00Z')-new Date(today+'T00:00:00Z'))/864e5);
      document.getElementById('nhname').textContent=nx.nameEn.replace(/\s+⭐/,'');document.getElementById('nhdate').textContent=nx.adDate+' · '+nx.bsMonthEn+' '+nx.bsDay+', 2083 BS';
      document.getElementById('nhleft').textContent=days===0?'Today':days===1?'Tomorrow':'In '+days+' days';
      document.getElementById('nhone').addEventListener('click',function(){icsDownload(icsBuild([item(nx)],'Nepal holidays 2083'),'nepal-holiday-'+nx.adISO+'.ics');});
      sec.hidden=false;
    }else{document.getElementById('nhone').hidden=true;}
    var up=ok.filter(function(h){return h.adISO>=today;});
    document.getElementById('nhall').addEventListener('click',function(){icsDownload(icsBuild((nx?up:ok).map(item),'Nepal holidays 2083'),'nepal-public-holidays-2083.ics');});
    if(!nx){document.getElementById('nhname').textContent='All 2083 BS holidays have passed';document.getElementById('nhdate').textContent='Download the full list for your records.';sec.hidden=false;}
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',ready);else ready();
})();
</script>
""")
if 'id="nexthol"' not in s:
    s = s.replace('<main id="main-content" class="wrap">\n', '<main id="main-content" class="wrap">\n\n' + BOX, 1)
    k = s.index('const HOLIDAYS=['); e = s.index('</script>', k) + len('</script>')
    s = s[:e] + '\n' + JS + s[e:]
    open(p, 'w', encoding='utf-8').write(s); print('holidays page patched')
