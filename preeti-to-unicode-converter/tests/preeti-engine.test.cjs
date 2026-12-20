const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');

function section(startMarker, endMarker) {
  const start = html.indexOf(startMarker);
  const end = html.indexOf(endMarker, start);
  assert.notEqual(start, -1, `Missing source marker: ${startMarker}`);
  assert.notEqual(end, -1, `Missing source marker: ${endMarker}`);
  return html.slice(start, end);
}

const mapsSource = section('const MAPS = {', '// ═══════════════════════════════════════════════════\n// STATE');
const engineSource = section('function applyRules(t,rules){', 'function revConvert(t,font){');
const keyboardSource = section('function getKeyboardKeys(font){', 'function buildKeyboard(font){');

const sandbox = {};
vm.runInNewContext(`
  ${mapsSource}
  ${engineSource}
  ${keyboardSource}
  this.api = { MAPS, applyRules, fwdConvert, getKeyboardKeys };
`, sandbox);

const { MAPS, applyRules, fwdConvert, getKeyboardKeys } = sandbox.api;

test('Preeti single-key mappings match the embedded map', () => {
  for (const [key, expected] of Object.entries(MAPS.preeti.fwd)) {
    if (key.length === 1 && !MAPS.preeti.rules.some(rule => rule.f.startsWith(key))) {
      assert.equal(fwdConvert(key, 'preeti'), expected, `Preeti key ${JSON.stringify(key)}`);
    }
  }
});

// Smoke fixtures mirror the converter page's published character/example table.
// They guard the current implementation; independent linguistic verification is still required.
test('published Preeti examples remain stable', () => {
  assert.equal(fwdConvert('s', 'preeti'), 'क');
  assert.equal(fwdConvert('v', 'preeti'), 'ख');
  assert.equal(fwdConvert('u', 'preeti'), 'ग');
  assert.equal(fwdConvert('g', 'preeti'), 'न');
  assert.equal(fwdConvert('g]kfn', 'preeti'), 'नेपाल');
});

test('longest Preeti sequences take precedence over shorter overlapping rules', () => {
  assert.equal(fwdConvert('cf]', 'preeti'), 'ओ');
  assert.equal(fwdConvert('cf}', 'preeti'), 'औ');
  assert.equal(fwdConvert('sf}', 'preeti'), 'कौ');
  assert.equal(fwdConvert('cf', 'preeti'), 'आ');
});

test('special Preeti sequences are converted before single-character mapping', () => {
  assert.equal(fwdConvert('if', 'preeti'), 'ष');
  assert.equal(fwdConvert('em', 'preeti'), 'झ');
});

test('short-i matra is reordered after its consonant', () => {
  assert.equal(fwdConvert('ls', 'preeti'), 'कि');
});

test('unknown symbols and line breaks are preserved', () => {
  assert.equal(fwdConvert('s🙂\n?\t', 'preeti'), 'क🙂\nरु\t');
});

test('rule matching is single-pass and does not remap replacement text', () => {
  const result = applyRules('ab', [
    { f: 'a', r: 'b' },
    { f: 'b', r: 'c' }
  ]);
  assert.equal(result, 'bc');
});

test('on-screen keyboard labels are generated from the selected font map', () => {
  const keys = getKeyboardKeys('preeti');
  const labels = new Map(keys);
  for (const [key, value] of Object.entries(MAPS.preeti.fwd)) {
    if (key.length === 1 && !/\s/.test(key) && /[\u0900-\u097F]/.test(value)) {
      assert.equal(labels.get(key), value, `Keyboard label for key ${JSON.stringify(key)}`);
    }
  }
  for (const rule of MAPS.preeti.rules) {
    assert.equal(labels.get(rule.f), rule.r, `Keyboard label for sequence ${rule.f}`);
  }
});

// Real-word regression fixtures, cross-checked against the open-source npttf2utf reference (GPL, used for testing only).
test('real Nepali words convert correctly (i-matra clusters, reph, फ, halant+aa)', () => {
  const cases = {
    ';+ljwfg': 'संविधान', 'lg/Gt/': 'निरन्तर', 'ljZjljBfno': 'विश्वविद्यालय',
    'lzIff': 'शिक्षा', ';+k"0f{': 'संपूर्ण', 'kmf]g': 'फोन', 'k|ltlglw': 'प्रतिनिधि',
    'dfGg\'x\'G5': 'मान्नुहुन्छ', 'g]kfn': 'नेपाल'
  };
  for (const [src, want] of Object.entries(cases)) {
    assert.equal(fwdConvert(src, 'preeti'), want, src);
    assert.equal(fwdConvert(src, 'kantipur'), want, 'kantipur ' + src);
  }
  assert.equal(fwdConvert('jf8{', 'preeti'), 'वार्ड');
});

test('Kantipur differs from Preeti only on its own codes', () => {
  assert.equal(fwdConvert('F', 'preeti'), 'ँ');
  assert.equal(fwdConvert('F', 'kantipur'), 'ा');
  assert.equal(fwdConvert('X', 'kantipur'), 'हृ');
  assert.equal(fwdConvert('s', 'kantipur'), fwdConvert('s', 'preeti'));
});

