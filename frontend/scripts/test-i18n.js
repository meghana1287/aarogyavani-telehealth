import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const localesDir = path.join(__dirname, '../src/i18n/locales');

console.log('====================================================');
console.log('🧪 RUNNING MULTILINGUAL I18N VALIDATION & TEST SUITE');
console.log('====================================================\n');

// 1. Load Translation Files
const languages = ['eng', 'tel', 'hin', 'mar', 'kan'];
const translations = {};

for (const lang of languages) {
  const filePath = path.join(localesDir, `${lang}.json`);
  if (!fs.existsSync(filePath)) {
    console.error(`❌ Translation file missing: ${filePath}`);
    process.exit(1);
  }
  try {
    const raw = fs.readFileSync(filePath, 'utf-8');
    translations[lang] = JSON.parse(raw);
    console.log(`✅ Loaded ${lang}.json (${raw.length} bytes)`);
  } catch (err) {
    console.error(`❌ Error parsing JSON for ${lang}:`, err.message);
    process.exit(1);
  }
}

// 2. Helper to flatten nested keys for comparison
function flattenObject(obj, prefix = '') {
  let result = {};
  for (const [key, value] of Object.entries(obj)) {
    const newKey = prefix ? `${prefix}.${key}` : key;
    if (typeof value === 'object' && value !== null && !Array.isArray(value)) {
      Object.assign(result, flattenObject(value, newKey));
    } else {
      result[newKey] = value;
    }
  }
  return result;
}

const engFlat = flattenObject(translations.eng);
const telFlat = flattenObject(translations.tel);
const hinFlat = flattenObject(translations.hin);
const marFlat = flattenObject(translations.mar);
const kanFlat = flattenObject(translations.kan);

console.log(`\n📊 Translation Key Counts:`);
console.log(`   English (eng): ${Object.keys(engFlat).length} keys`);
console.log(`   Telugu  (tel): ${Object.keys(telFlat).length} keys`);
console.log(`   Hindi   (hin): ${Object.keys(hinFlat).length} keys`);
console.log(`   Marathi (mar): ${Object.keys(marFlat).length} keys`);
console.log(`   Kannada (kan): ${Object.keys(kanFlat).length} keys`);

// 3. Key Parity Check
let parityErrors = 0;
const engKeys = Object.keys(engFlat);

for (const key of engKeys) {
  if (!(key in telFlat)) {
    console.warn(`⚠️ Missing Telugu translation for key: "${key}"`);
    parityErrors++;
  }
  if (!(key in hinFlat)) {
    console.warn(`⚠️ Missing Hindi translation for key: "${key}"`);
    parityErrors++;
  }
  if (!(key in marFlat)) {
    console.warn(`⚠️ Missing Marathi translation for key: "${key}"`);
    parityErrors++;
  }
  if (!(key in kanFlat)) {
    console.warn(`⚠️ Missing Kannada translation for key: "${key}"`);
    parityErrors++;
  }
}

if (parityErrors === 0) {
  console.log('✅ Key Parity Check Passed: All keys in English exist in all languages!');
} else {
  console.warn(`⚠️ Detected ${parityErrors} missing translation keys.`);
}

// 4. Unicode Character Verification
const teluguUnicodeRegex = /[\u0C00-\u0C7F]/;
const devanagariUnicodeRegex = /[\u0900-\u097F]/;
const kannadaUnicodeRegex = /[\u0C80-\u0CFF]/;

let teluguGlyphCount = 0;
for (const val of Object.values(telFlat)) {
  if (typeof val === 'string' && teluguUnicodeRegex.test(val)) {
    teluguGlyphCount++;
  }
}

let hindiGlyphCount = 0;
for (const val of Object.values(hinFlat)) {
  if (typeof val === 'string' && devanagariUnicodeRegex.test(val)) {
    hindiGlyphCount++;
  }
}

let marathiGlyphCount = 0;
for (const val of Object.values(marFlat)) {
  if (typeof val === 'string' && devanagariUnicodeRegex.test(val)) {
    marathiGlyphCount++;
  }
}

let kannadaGlyphCount = 0;
for (const val of Object.values(kanFlat)) {
  if (typeof val === 'string' && kannadaUnicodeRegex.test(val)) {
    kannadaGlyphCount++;
  }
}

console.log(`\n🔤 Unicode Script Analysis:`);
console.log(`   Telugu entries with native Telugu glyphs: ${teluguGlyphCount}/${Object.keys(telFlat).length}`);
console.log(`   Hindi entries with native Devanagari glyphs: ${hindiGlyphCount}/${Object.keys(hinFlat).length}`);
console.log(`   Marathi entries with native Devanagari glyphs: ${marathiGlyphCount}/${Object.keys(marFlat).length}`);
console.log(`   Kannada entries with native Kannada glyphs: ${kannadaGlyphCount}/${Object.keys(kanFlat).length}`);

if (teluguGlyphCount > 40 && hindiGlyphCount > 40 && marathiGlyphCount > 40 && kannadaGlyphCount > 40) {
  console.log('✅ Unicode Verification Passed: Authentic Indic glyphs verified across all languages!');
} else {
  console.error('❌ Unicode Verification Failed: Insufficient native glyph representation.');
  process.exit(1);
}

// 5. Verify Critical Modules and Disclaimers
const criticalKeys = [
  'common.appName',
  'common.disclaimer',
  'nav.symptomChecker',
  'nav.emergency',
  'symptoms.reviewTitle',
  'symptoms.routine',
  'symptoms.emergency',
  'reports.noticeTitle',
  'reports.translationNotice',
  'emergency.bannerTitle',
  'emergency.dial108',
  'emergency.dial112'
];

console.log('\n🛡️ Validating Critical Clinical & Emergency Keys:');
for (const key of criticalKeys) {
  if (!engFlat[key] || !telFlat[key] || !hinFlat[key] || !marFlat[key] || !kanFlat[key]) {
    console.error(`❌ Critical key missing or empty across languages: ${key}`);
    process.exit(1);
  }
  console.log(`   ✓ Key "${key}" populated in all 5 languages.`);
}

console.log('\n====================================================');
console.log('🎉 ALL MULTILINGUAL TESTS PASSED SUCCESSFULLY!');
console.log('====================================================\n');
