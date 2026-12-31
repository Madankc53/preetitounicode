/* Roman to Nepali Unicode (phonetic). See the scheme table on the page. */
(function (root) {
  var CONS = [
    ['ksh','क्ष'],['chh','छ'],['shh','ष'],['gy','ज्ञ'],['tr','त्र'],
    ['kh','ख'],['gh','घ'],['Ng','ङ'],['ch','च'],['jh','झ'],['Th','ठ'],['Dh','ढ'],['th','थ'],['dh','ध'],['ph','फ'],['bh','भ'],['sh','श'],['Sh','ष'],
    ['k','क'],['g','ग'],['c','च'],['j','ज'],['T','ट'],['D','ड'],['N','ण'],['t','त'],['d','द'],['n','न'],['p','प'],['f','फ'],['b','ब'],['m','म'],
    ['y','य'],['r','र'],['l','ल'],['w','व'],['v','व'],['s','स'],['h','ह'],['z','ज'],['Y','ञ']
  ];
  var VOW = [ // roman, independent, matra
    ['aa','आ','ा'],['ai','ऐ','ै'],['au','औ','ौ'],['ee','ई','ी'],['oo','ऊ','ू'],
    ['a','अ',''],['i','इ','ि'],['u','उ','ु'],['e','ए','े'],['o','ओ','ो'],['A','आ','ा'],['I','ई','ी'],['U','ऊ','ू'],['R','ऋ','ृ']
  ];
  var MARK = { 'M': 'ं', '~': 'ँ', 'H': 'ः' };
  var HAL = '्';

  // Everyday spellings people type (nepal, sarkar, namaste) that strict phonetic rules read differently.
  // Only whole words match, so any other spelling still follows the phonetic scheme.
  var COMMON = {
    "dinuhos":"दिनुहोस्",
    "hunuhos":"हुनुहोस्",
    "aunuhos":"आउनुहोस्",
    "bhannuhos":"भन्नुहोस्",
    "januhos":"जानुहोस्",
    "hernuhos":"हेर्नुहोस्",
    "bastuhos":"बस्नुहोस्",
    "maghe":"माघे",
    "sankranti":"सङ्क्रान्ति",
    "bhaktapur":"भक्तपुर",
    "aaitabar":"आइतबार",
    "aakash":"आकाश",
    "adhikar":"अधिकार",
    "agadi":"अगाडि",
    "aitabar":"आइतबार",
    "akash":"आकाश",
    "angreji":"अङ्ग्रेजी",
    "annapurna":"अन्नपूर्ण",
    "aru":"अरू",
    "awashyak":"आवश्यक",
    "bachcha":"बच्चा",
    "bagmati":"बागमती",
    "bahira":"बाहिर",
    "baisakh":"वैशाख",
    "baithak":"बैठक",
    "bajet":"बजेट",
    "barsat":"बर्सात",
    "barsha":"वर्षा",
    "basanta":"वसन्त",
    "bhagwan":"भगवान",
    "bhanda":"भन्दा",
    "bhugol":"भूगोल",
    "bibaha":"विवाह",
    "bich":"बीच",
    "bihibar":"बिहिबार",
    "bijuli":"बिजुली",
    "bikri":"बिक्री",
    "bistarai":"बिस्तारै",
    "budhbar":"बुधबार",
    "byapar":"व्यापार",
    "chaitra":"चैत",
    "chhito":"छिटो",
    "computer":"कम्प्युटर",
    "dastakhat":"हस्ताक्षर",
    "daura":"दौरा",
    "dharti":"धरती",
    "dhyaanle":"ध्यानले",
    "dhyan":"ध्यान",
    "durbar":"दरबार",
    "email":"इमेल",
    "falgun":"फागुन",
    "gahro":"गाह्रो",
    "gandaki":"गण्डकी",
    "ganit":"गणित",
    "garmi":"गर्मी",
    "gyan":"ज्ञान",
    "hajurle":"हजुरले",
    "hiu":"हिउँ",
    "hiunda":"हिउँद",
    "internet":"इन्टरनेट",
    "ishwar":"ईश्वर",
    "jada":"जाडो",
    "janata":"जनता",
    "jestha":"जेठ",
    "jhutho":"झुटो",
    "juta":"जुत्ता",
    "kapada":"कपडा",
    "karnali":"कर्णाली",
    "kartabya":"कर्तव्य",
    "kartik":"कार्तिक",
    "karyakram":"कार्यक्रम",
    "kisan":"किसान",
    "koshi":"कोशी",
    "krishi":"कृषि",
    "lagi":"लागि",
    "lumbini":"लुम्बिनी",
    "madat":"मद्दत",
    "magh":"माघ",
    "mahatwa":"महत्त्व",
    "mahatwopurna":"महत्त्वपूर्ण",
    "mahila":"महिला",
    "manche":"मान्छे",
    "manchhe":"मान्छे",
    "mangalbar":"मङ्गलबार",
    "mangsir":"मंसिर",
    "manis":"मानिस",
    "mathi":"माथि",
    "mobile":"मोबाइल",
    "mulya":"मूल्य",
    "mustang":"मुस्ताङ",
    "nagarik":"नागरिक",
    "nagrik":"नागरिक",
    "natija":"नतिजा",
    "nibedan":"निवेदन",
    "nirnaya":"निर्णय",
    "nokari":"नोकरी",
    "online":"अनलाइन",
    "pachhadi":"पछाडि",
    "parbat":"पर्वत",
    "pariksha":"परीक्षा",
    "parikshya":"परीक्षा",
    "phone":"फोन",
    "photo":"फोटो",
    "poush":"पौष",
    "puja":"पूजा",
    "purush":"पुरुष",
    "rin":"ऋण",
    "rojgar":"रोजगार",
    "sabha":"सभा",
    "sachcha":"साँचो",
    "sadhan":"साधन",
    "sagarmatha":"सगरमाथा",
    "sahayata":"सहायता",
    "sahi":"सही",
    "samadhan":"समाधान",
    "samasya":"समस्या",
    "samudaya":"समुदाय",
    "sanga":"सँग",
    "sanibar":"शनिबार",
    "sathiharu":"साथीहरू",
    "saun":"साउन",
    "seva":"सेवा",
    "sewa":"सेवा",
    "shrawan":"श्रावण",
    "shubhaprabhat":"शुभप्रभात",
    "shubharatri":"शुभरात्रि",
    "sikaunu":"सिकाउनु",
    "sikhnu":"सिक्नु",
    "sombar":"सोमबार",
    "sudurpashchim":"सुदूरपश्चिम",
    "sukrabar":"शुक्रबार",
    "suraksha":"सुरक्षा",
    "surya":"सूर्य",
    "suryo":"सूर्य",
    "swagatam":"स्वागतम्",
    "swatantrata":"स्वतन्त्रता",
    "swayambhu":"स्वयम्भू",
    "tadha":"टाढा",
    "tapaile":"तपाईंले",
    "thegana":"ठेगाना",
    "topi":"टोपी",
    "video":"भिडियो",
    "vigyan":"विज्ञान",
    "vijnan":"विज्ञान",
    "vivah":"विवाह",
    "vyapar":"व्यापार",
    "website":"वेबसाइट",
    "yojana":"योजना",
    "yuwa":"युवा",
    "bhasa":"भाषा",
    "bishwas":"विश्वास",
    "dhanyabaad":"धन्यवाद",
    "gharma":"घरमा",
    "khusi":"खुशी",
    "nam":"नाम",
    "nepalko":"नेपालको",
    "nepalma":"नेपालमा",
    "pyar":"प्यार",
    "samjhana":"सम्झना",
    "school":"स्कुल",
    "shanti":"शान्ति",
    "subhaprabhat":"शुभप्रभात",
    "subharatri":"शुभरात्रि",
    "varsha":"वर्ष",
    "aama":"आमा",
    "aath":"आठ",
    "adalat":"अदालत",
    "aja":"आज",
    "arthik":"आर्थिक",
    "aspatal":"अस्पताल",
    "aunu":"आउनु",
    "aushadhi":"औषधि",
    "baba":"बाबा",
    "bahini":"बहिनी",
    "bajar":"बजार",
    "bank":"बैंक",
    "barsa":"वर्ष",
    "beluka":"बेलुका",
    "bhai":"भाइ",
    "bhasha":"भाषा",
    "bhat":"भात",
    "bihana":"बिहान",
    "biralo":"बिरालो",
    "biratnagar":"विराटनगर",
    "birgunj":"वीरगञ्ज",
    "bus":"बस",
    "butwal":"बुटवल",
    "buwa":"बुवा",
    "char":"चार",
    "chara":"चरा",
    "chhan":"छन्",
    "chitwan":"चितवन",
    "chiya":"चिया",
    "chora":"छोरा",
    "chori":"छोरी",
    "dai":"दाइ",
    "dashai":"दशैं",
    "dashain":"दशैं",
    "dhanyabad":"धन्यवाद",
    "dhanyawad":"धन्यवाद",
    "dharan":"धरान",
    "didi":"दिदी",
    "doctor":"डाक्टर",
    "dokan":"पसल",
    "dudh":"दूध",
    "dui":"दुई",
    "dukha":"दुःख",
    "gadi":"गाडी",
    "gai":"गाई",
    "ganatantra":"गणतन्त्र",
    "garnuhos":"गर्नुहोस्",
    "gaun":"गाउँ",
    "gaunpalika":"गाउँपालिका",
    "ghoda":"घोडा",
    "hajar":"हजार",
    "hami":"हामी",
    "hamro":"हाम्रो",
    "hapta":"हप्ता",
    "hawa":"हावा",
    "hetauda":"हेटौंडा",
    "himal":"हिमाल",
    "holi":"होली",
    "huncha":"हुन्छ",
    "itihas":"इतिहास",
    "janakpur":"जनकपुर",
    "jangal":"जङ्गल",
    "jilla":"जिल्ला",
    "jindagi":"जिन्दगी",
    "jungle":"जङ्गल",
    "kabita":"कविता",
    "kaha":"कहाँ",
    "kaksha":"कक्षा",
    "kanun":"कानून",
    "kasari":"कसरी",
    "kasle":"कसले",
    "katha":"कथा",
    "kathmandu":"काठमाडौं",
    "katmandu":"काठमाडौं",
    "kehi":"केही",
    "kei":"केही",
    "khana":"खाना",
    "khanu":"खानु",
    "khushi":"खुशी",
    "kitab":"किताब",
    "kripaya":"कृपया",
    "lakh":"लाख",
    "lalitpur":"ललितपुर",
    "lhosar":"ल्होसार",
    "loktantra":"लोकतन्त्र",
    "maf":"माफ",
    "mahina":"महिना",
    "malai":"मलाई",
    "mantralaya":"मन्त्रालय",
    "mantri":"मन्त्री",
    "matra":"मात्र",
    "maya":"माया",
    "mitho":"मिठो",
    "nadi":"नदी",
    "nagarpalika":"नगरपालिका",
    "naya":"नयाँ",
    "nepal":"नेपाल",
    "nepali":"नेपाली",
    "nirvachan":"निर्वाचन",
    "nurse":"नर्स",
    "nyaya":"न्याय",
    "paanch":"पाँच",
    "paani":"पानी",
    "padhnu":"पढ्नु",
    "pahad":"पहाड",
    "paisa":"पैसा",
    "parivar":"परिवार",
    "pariwar":"परिवार",
    "patrika":"पत्रिका",
    "pokhara":"पोखरा",
    "prabidhi":"प्रविधि",
    "pradhanmantri":"प्रधानमन्त्री",
    "prahari":"प्रहरी",
    "pulis":"प्रहरी",
    "rajdhani":"राजधानी",
    "rajniti":"राजनीति",
    "ramailo":"रमाइलो",
    "ramro":"राम्रो",
    "rashtriya":"राष्ट्रिय",
    "rastra":"राष्ट्र",
    "rastriya":"राष्ट्रिय",
    "rat":"रात",
    "rupaiya":"रुपैयाँ",
    "sadak":"सडक",
    "sadhai":"सधैं",
    "sahar":"शहर",
    "sahitya":"साहित्य",
    "samachar":"समाचार",
    "samaj":"समाज",
    "samajik":"सामाजिक",
    "sambidhan":"संविधान",
    "samvidhan":"संविधान",
    "sanchar":"सञ्चार",
    "sano":"सानो",
    "sansad":"संसद",
    "sanskriti":"संस्कृति",
    "sanvidhan":"संविधान",
    "sapana":"सपना",
    "sarkar":"सरकार",
    "sathi":"साथी",
    "sayau":"सयौं",
    "sena":"सेना",
    "shiksha":"शिक्षा",
    "shikshya":"शिक्षा",
    "shubhakamana":"शुभकामना",
    "sthaniya":"स्थानीय",
    "subha":"शुभ",
    "subhakamana":"शुभकामना",
    "suchana":"सूचना",
    "swagat":"स्वागत",
    "swastha":"स्वास्थ्य",
    "swasthya":"स्वास्थ्य",
    "tapai":"तपाईं",
    "tapaiko":"तपाईंको",
    "tapailai":"तपाईंलाई",
    "tarai":"तराई",
    "tarkari":"तरकारी",
    "tesaile":"त्यसैले",
    "thik":"ठीक",
    "thulo":"ठूलो",
    "tihar":"तिहार",
    "timi":"तिमी",
    "timile":"तिमीले",
    "tyaha":"त्यहाँ",
    "uni":"उनी",
    "vidyalaya":"विद्यालय",
    "vidyarthi":"विद्यार्थी",
    "vikas":"विकास",
    "yaha":"यहाँ"
  };

  // A word typed with long vowels (sarkaar, maaf) also matches its short spelling in the list.
  function commonLookup(w) {
    if (!/^[A-Za-z]+$/.test(w)) return null;
    var lw = w.toLowerCase();
    if (Object.prototype.hasOwnProperty.call(COMMON, lw)) return COMMON[lw];
    var sh = lw.replace(/([aeiou])\1+/g, '$1');
    return sh !== lw && Object.prototype.hasOwnProperty.call(COMMON, sh) ? COMMON[sh] : null;
  }

  function starts(s, i, tok) { return s.substr(i, tok.length) === tok; }
  function findCons(s, i) { for (var k = 0; k < CONS.length; k++) if (starts(s, i, CONS[k][0])) return CONS[k]; return null; }
  function findVow(s, i) { for (var k = 0; k < VOW.length; k++) if (starts(s, i, VOW[k][0])) return VOW[k]; return null; }

  function digits(str) { return str.replace(/[0-9]/g, function (d) { return String.fromCharCode(0x966 + (+d)); }); }

  function word(w, useCommon) {
    if (useCommon !== false) { var cw = commonLookup(w); if (cw) return cw; }
    // A capitalised name such as "Nepal" or "Ram" is read as lowercase.
    if (/^[A-Z][a-z]+$/.test(w)) w = w.charAt(0).toLowerCase() + w.slice(1);
    var out = '', i = 0, prevVowelOrStart = true;
    while (i < w.length) {
      var c = findCons(w, i);
      if (c) {
        out += c[1]; i += c[0].length;
        var v = findVow(w, i);
        if (v) { out += v[2]; i += v[0].length; prevVowelOrStart = true; continue; }
        if (w.charAt(i) === '_') { out += HAL; i++; prevVowelOrStart = false; continue; }
        if (i < w.length && findCons(w, i)) { out += HAL; }
        prevVowelOrStart = false;
        continue;
      }
      var v2 = findVow(w, i);
      if (v2) { out += v2[1]; i += v2[0].length; prevVowelOrStart = true; continue; }
      var ch = w.charAt(i);
      if (MARK[ch]) { out += MARK[ch]; i++; continue; }
      out += ch; i++;
    }
    return out;
  }

  function convert(text, opts) {
    opts = opts || {};
    var useDigits = opts.digits !== false;
    var common = opts.common !== false, res = '', i = 0, s = String(text == null ? '' : text);
    while (i < s.length) {
      var ch = s.charAt(i);
      if (ch === '{') { // literal block
        var j = s.indexOf('}', i + 1);
        if (j > -1) { res += s.slice(i + 1, j); i = j + 1; continue; }
      }
      if (/[A-Za-z_~]/.test(ch)) {
        var j2 = i; while (j2 < s.length && /[A-Za-z_~]/.test(s.charAt(j2))) j2++;
        res += word(s.slice(i, j2), common); i = j2; continue;
      }
      if (/[0-9]/.test(ch)) {
        var j3 = i; while (j3 < s.length && /[0-9.]/.test(s.charAt(j3)) && !(s.charAt(j3) === '.' && !/[0-9]/.test(s.charAt(j3 + 1) || ''))) j3++;
        var num = s.slice(i, j3); res += useDigits ? digits(num) : num; i = j3; continue;
      }
      if (ch === '.') { res += '।'; i++; continue; }
      res += ch; i++;
    }
    return res;
  }
  var api = { convert: convert, word: word, CONS: CONS, VOW: VOW };
  if (typeof module !== 'undefined' && module.exports) module.exports = api; else root.NepaliTyping = api;
})(typeof self !== 'undefined' ? self : this);
