# lumanta.co: rules for editing this site with Claude

lumanta.co is the website for **Lumanta**, a groundbreaking, intuitive thought-awareness app founded by Julie McCord
(owned by McCord Creative Concepts, LLC). Site designed and built by DYAD Marketects (Vincent King), who maintains it.

It's a hand-built static site (plain HTML, CSS and JavaScript, no build step) hosted on GitHub Pages. Every push to
`main` goes live at https://lumanta.co within about a minute. Treat `main` as the live website.

Read this whole file before changing anything. If a request would break one of these rules, say so plainly, explain
what would break, and offer a safe way to get what the person wants. Never "make it work" by loosening a rule.

## How every change is made (no exceptions)

1. Start from the latest `main` and make a new branch: `git fetch origin && git checkout -B edit/<short-name> origin/main`.
2. Make the smallest change that does the job. Content edits change text, links and images only (see "What content editors can change").
3. Bump the `?v=` version of any CSS or JS file you changed, in **every** page that loads it (see "Caching").
4. Run the site check and fix everything it reports as an error: `python3 tools/check_site.py`.
5. Look at the result in a browser at desktop (1440px wide) and phone (390px wide) sizes, including the section you
   changed, and confirm the loader, hero video, particle "static" section and app walkthrough still animate.
   A quick local preview: `python3 -m http.server 8000`, then open http://localhost:8000/ (pages like `/catch` are `catch.html` locally).
6. Open a pull request into `main` describing what changed and why, with before and after screenshots for anything visual.
   Never push straight to `main`. The "Site check" must pass before merging, and changes to code files need Vince's review.
7. If anything about a change is uncertain, ask instead of guessing.

## What content editors can change

Safe, with the process above:
- Words inside existing elements: headings, paragraphs, list items, button labels, FAQ questions and answers,
  the founder bio, Support page answers, Privacy Policy and Terms text.
- Link targets of existing links (for example, adding the App Store and Google Play URLs to the store buttons when the app launches).
- Swapping an existing image for a new one of the **same shape**: same width and height attributes (or the same
  aspect ratio with updated attributes), WebP format, under 400 KB, with meaningful `alt` text.
- Page `<title>` and meta description (SEO rules below), and `llms.txt` facts that changed.

Ask Vince first (these need design and code work):
- New sections, new pages, removing sections, reordering sections, or changing layouts.
- Anything in `assets/css/`, `assets/js/`, `assets/data/`, `assets/fonts/`, `assets/video/`, `.github/` or `tools/`.
- Changing colors, fonts, spacing, animations, the cookie banner, or the forms.
- Adding any third party script, tracker, chat widget, analytics, font or embed.

## Never change

- **Element structure the animations depend on.** Don't rename, remove or move any `id`, `class`, `data-*`
  attribute or wrapper element. The scroll choreography (`assets/js/main.js`, `method.js`, `pages.js`) finds
  elements by these names. Change the words inside an element, not the element. The site check fails if an `id`
  disappears.
- **Text that animates word by word** (`data-anim="words"`) can change, but keep it about the same length and keep
  any `<em>` or `<span>` markup inside it.
- **The loader, hero video, particle engine and "static" section** (`#loader`, `#hero`, `#static`, `#space`,
  `assets/js/particles.js`, `assets/data/lumanta-particles.bin`). These are tuned for every browser, including a
  Mac-specific graphics fix.
- **Forms** (`#joinForm` on Home, Catch, Shift and Rise; `#msgForm` on Support) and `assets/js/forms.js`: field
  names, the "I'm not a robot" check (ALTCHA, `altcha-widget`), the consent wording and the Apps Script `ENDPOINT`.
  These carry the founding member list. Wording around a form can change; the form itself can't.
- **Vendor files** in `assets/js/vendor/` (GSAP, ScrollTrigger, Lenis, ALTCHA). Never update or replace them.
- **Ownership and verification files** in the root: `CNAME` (the lumanta.co domain), `google26c41c8f333b9c16.html`
  and any other `google<code>.html` file (Google Search Console), `83294c464466bd134804d9caf303ce32.txt` (IndexNow key), `.nojekyll`, `robots.txt`.
- **`404.html` stays `noindex`.** `donate.html` is a noindex redirect stub; leave it.

