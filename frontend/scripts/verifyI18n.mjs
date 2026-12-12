import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import { fileURLToPath } from 'node:url';

import { SUPPORTED_LANGUAGES, getLanguageMeta } from '../src/i18n/languages.js';
import { APP_TRANSLATIONS } from '../src/i18n/appTranslations.js';
import { AUTH_TRANSLATIONS } from '../src/i18n/authTranslations.js';
import { COMPLETE_APP_LANGUAGES, translate } from '../src/i18n/translations.js';
import {
  OPTION_LABELS,
  PROVENANCE_TEMPLATES,
  QUESTION_PROMPTS,
  RATIONALE_DESCRIPTIONS,
  localizeOptionLabel,
  localizeQuestionPrompt,
  localizeQuestionReason,
} from '../src/i18n/localizeQuestion.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const frontendRoot = path.resolve(__dirname, '..');

const allCodes = SUPPORTED_LANGUAGES.map((l) => l.code);
const nonEnglishCodes = allCodes.filter((c) => c !== 'en');

assert.equal(allCodes.length, 23, `Expected 23 total languages, got ${allCodes.length}`);
assert.equal(nonEnglishCodes.length, 22, `Expected 22 Indic/non-English languages, got ${nonEnglishCodes.length}`);
assert.deepEqual(COMPLETE_APP_LANGUAGES, allCodes, 'COMPLETE_APP_LANGUAGES must include all 23 supported languages');

// 1. RTL metadata check
const expectedRtl = new Set(['ur', 'ks', 'sd']);
for (const code of allCodes) {
  const meta = getLanguageMeta(code);
  const wantDir = expectedRtl.has(code) ? 'rtl' : 'ltr';
  assert.equal(meta.dir, wantDir, `Expected ${code} dir=${wantDir}, got ${meta.dir}`);
}

// 2. APP_TRANSLATIONS key parity + no English fallbacks
const appEnKeys = Object.keys(APP_TRANSLATIONS.en);
const ALLOWED_UNIVERSAL_APP_KEYS = new Set(['category.UI/UX']);

for (const code of nonEnglishCodes) {
  const dict = APP_TRANSLATIONS[code];
  assert.ok(dict, `APP_TRANSLATIONS missing language '${code}'`);
  const keys = Object.keys(dict);
  const missing = appEnKeys.filter((k) => !(k in dict));
  const extra = keys.filter((k) => !(k in APP_TRANSLATIONS.en));
  assert.deepEqual(missing, [], `APP_TRANSLATIONS[${code}] missing keys: ${missing.join(', ')}`);
  assert.deepEqual(extra, [], `APP_TRANSLATIONS[${code}] extra keys: ${extra.join(', ')}`);

  for (const key of appEnKeys) {
    const val = dict[key];
    assert.equal(typeof val, 'string', `APP_TRANSLATIONS[${code}][${key}] must be string`);
    assert.ok(val.trim().length > 0, `APP_TRANSLATIONS[${code}][${key}] is empty`);
    if (!ALLOWED_UNIVERSAL_APP_KEYS.has(key)) {
      assert.notEqual(
        val.trim(),
        APP_TRANSLATIONS.en[key].trim(),
        `APP_TRANSLATIONS[${code}][${key}] fell back to English`,
      );
      assert.notEqual(
        translate(code, key).trim(),
        APP_TRANSLATIONS.en[key].trim(),
        `translate('${code}', '${key}') returned English fallback`,
      );
    }
  }
}

// 3. AUTH_TRANSLATIONS key parity + no English fallbacks
const authEnKeys = Object.keys(AUTH_TRANSLATIONS.en);
const ALLOWED_UNIVERSAL_AUTH_KEYS = new Set(['brand.name']);
for (const code of nonEnglishCodes) {
  const dict = AUTH_TRANSLATIONS[code];
  assert.ok(dict, `AUTH_TRANSLATIONS missing language '${code}'`);
  const missing = authEnKeys.filter((k) => !(k in dict));
  const extra = Object.keys(dict).filter((k) => !(k in AUTH_TRANSLATIONS.en));
  assert.deepEqual(missing, [], `AUTH_TRANSLATIONS[${code}] missing keys: ${missing.join(', ')}`);
  assert.deepEqual(extra, [], `AUTH_TRANSLATIONS[${code}] extra keys: ${extra.join(', ')}`);

  for (const key of authEnKeys) {
    const val = dict[key];
    assert.equal(typeof val, 'string', `AUTH_TRANSLATIONS[${code}][${key}] must be string`);
    assert.ok(val.trim().length > 0, `AUTH_TRANSLATIONS[${code}][${key}] is empty`);
    if (!ALLOWED_UNIVERSAL_AUTH_KEYS.has(key)) {
      assert.notEqual(
        val.trim(),
        AUTH_TRANSLATIONS.en[key].trim(),
        `AUTH_TRANSLATIONS[${code}][${key}] fell back to English`,
      );
    }
  }
}

// 4. localizeQuestion.js parity + no English fallbacks across all 22 non-English languages
const refPromptKeys = Object.keys(QUESTION_PROMPTS.te);
const refOptionKeys = Object.keys(OPTION_LABELS.te);
const refRationaleKeys = Object.keys(RATIONALE_DESCRIPTIONS.te);

assert.equal(refPromptKeys.length, 23, `Expected 23 prompt keys, got ${refPromptKeys.length}`);
assert.ok(refOptionKeys.includes('Yes') && refOptionKeys.includes('No') && refOptionKeys.includes('Not sure yet') && refOptionKeys.includes('Other'));

