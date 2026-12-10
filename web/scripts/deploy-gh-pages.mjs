// Publishes web/dist to the gh-pages branch, which GitHub Pages serves at
// https://nirholas.github.io/ethereum-wallet-toolkit/ (source: gh-pages, /).
// Uses a temporary git worktree so the main checkout is never touched.
import { execFileSync } from 'node:child_process';
import { cpSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, resolve } from 'node:path';

const BRANCH = 'gh-pages';
const BASE = '/ethereum-wallet-toolkit/';
const web = resolve(import.meta.dirname, '..');
const dist = join(web, 'dist');
const git = (args, cwd = web) => execFileSync('git', args, { cwd, encoding: 'utf8' }).trim();

const sha = git(['rev-parse', '--short', 'HEAD']);
const dir = mkdtempSync(join(tmpdir(), 'ewt-gh-pages-'));
try {
	git(['fetch', 'origin', BRANCH]);
	git(['worktree', 'add', '--force', dir, `origin/${BRANCH}`]);
	git(['checkout', '-B', BRANCH], dir);
} catch {
	git(['worktree', 'add', '--force', '--detach', dir]);
	git(['checkout', '--orphan', BRANCH], dir);
}
try {
	for (const entry of readdirSync(dir)) if (entry !== '.git') rmSync(join(dir, entry), { recursive: true, force: true });
	cpSync(dist, dir, { recursive: true });
	// GitHub Pages: no Jekyll processing, and the 404 page is served at any
	// depth under the project path, so its root-absolute links get the prefix.
	writeFileSync(join(dir, '.nojekyll'), '');
	rmSync(join(dir, '_headers'), { force: true });
	const notFound = join(dir, '404.html');
	writeFileSync(notFound, readFileSync(notFound, 'utf8').replace(/(href)="\/(?!\/)/g, `$1="${BASE}`));
	git(['add', '-A'], dir);
	const changed = git(['status', '--porcelain'], dir);
	if (!changed) {
		console.log('gh-pages already matches this build.');
	} else {
		git(['commit', '-m', `deploy(site): publish web/dist built from ${sha}`], dir);
		git(['push', 'origin', `HEAD:${BRANCH}`], dir);
		console.log(`pushed ${BRANCH} (built from ${sha})`);
	}
} finally {
	git(['worktree', 'remove', '--force', dir]);
}
