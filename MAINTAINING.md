# Maintaining lumanta.co

Everything a developer needs to run, change and recover the Lumanta website. Content rules for editing with
Claude are in `CLAUDE.md`; read both before changing anything.

## Ownership

| What | Owner | Notes |
|---|---|---|
| Website code (this repository) | McCord Creative Concepts, LLC: GitHub organization **Lumanta-Official** (`github.com/Lumanta-Official/lumanta-website`, moved from `dyadmarketects` on Dec 10, 2026) | Maintainer: DYAD Marketects (Vincent King, GitHub `dyadmarketects`), org member with Admin on the repository. The repository stays public (GitHub Pages on a free organization needs it) |
| Domain `lumanta.co` and DNS | McCord Creative Concepts, LLC (GoDaddy, Julie's account) | Auto renew and domain lock on. Vince has delegate access; edits need a one-time code sent to the account email. `www` CNAME points to `lumanta-official.github.io` |
| Hosting | GitHub Pages (free), from this repository's `main` branch | HTTPS certificate is automatic. Org domain verification TXT record `_github-pages-challenge-Lumanta-Official` (keep it) |
| Form backend: Apps Script web app "Lumanta Website Forms" and its Google Sheet "Lumanta Website Signups" | Still in `dyadmarketects@gmail.com` (see "Forms") | Move to a company Google account later. Emails `julie@lumanta.co` and `dyadmarketects@gmail.com` on each submission |
| Google Search Console | Julie's Google account: URL-prefix property `https://lumanta.co/` (verified with `google5f8e121c19a03a39.html`); Vince's older property (verified with `google26c41c8f333b9c16.html`) | Keep both verification files in the site root. An unfinished Domain property for lumanta.co is in Julie's account (optional DNS TXT verification) |
| Google Analytics 4 | Property "Lumanta", web stream `https://lumanta.co`, Measurement ID `G-6S8NC1W17B`, in the DYAD Marketects Analytics account (`dyadmarketects@gmail.com`) | Loads only after a visitor taps Accept on the cookie notice (`assets/js/cookies.js`, `GA_ID`). Add Julie as an Administrator, or move the property to a company account, when she wants her own access |
| Email (`@lumanta.co`) | Microsoft 365 from GoDaddy | Its DNS records (MX, SPF, DMARC, autodiscover and others) must never be changed when editing website records |

Update this table whenever an owner or account changes.

## How the site works

- A static site: plain HTML pages in the root, CSS in `assets/css/`, JavaScript in `assets/js/`. No build step,
  no framework, no package installs. What's in `main` is exactly what's live.
- Clean URLs: GitHub Pages serves `catch.html` at `https://lumanta.co/catch`. Internal links and canonicals use the
  clean form.
- Pages: `index.html` (home), `catch.html`, `shift.html`, `rise.html` (the method), `support.html`, `privacy.html`,
  `terms.html`, `404.html` (noindex), `donate.html` (noindex redirect stub).
- Animation stack: GSAP 3.12.5 with ScrollTrigger, and Lenis 1.1.13 smooth scrolling, all self-hosted in
  `assets/js/vendor/`. `assets/js/main.js` runs the home page choreography; `method.js` the Catch/Shift/Rise demos;
  `pages.js` the inner pages. People with "reduce motion" turned on get a static version.
- Particles: `assets/js/particles.js` is a small WebGL engine that draws the loader logomark and the "static"
  section from `assets/data/lumanta-particles.bin` (72,000 points). It draws offscreen and composites, because
  Macs (Safari and Chrome on Apple's Metal) hide the additive glow otherwise. Test any change on a Mac.
- Hero video: `assets/video/hero-1080.mp4` (desktop) and `hero-720.mp4` (phones).
- Fonts: Dazzle Unicase (licensed for web use) and Poppins (OFL), self-hosted in `assets/fonts/`.
- Caching: CSS and JS are loaded with `?v=` versions. Change the version on every page that loads a file you change.

## Deploying

1. Branch from `main`, make the change, run `python3 tools/check_site.py`, preview locally
   (`python3 -m http.server 8000`).
2. Open a pull request. The **Site check** workflow runs `tools/check_site.py` and must pass.
   Changes under `assets/js/`, `assets/css/`, `assets/data/`, `assets/fonts/`, `assets/video/`, `.github/` and
   `tools/` need the code owner's review (`.github/CODEOWNERS`).
3. Merge. GitHub Pages publishes in about a minute. The **IndexNow** workflow then tells Bing about the sitemap URLs.
4. After an intentional design or code change, refresh the protected structure the check compares against:
   `python3 tools/check_site.py --update-baseline`, and commit `tools/site-baseline.json` in the same pull request.

Rolling back: on GitHub, open the merged pull request and click **Revert**, or locally
`git revert <commit>` and push through a pull request. Every version of the site is in the history.

## Domain and DNS (GoDaddy)

GitHub Pages serves lumanta.co because of the `CNAME` file in this repository plus these DNS records at GoDaddy:

- `A` records for `@` pointing to GitHub Pages: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
- `CNAME` for `www` pointing to `<github-account>.github.io` (the account or organization that owns this repository)
- A `TXT` record from GitHub's domain verification (Organization settings > Pages > Verified domains), which stops
  anyone else's repository from claiming lumanta.co
- Email (MX and related records) belongs to the email provider. Don't touch them when changing website records.

If the repository moves to another account, update the `www` CNAME to the new `<account>.github.io`, re-verify the
domain under the new account, then confirm Settings > Pages shows lumanta.co with **Enforce HTTPS** checked.

## Forms (founding members and support messages)

- `assets/js/forms.js` posts the **founding member** form (`#joinForm` on Home, Catch, Shift and Rise) and the
  **support** form (`#msgForm` on Support) to the Apps Script web app at `ENDPOINT`.
- The script checks the "I'm not a robot" proof of work (ALTCHA, self-hosted, no cookies), saves each submission to
  the Google Sheet and emails the notification addresses. If a save fails, the form tells the visitor and keeps
  what they typed.
- The script's source is in `backend/apps-script/` (copied from the Apps Script editor). Keep that copy current
  whenever the script changes, so the backend can be rebuilt from this repository.
- Secrets (for example the ALTCHA key) live in the script's **Project Settings > Script properties**, never in this
  repository. Recreate them by hand if the script is ever rebuilt.

Moving the backend to a new Google account:
1. In the new account, make a copy of the Sheet (or transfer ownership of the existing Sheet and script to it).
2. Open Extensions > Apps Script, paste the code from `backend/apps-script/`, and recreate the Script properties.
3. Deploy > New deployment > Web app: execute as **Me**, access **Anyone**. Copy the new `/exec` URL.
4. Put the new URL in `ENDPOINT` in `assets/js/forms.js`, bump `forms.js?v=` on every page, refresh the baseline,
   open a pull request, and submit a real test on both forms after it's live.
5. Keep the old deployment running for a day, then archive it.

## Backups and recovery

- The repository history is the primary backup of the website. Each owner and the maintainer keeps a local clone;
  run `git pull` monthly to keep it current.
- Monthly: download the repository ZIP (Code > Download ZIP) and the Google Sheet (File > Download > .xlsx) to the
  company's OneDrive "Lumanta Website Backups" folder.
- Account recovery: every account in the ownership table has two-factor authentication on, with recovery codes stored
  in the company password manager, and at least two owners or admins where the service allows it.
- If GitHub were ever unavailable, the site can be served from any static host (Netlify, Cloudflare Pages, GoDaddy
  hosting) by uploading the files. On hosts without clean URLs, add rewrite rules so `/catch` serves `catch.html`,
  serve `404.html` for missing pages, and serve `.bin` files as `application/octet-stream`.

## Search and AI visibility

- `sitemap.xml` lists the indexable pages with honest `<lastmod>` dates. `robots.txt` allows everything.
- `llms.txt` is the plain language summary for AI systems. Keep it factual and current.
- Google Search Console is verified with `google5f8e121c19a03a39.html` (Julie's property) and `google26c41c8f333b9c16.html` (Vince's); IndexNow (Bing) with
  `83294c464466bd134804d9caf303ce32.txt` and `.github/workflows/indexnow.yml`. Keep these files.
- After publishing a new page, request indexing in Google Search Console (this can't be automated).