for (const code of nonEnglishCodes) {
  // Prompts
  assert.ok(QUESTION_PROMPTS[code], `QUESTION_PROMPTS missing '${code}'`);
  const missingPrompts = refPromptKeys.filter((k) => !(k in QUESTION_PROMPTS[code]));
  const extraPrompts = Object.keys(QUESTION_PROMPTS[code]).filter((k) => !(k in QUESTION_PROMPTS.te));
  assert.deepEqual(missingPrompts, [], `QUESTION_PROMPTS[${code}] missing: ${missingPrompts.join(', ')}`);
  assert.deepEqual(extraPrompts, [], `QUESTION_PROMPTS[${code}] extra: ${extraPrompts.join(', ')}`);
  for (const prompt of refPromptKeys) {
    const localized = localizeQuestionPrompt(prompt, code);
    assert.ok(localized && localized.trim().length > 0, `Empty prompt localization for ${code}: ${prompt}`);
    assert.notEqual(localized.trim(), prompt.trim(), `Prompt fell back to English for ${code}: ${prompt}`);
  }

  // Options
  assert.ok(OPTION_LABELS[code], `OPTION_LABELS missing '${code}'`);
  const missingOptions = refOptionKeys.filter((k) => !(k in OPTION_LABELS[code]));
  const extraOptions = Object.keys(OPTION_LABELS[code]).filter((k) => !(k in OPTION_LABELS.te));
  assert.deepEqual(missingOptions, [], `OPTION_LABELS[${code}] missing: ${missingOptions.join(', ')}`);
  assert.deepEqual(extraOptions, [], `OPTION_LABELS[${code}] extra: ${extraOptions.join(', ')}`);
  for (const opt of refOptionKeys) {
    const localized = localizeOptionLabel(opt, code);
    assert.ok(localized && localized.trim().length > 0, `Empty option localization for ${code}: ${opt}`);
    assert.notEqual(localized.trim(), opt.trim(), `Option fell back to English for ${code}: ${opt}`);
  }

  // Rationales
  assert.ok(RATIONALE_DESCRIPTIONS[code], `RATIONALE_DESCRIPTIONS missing '${code}'`);
  const missingRationales = refRationaleKeys.filter((k) => !(k in RATIONALE_DESCRIPTIONS[code]));
  const extraRationales = Object.keys(RATIONALE_DESCRIPTIONS[code]).filter((k) => !(k in RATIONALE_DESCRIPTIONS.te));
  assert.deepEqual(missingRationales, [], `RATIONALE_DESCRIPTIONS[${code}] missing: ${missingRationales.join(', ')}`);
  assert.deepEqual(extraRationales, [], `RATIONALE_DESCRIPTIONS[${code}] extra: ${extraRationales.join(', ')}`);
  for (const rationale of refRationaleKeys) {
    const localized = localizeQuestionReason(rationale, code);
    assert.ok(localized && localized.trim().length > 0, `Empty rationale localization for ${code}: ${rationale}`);
    assert.notEqual(localized.trim(), rationale.trim(), `Rationale fell back to English for ${code}: ${rationale}`);
  }

  // Provenance templates
  assert.ok(PROVENANCE_TEMPLATES[code], `PROVENANCE_TEMPLATES missing '${code}'`);
  for (const fnKey of ['uncertain', 'supported', 'clientAnswered', 'detailsLabel']) {
    assert.equal(typeof PROVENANCE_TEMPLATES[code][fnKey], 'function', `PROVENANCE_TEMPLATES[${code}].${fnKey} must be a function`);
  }
  const uncertainSample = 'Normalized from Telugu message; interpretation is uncertain and requires review (original text preserved in evidence).';
  const localizedUncertain = localizeQuestionReason(uncertainSample, code);
  assert.notEqual(localizedUncertain, uncertainSample, `Uncertain provenance fell back to English for ${code}`);
  assert.ok(localizedUncertain.includes('Telugu'), `Uncertain provenance for ${code} did not preserve <lang>`);
}

// 5. PublicClientFormPage.jsx, LanguageContext.jsx, global.css, and Telugu typo checks
const publicFormSrc = fs.readFileSync(path.join(frontendRoot, 'src/pages/PublicClientFormPage.jsx'), 'utf8');
assert.ok(publicFormSrc.includes("t('publicForm.badge')"), 'PublicClientFormPage missing t("publicForm.badge")');
assert.ok(publicFormSrc.includes("t('publicForm.defaultTitle')"), 'PublicClientFormPage missing t("publicForm.defaultTitle")');
assert.ok(publicFormSrc.includes("t('publicForm.defaultIntro')"), 'PublicClientFormPage missing t("publicForm.defaultIntro")');
assert.ok(publicFormSrc.includes("t('publicForm.errCompleteAll')"), 'PublicClientFormPage missing t("publicForm.errCompleteAll")');
assert.ok(!publicFormSrc.includes('>Client Clarification<'), 'PublicClientFormPage still has hardcoded Client Clarification');

const globalCssSrc = fs.readFileSync(path.join(frontendRoot, 'src/styles/global.css'), 'utf8');
assert.ok(globalCssSrc.includes('html:not([lang="en"])'), 'global.css missing html:not([lang="en"]) rule');
assert.ok(globalCssSrc.includes('line-height: 1.32'), 'global.css missing line-height: 1.32');

const localizeQuestionSrc = fs.readFileSync(path.join(frontendRoot, 'src/i18n/localizeQuestion.js'), 'utf8');
assert.ok(!localizeQuestionSrc.includes('డ్యాష్బర్డ్'), 'Found typo డ్యాష్బర్డ్ in localizeQuestion.js');

console.log(
  `I18N_PARITY_VERIFIED: ${allCodes.length} languages, ${appEnKeys.length} app keys, ${authEnKeys.length} auth keys, ${refPromptKeys.length} prompts, ${refOptionKeys.length} options, ${refRationaleKeys.length} rationales.`,
);
