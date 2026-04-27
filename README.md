# Save SMO — static landing page

Single-file static site rebuilt from the Notion source. No build step, no JS framework, no tracking.

## Files

- `index.html` — the entire site (HTML + CSS + tiny JS, all inline)
- `content.md` — canonical Markdown source of truth. Edit here first, then mirror changes into `index.html`.
- `extract.py` — the script used to pull content out of the original Notion HTML scrape. Keep for reference; not needed at runtime.

## Local preview

```bash
# from the project folder
python3 -m http.server 8000
# open http://localhost:8000
```

Or just double-click `index.html`.

## Deploy options, ranked

### 1. GitHub Pages (recommended for this site)

Free, custom domain, full control, version-controlled. Pushing is the deploy.

```bash
# one-time setup
git init
git add index.html content.md README.md
git commit -m "initial Save SMO site"
# create a new public repo on github.com (e.g. save-smo)
git branch -M main
git remote add origin git@github.com:<you>/save-smo.git
git push -u origin main
```

Then on github.com:

1. Repo → **Settings** → **Pages**
2. Source: **Deploy from a branch**
3. Branch: **main**, folder: **/ (root)**
4. Save. Wait ~30 s. Site is live at `https://<you>.github.io/save-smo/`.

**Custom domain (e.g. savesmo.org):**
1. Buy the domain (Cloudflare Registrar or Porkbun ≈ $10–15/yr).
2. In GH repo Settings → Pages → Custom domain: enter `savesmo.org`. Check "Enforce HTTPS."
3. At your DNS provider, add four A records pointing the apex `@` at GitHub:
   `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   And a CNAME for `www` → `<you>.github.io`.
4. GH provisions a Let's Encrypt cert automatically within minutes.

Edits: `vim index.html` → `git push`. Live in seconds.

### 2. Cloudflare Pages

Faster CDN than GH Pages, instant rollbacks, equally free. Connect the same Git repo at pages.cloudflare.com → "Create project" → no build command, output dir `/`. Custom domain via Cloudflare DNS (one click if you bought the domain there). My pick if you want lower latency or a build pipeline later.

### 3. Netlify drop

Drag `index.html` onto app.netlify.com/drop. Live in 5 seconds at a random subdomain. Good for staging or quick shares; less convenient for ongoing edits than Git-based hosts.

### 4. Stick with Notion

Zero infra. Trade-offs: limited styling, slow first paint, weak SEO, hard to add forms or analytics. Use only if you don't care about polish.

## Editing workflow

1. Update `content.md` (the source of truth).
2. Mirror the change into `index.html` (sections share IDs and headings — search by heading text).
3. `git commit -am "tweak: <what>" && git push`.

If you find yourself maintaining both files getting old, the next step is a static site generator (Eleventy, Astro, or just a tiny build script that injects `content.md` into a template). Keep it static — no SSR, no Node runtime in production.

## Customizing

- Colors live in CSS variables at the top of `<style>`: `--accent` (navy), `--accent-2` (amber), `--paper`. Change those four values to reskin.
- Stats in the hero and the "factstrip" are hand-edited HTML — update them where they appear.
- The TOC, the body, and the `topbar nav` all link to the same heading IDs. If you rename a section, update all three.

## TODO ideas

- Drop in a `petition.html` with a Tally or Google Form embed if you want to collect signatures.
- Replace the placeholder Instagram link with an embedded `<video>` or a hosted MP4 to avoid third-party load.
- Add the actual poll source URL (the 67% blockquote currently has no link — find the original release and link it inline; uncited stats are the first thing critics will pick at).
- Add an Open Graph image (1200×630 PNG) so link previews on Twitter/Facebook/iMessage look good.

## Known content gaps to verify

These are claims in the original Notion page that you'll want to source or temper before promoting widely:

- **67% poll** — needs a citation link. Who polled? When?
- **"$20M annual revenue"** — verify against the city's Airport Fund budget.
- **"Daily felony and misdemeanor calls" at Tongva/Palisades/Reed** — strong claim, needs a public-records source (SMPD CAD data or a news article).
- **"NASA Force"** — confirm the exact program name; this looked like a paraphrase.
- **EVTOL "minutes" / "taxi prices"** — best framed as a near-term possibility, not a guarantee.

Sourcing these tightens the page against being dismissed as advocacy without basis.
