/* Unicode -> Preeti reverse converter. Extracted verbatim from /preeti-to-unicode-converter/ (same maps and rules); loaded on demand by the Copy Preeti button. */
(function(root){
const MAPS = {
  preeti: {
    fwd:{
      'a':'ब','b':'द','c':'अ','d':'म','e':'भ','f':'ा','g':'न','h':'ज',
      'i':'ष्','j':'व','k':'प','l':'ि','m':'ु','n':'ल','o':'य','p':'उ',
      'q':'त्र','r':'च','s':'क','t':'त','u':'ग','v':'ख','w':'ध','x':'ह',
      'y':'थ','z':'श',
      'A':'ब्','B':'द्य','C':'ऋ','D':'म्','E':'भ्','F':'ँ','G':'न्','H':'ज्',
      'I':'क्ष्','J':'व्','K':'प्','L':'ी','M':'ः','N':'ल्','O':'इ','P':'ए',
      'Q':'त्त','R':'च्','S':'क्','T':'त्','U':'ग्','V':'ख्','W':'ध्','X':'ह्',
      'Y':'थ्','Z':'श्',
      '0':'ण्','1':'ज्ञ','2':'द्द','3':'घ','4':'द्ध','5':'छ','6':'ट','7':'ठ',
      '8':'ड','9':'ढ',
      '!':'१','@':'२','#':'३','$':'४','%':'५','^':'६','&':'७','*':'८','(':'९',')':'०',
      '.':'।',',':',','/':'र',';':'स',"'":'ु','[':'ृ',']':'े','\\':'्',
      '-':'(','=':'.','`':'ञ','~':'ञ्',' ':' ','\n':'\n','\t':'\t',
      ':':'स्','"':'ू','{':'र्','}':'ै','|':'्र','_':')','+':'ं','?':'रु','<':'?','>':'श्र'
    },
    rules:[
      {f:'km',r:'फ'},{f:'cf]',r:'ओ'},{f:'cf}',r:'औ'},{f:'cf',r:'आ'},
      {f:'O{',r:'ई'},{f:'pm',r:'ऊ'},{f:'P{',r:'ऐ'},
      {f:'if',r:'ष'},{f:'em',r:'झ'},{f:'f]',r:'ो'}
    ],
    post:[
      {f:'्ा',r:''},{f:'्ो',r:'े'},{f:'्ौ',r:'ै'},{f:'ि((?:[क-ह]्)*[क-ह])',r:'$1ि'},{f:'((?:[क-ह]्)*[क-ह])([ािीुूृेैोौंँः]*)र्',r:'र्$1$2'},{f:'ाे',r:'ो'},{f:'ाै',r:'ौ'}
    ]
  },
  sagarmatha: {
    fwd:{
      'a':'ा','b':'ब','c':'च','d':'ड','e':'े','f':'फ','g':'ग','h':'ह',
      'i':'ि','j':'ज','k':'क','l':'ल','m':'म','n':'न','o':'ो','p':'प',
      'q':'क्ष','Q':'क्ष्','r':'र','s':'स','t':'त','u':'ु','v':'भ','w':'ध',
      'x':'ं','y':'य','z':'श','Z':'श्',
      'A':'आ','B':'भ्','C':'ण','D':'ढ','E':'ै','F':'ङ','G':'घ','H':'ः',
      'I':'ई','J':'झ','K':'ख','L':'ळ','M':'ँ','N':'ञ','O':'औ','P':'फ',
      'R':'छ','S':'ष','T':'थ','U':'ऊ','V':'ट','W':'ध्','X':'अं',
      'Y':'य्','0':'०','1':'१','2':'२','3':'३','4':'४',
      '5':'५','6':'६','7':'७','8':'८','9':'९',
      '.':'।',',':',','\\':'्',';':'ः',':':'ः','?':'?','!':'!','-':'-',
      '=':'=','+':'+','/':'/',' ':' ','\n':'\n','\t':'\t',
      '|':'।','~':'ँ','^':'ँ','&':'्','@':'ौ','%':'ु'
    },
    rules:[],post:[]
  }
};

// Extra Preeti glyph codes (Latin-1 range) used for letters without a plain keyboard key.
Object.assign(MAPS.preeti.fwd,{'ª':'ङ','«':'्र','´':'झ','£':'घ्','‰':'झ्','ˆ':'फ्','¿':'रू'});

// Kantipur uses the Preeti keyboard layout; only these codes differ.
// Cross-checked against the open-source npttf2utf reference tables (used for testing only).
MAPS.kantipur={
  fwd:Object.assign({},MAPS.preeti.fwd,{
    'F':'ा','X':'हृ','¥':'र्\u200d','¨':'ङ्ग','¬':'…','\u00ad':'(','®':'र','µ':'र','º':'फ्',
    'Â':'र','È':'ष','Î':'फ्','Ï':'फ्','Ô':'क्ष','ø':'य्','Œ':'त्त्','œ':'त्र्','“':'ँ','†':'!',
    '‹':'ङ्ग','›':'ऽ','™':'र'
  }),
  rules:MAPS.preeti.rules,
  post:MAPS.preeti.post
};

// Build reverse maps
Object.keys(MAPS).forEach(font=>{
  const rev=new Map();
  Object.entries(MAPS[font].fwd).forEach(([k,v])=>{if(!rev.has(v))rev.set(v,k);});
  // Letters typed through multi-key rules, and full conjuncts, so Unicode → Preeti never leaves Devanagari behind
  [['ष','if'],['झ','em'],['फ','km'],['आ','cf'],['ओ','cf]'],['औ','cf}'],['ई','O{'],['ऊ','pm'],['ऐ','P{'],['ो','f]'],['क्ष','If'],['पु',"k'"]].concat(font==='sagarmatha'?[]:[['ौ','f}'],['ण','0f']]).forEach(([u,k])=>{if(!rev.has(u))rev.set(u,k);});
  MAPS[font].rev=rev;
});

function revReorder(t){
  // Unicode order → Preeti typing order: reph goes after its syllable, the i-matra goes before its consonant cluster
  const C='[\\u0915-\\u0939]',H='\\u094D';
  t=t.replace(new RegExp('(^|[^'+H+'])\\u0930'+H+'((?:'+C+H+')*'+C+')([\\u093E-\\u094C\\u0901-\\u0903]*)','g'),'$1$2$3\uE000');
  t=t.replace(new RegExp('((?:'+C+H+')*'+C+')\\u093F','g'),'\u093F$1');
  return t.replace(/\uE000/g,'\u0930\u094D');
}
function revConvert(t,font){
  t=revReorder(t);
  if(font!=='sagarmatha')t=t.replace(/([\u0915-\u0939])\u094D\u0930/g,(m,c)=>(c==='\u0924'||c==='\u0936')?m:c+'\uE001');
  const rm=MAPS[font].rev;
  const keys=[...rm.keys()].sort((a,b)=>b.length-a.length);
  let r='',i=0;
  while(i<t.length){
    let m=false;
    for(const k of keys){if(t.startsWith(k,i)){r+=rm.get(k);i+=k.length;m=true;break;}}
    if(!m){r+=t[i];i++;}
  }
  return r.replace(/\uE001/g,'|');
}
root.NTWPreeti={toPreeti:function(t){return revConvert(t,'preeti');}};
})(typeof self!=='undefined'?self:this);
