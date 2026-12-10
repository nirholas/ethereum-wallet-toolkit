# Site Deployment

The public site is one static build of [`web/`](../web/README.md): the EVM vanity wallet generator at `/`, the CREATE2 vanity grinder at `/create2`, and this `docs/` folder at `/docs/`. It has no server code and makes no network calls; keys never leave the browser.

| Host | URL | How it is served |
|------|-----|------------------|
| GitHub Pages (canonical) | https://nirholas.github.io/ethereum-wallet-toolkit/ | `gh-pages` branch, root folder, no Jekyll |
| Cloudflare Workers (mirror) | https://ethereum-wallet-toolkit.nirholas.workers.dev | Static-assets Worker `ethereum-wallet-toolkit`, config in `web/wrangler.jsonc`, headers in `web/public/_headers` |

Both pages set a strict Content-Security-Policy in a `<meta>` tag (`script-src 'self'`, no third-party origins), so the policy holds on GitHub Pages too, which cannot send custom headers. Canonical links, the sitemap and social tags point at the GitHub Pages URL.

## Build

```bash
cd web
npm install
npm test
npm run build      # vite build, then scripts/copy-docs.mjs copies ../docs to dist/docs
```

## Deploy

From `web/` (the Cloudflare mirror also needs `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` exported):

```bash
npm run deploy:gh-pages    # build + push dist to the gh-pages branch (GitHub Pages, canonical)
npm run deploy             # build + wrangler deploy (Cloudflare mirror)
```

Deploys are manual. GitHub Actions is not used for this site.

## Verify

```bash
for u in / /create2 /docs/ /og.png /robots.txt /sitemap.xml /llms.txt /llms-full.txt /.well-known/security.txt /nope; do
  curl -s -o /dev/null -w "$u %{http_code} %{content_type}\n" https://nirholas.github.io/ethereum-wallet-toolkit$u
done   # 200 for every path except /nope, which is 404
```

The build copies the repository root `llms.txt` and `llms-full.txt` into `dist/` (`web/scripts/copy-docs.mjs`), and `web/public/` supplies `robots.txt`, `sitemap.xml` and `.well-known/security.txt`. On a github.io project site these files live under the project path, so they are not the host-root `robots.txt` or `security.txt`; crawlers read the host root at https://nirholas.github.io/robots.txt, which is served by the nirholas.github.io user site and already lists this project's sitemap. The deploy script writes `.nojekyll` so the dot-directory `.well-known` is published.

## Rollback

- Cloudflare: `npx wrangler deployments list`, then `npx wrangler rollback <version-id>` from `web/`.
- GitHub Pages: revert the last commit on the `gh-pages` branch and push it.
