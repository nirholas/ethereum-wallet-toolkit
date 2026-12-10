// Publishes the repository's docs/ folder at /docs/ of the built site, so the
// generators and the reference docs ship as one deploy. docs/_headers is
// skipped: the site's own public/_headers covers /docs/*.
import { cpSync, existsSync } from 'node:fs';
import { resolve, basename } from 'node:path';

const root = resolve(import.meta.dirname, '..');
const from = resolve(root, '..', 'docs');
const to = resolve(root, 'dist', 'docs');
if (!existsSync(resolve(root, 'dist'))) {
	console.error('dist/ is missing: run vite build first.');
	process.exit(1);
}
cpSync(from, to, { recursive: true, filter: (src) => basename(src) !== '_headers' });
console.log(`copied ${from} -> ${to}`);