## Brand

- Name: **Lumanta** (one word, capital L only). Tagline: "Rise Above the Static."
- Method: **Catch, Shift, Rise**. The big question: "What could change in your life if you changed the way you think?"
- Colors (already defined in `assets/css/style.css` `:root`; never add new ones):
  ember orange `#FF9A3C`, glow pink `#FF5F8A`, lumen blue `#1E6FD9`, aurora aqua `#2EDFCF`, off white `#FAF7F5`.
- Fonts: Dazzle Unicase for headings (set in caps), Poppins for body. Don't add fonts.
- Logos live in `assets/img/` (`lumanta-mark.webp`, `lumanta-lockup*.webp`, `lumanta-stacked.webp`). Never stretch,
  recolor or redraw them; keep `width`/`height` proportional.

## Voice and claims

- Warm, calm, plain language. Short to medium sentences. Contractions are fine.
- Describe Lumanta as a groundbreaking, intuitive thought-awareness (or mindfulness) app. Never call it "simple"
  or "basic".
- Lumanta is not therapy and doesn't diagnose, treat, cure or prevent any condition. Never imply it does, and never
  promise someone will stop having negative thoughts. The practice is noticing.
- Never invent facts: no user numbers, ratings, reviews, testimonials, research results, prices, partners, awards,
  launch dates or features that Julie hasn't confirmed. If a sentence needs a fact we don't have, leave it out.
- The app isn't released until Julie says so. Until then, store buttons say "Coming soon" and there are no download links.
- The only selling on this site is links to the App Store and Google Play listings. No checkout, payments or prices on the site.

## SEO (keep what's ranking)

- Every indexable page keeps exactly one `<h1>`, a unique `<title>` of 60 characters or fewer, a unique meta
  description of 70 to 160 characters, and a canonical link to its own clean URL (`https://lumanta.co/catch`, not `catch.html`).
- Keep the main search phrase of each page in its title, H1 and first paragraph: Home (mindfulness app for negative
  thoughts), Catch (noticing negative thoughts), Shift (letting go of negative thoughts, including spiritually), Rise (freeing up mental space).
  Don't retarget a page to a different search without asking Vince.
- Keep Open Graph and Twitter tags in step with the title and description.
- JSON-LD (`<script type="application/ld+json">`) must stay valid JSON and match what's visible on the page
  (for example, FAQ answers in the schema must match the FAQ on the page).
- Links between pages use clean URLs (`catch`, `support`), never `.html`.
- When a page's content changes in a meaningful way, update its `<lastmod>` in `sitemap.xml` to today's date
  (and only then; dates must stay honest). Pushing to `main` then tells Bing automatically (IndexNow workflow).
- If a fact in `llms.txt` changes (for example, the launch), update it and its "Last updated" date.

## Performance

- No new libraries, frameworks, trackers or embeds. Images in WebP, sized for their slot, under 400 KB
  (hero and full width images under 600 KB), with `width`, `height`, `alt` and `loading="lazy"` below the first screen.
- Don't add autoplaying video. Don't add CSS animations of `box-shadow`, `filter` or other paint heavy properties.

## Caching

Browsers keep CSS and JS for a long time, so pages load them with a version, for example
`assets/css/style.css?v=20261026a`. When a CSS or JS file changes, change its `?v=` to today's date
(for example `?v=20261201-1`) on every page that loads it, or visitors keep seeing the old version.

## Privacy and the cookie banner

`assets/js/cookies.js` shows the cookie notice. Google Analytics 4 (`G-6S8NC1W17B`) is the only optional
tracking: it loads only after a visitor taps Accept, and Essential only keeps it off and clears its cookies.
Don't add any other tracking, and keep the Privacy Policy and banner in step with what the site does (ask Vince).
Form submissions go to the company's Apps Script and Google Sheet only; never send form contents to analytics.

## Where things are

- `MAINTAINING.md`: how the site, hosting, domain, forms and backups work (for any developer).
- `tools/check_site.py`: the site check (also runs automatically on every pull request).
- `tools/site-baseline.json`: the structure the check protects. Only Vince (or another maintainer) refreshes it, with
  `python3 tools/check_site.py --update-baseline`, after an intentional design change. Never run that to make a
  failing check pass.