// Unicode -> Preeti round trip (u2p-engine.js) must return the original Unicode through the forward engine.
test('Unicode to Preeti round-trips real words', () => {
  const u2p = require('../../u2p-engine.js');
  const words = ['नेपाल','प्रधानमन्त्री','संविधान','शिक्षा','स्वास्थ्य','सम्पूर्ण','राष्ट्र','वार्ड','क्रिया','ट्रक','कृषि','रुपैयाँ','सङ्घीय','श्रीमान्','औषधि','काठमाडौँ','पूर्वी','२०८३'];
  for (const w of words) assert.equal(fwdConvert(u2p.convert(w), 'preeti'), w, w);
});

test('क्ष + e/ai matras and common sentence', () => {
  assert.equal(fwdConvert('If]q', 'preeti'), 'क्षेत्र');
  assert.equal(fwdConvert('sf7df8f}F', 'preeti'), 'काठमाडौँ');
  assert.equal(fwdConvert('If]qdf', 'kantipur'), 'क्षेत्रमा');
});

// ── Reverse direction and the click palette ──
const revSource = section('function revReorder(t){', 'function convertText(');
const hardSource = section('const HARD={', 'let hardTab=');
const revSandbox = {};
vm.runInNewContext(`
  ${mapsSource}
  ${engineSource}
  ${revSource}
  ${hardSource}
  this.api = { revConvert, fwdConvert, HARD };
`, revSandbox);
const { revConvert, HARD } = revSandbox.api;

test('Unicode → Preeti writes real Preeti typing order (i-matra first, reph last)', () => {
  assert.equal(revConvert('शिक्षा', 'preeti'), 'lzIff');
  assert.equal(revConvert('धर्म', 'preeti'), 'wd{');
  assert.equal(revConvert('क्षेत्र', 'preeti'), 'If]q');
  assert.equal(revConvert('आज', 'preeti'), 'cfh');
  assert.equal(revConvert('पुस्तक', 'preeti'), "k':ts");
});

test('Unicode → Preeti: au-matra, na, and pra/kra/bra use the standard Preeti keys', () => {
  const cases = { 'चौंतीस': 'rf}+tL;', 'गणेश': 'u0f]z', 'प्रणाम': 'k|0ffd', 'क्रम': 's|d', 'ब्रह्म': 'a|Xd', 'त्रिपन्न': 'lqkGg', 'श्री': '>L' };
  for (const [u, p] of Object.entries(cases)) {
    assert.equal(revConvert(u, 'preeti'), p, u);
    assert.equal(fwdConvert(p, 'preeti'), u, p);
  }
});

test('Unicode → Preeti: reph with ZWJ (गर्नुपर्\u200Dयो) keeps the reph on the syllable', () => {
  assert.equal(revConvert('पर्\u200Dयो', 'preeti'), 'kof]{');
  assert.equal(fwdConvert('kof]{', 'preeti'), 'पर्यो');
});

test('every clickable palette item converts back to itself', () => {
  for (const [group, items] of Object.entries(HARD)) {
    for (const u of items) {
      const preeti = revConvert(u, 'preeti');
      assert.equal(fwdConvert(preeti, 'preeti'), u, `${group}: ${u} → ${preeti}`);
      // ॐ ऽ ॥ have no Preeti key; they are inserted as Unicode and pass through the converter unchanged
      if (!['ॐ', 'ऽ', '॥'].includes(u)) assert.doesNotMatch(preeti, /[ऀ-ॿ]/, `${group}: ${u} left Devanagari in Preeti output`);
    }
  }
});

test('font guide worked examples convert as printed', () => {
  const ex = [['g]kfn ;/sf/','नेपाल सरकार'],['lzIff','शिक्षा'],['k|wfgdGqL','प्रधानमन्त्री'],['/fli6«o','राष्ट्रिय'],['ljZjljBfno','विश्वविद्यालय'],['sfo{s|d','कार्यक्रम'],['If]q','क्षेत्र'],['s]Gb|','केन्द्र']];
  for (const [a, b] of ex) assert.equal(fwdConvert(a, 'preeti'), b, a);
});

test('every on-screen keyboard key really converts to the character it shows', () => {
  for (const font of ['preeti', 'kantipur']) {
    for (const [key, shown] of getKeyboardKeys(font)) {
      assert.equal(fwdConvert(key, font), shown, `${font}: key ${JSON.stringify(key)} shows ${shown}`);
    }
  }
});

test('regression: joined letters, numbers, ukar and punctuation', () => {
  const cases = {
    'If': 'क्ष', '1': 'ज्ञ', '!@#': '१२३', 'ldlt M': 'मिति ः',
    "k':tsfno": 'पुस्तकालय', 'dxfgu/kflnsf': 'महानगरपालिका', 'jf:tljs': 'वास्तविक',
    "8'+uf": 'डुंगा', "6's|f": 'टुक्रा', "b|'t": 'द्रुत', '/fHo': 'राज्य', 'k|b]z': 'प्रदेश',
    'ef/t': 'भारत', 'sIff': 'कक्षा', 'cf]ifwL': 'ओषधी', 'clxn]': 'अहिले'
  };
  for (const [src, want] of Object.entries(cases)) assert.equal(fwdConvert(src, 'preeti'), want, src);
});
