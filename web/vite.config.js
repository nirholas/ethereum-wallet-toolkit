import { defineConfig } from 'vite';
import { resolve } from 'node:path';

// Two static pages, relative asset paths so the build works from any
// sub-path (GitHub Pages project site, Cloudflare Pages, or file://-free
// local preview). Workers are emitted as ES modules.
export default defineConfig({
	base: './',
	build: {
		outDir: 'dist',
		emptyOutDir: true,
		target: 'es2022',
		rollupOptions: {
			input: {
				index: resolve(import.meta.dirname, 'index.html'),
				create2: resolve(import.meta.dirname, 'create2.html'),
			},
		},
	},
	worker: { format: 'es' },
	test: { include: ['tests/**/*.test.js'], environment: 'node' },
});
