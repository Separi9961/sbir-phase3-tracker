import { copyFileSync, existsSync, mkdirSync, readdirSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const EXPECTED_FILES = [
  'cohort_maturity.json',
  'branch_and_offices.json',
  'interagency_crossover.json',
  'pricing_types.json',
  'pl119_83_lenses.json',
  'methodology_audit.json',
];

const __dirname = dirname(fileURLToPath(import.meta.url));
const webRoot = resolve(__dirname, '..');
const sourceDir = resolve(webRoot, '..', 'data', 'analytics');
const targetDir = resolve(webRoot, 'public', 'data');

mkdirSync(targetDir, { recursive: true });

if (existsSync(sourceDir)) {
  const files = readdirSync(sourceDir).filter((name) => name.endsWith('.json'));
  if (files.length === 0) {
    throw new Error(`No analytics JSON files found in ${sourceDir}`);
  }
  for (const file of files) {
    copyFileSync(join(sourceDir, file), join(targetDir, file));
  }
  console.log(`Synced ${files.length} analytics JSON files -> web/public/data/`);
} else {
  console.log(`Source directory ${sourceDir} not present; verifying committed web/public/data/ files...`);
}

const missing = EXPECTED_FILES.filter((name) => !existsSync(join(targetDir, name)));
if (missing.length > 0) {
  throw new Error(`Missing required analytics JSON files in ${targetDir}: ${missing.join(', ')}`);
}
console.log(`Verified all ${EXPECTED_FILES.length} analytics JSON files in web/public/data/`);
