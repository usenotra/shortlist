# Brand image in AI answers

Contents: what we saw · how the image seems to be chosen · audit · changes · measuring it · limits

ChatGPT (most visibly the iOS app) shows a small square image next to each company it lists in an
answer. When the image is someone else's product badge, a news photo or a same-named company's
logo, the brand looks wrong at the exact moment a buyer is choosing. This reference is how to audit
and improve which image appears.

**Evidence status: hypothesis.** The pattern below comes from Notra's own tests in December 2026
(ChatGPT iOS, repeated chats; one brand got 7 different images in 9 runs, never from its own site).
That is a small sample on one engine. The changes follow from the pattern but are untested. Label
the pattern *Sampled (n = 9, one brand, ChatGPT iOS)* and the fixes as untested in any report, ship them, and re-measure the same prompts 1 to 2 weeks later.

## What we saw

- The image almost never came from the company's own website. For a brand with a weak image
  footprint it came from a different page in almost every run: a shop's product badge, a blog post,
  a post on X, an unrelated company with the same name, a news article.
- That happened even when the prompt named the brand's domain and the answer linked to it.
- It did **not** use the favicon, the apple-touch-icon or the Schema.org `logo`.

## How the image seems to be chosen

ChatGPT picks an image from a page in its search results that it associates with the brand name.
Brands whose own logo or site image dominates an image search for their name got their own image.
The rest got whatever image was nearby in the results. A logo that exists only as an inline SVG or
a CSS background can't be indexed by image search, so it never competes.

So the lever is the brand's **image footprint**: crawlable image files of the logo, on pages that
rank for the brand name, with file names and alt text that tie them to the brand.

## Audit first

Run:

```bash
python3 <skill folder>/scripts/brand_image_audit.py https://example.com --brand "Example" --out geo/brand-image.json
```

It checks, and you report:

- Whether the logo exists anywhere as an image file (`<img>` with a PNG, JPG, WebP or SVG source)
  or only as inline SVG or a CSS background.
- What the Organization JSON-LD `logo` points to: URL, file name (descriptive or hashed), pixel
  size and aspect ratio.
- The homepage `og:image`: size, aspect ratio, and whether a square centre crop would still show
  the brand (the script can't see the pixels' meaning; open the image and look).
- Whether `/brand`, `/press`, `/press-kit`, `/media` or `/about` exist.
- How many `<img>` elements on the checked pages have empty or missing alt text, or hashed file
  names.
- Which profiles `sameAs` lists, and which common ones are missing.
- Whether a web app manifest with 192 and 512 px icons exists (optional).

Also do by hand: an image search for the brand name (and "<brand> logo", and "<brand> <category>")
on Google and Bing. Note whose images dominate. If a same-named company or product owns the image
results, that is the name-clash case below.

## Changes (hypothesis)

1. **Logo as a real image file.** Export the full brand logo as a square PNG of at least 512×512,
   plus an SVG and light and dark versions, at descriptive URLs such as `/<brand>-logo.png`. Show the
   PNG as a real `<img alt="<Brand> logo">` on the site, at least in the footer. An inline SVG in the
   header can stay for users.
2. **Organization `logo` in JSON-LD.** Point it at that square file (at least 112×112, ideally 512+),
   with a descriptive file name and the full brand mark, not a single letter or symbol.
3. **A `/brand` page (press kit).** Logo files with download links, alt text and file names that
   name the brand and its category ("<Brand> <category>"), one or two sentences on what the company
   does, and the logo as the page's `og:image`. Add it to the sitemap (and llms.txt if present) and
   link it from the footer.
4. **Homepage `og:image`.** If it's wide and the logo is small or off-centre, a square crop shows
   something else. Either make the logo the visual centre, or keep it for social previews and rely
   on changes 1 to 3.
5. **Alt text and file names.** Image search can't connect `alt=""` and hashed file names to the
   brand. Write short, accurate alt text that names the brand where it fits. Decorative images keep
   empty alt.
6. **Complete `sameAs`.** Every official profile: LinkedIn, X, Instagram, YouTube, GitHub,
   Crunchbase, investor or accelerator pages, App Store and Play Store. Make sure each profile's
   avatar is the full brand logo: these profiles show up as image sources too.
7. **Optional:** a web app manifest with 192 and 512 px icons. Minutes of work; doesn't affect this.

Don't spend time on the favicon or apple-touch-icon for this. The tests showed ChatGPT doesn't use
them.

**Name clashes.** If another company or a common word shares the name, pair the name with the
category everywhere you add titles, alt text and descriptions ("Notra content platform", not
"Notra"), so search can tell them apart. In Notra, also record the other company as a name
collision.

## Done when

- `/<brand>-logo.png` (or similar) loads and appears as an `<img>` on at least the homepage and
  `/brand`.
- The Organization JSON-LD `logo` points to that file and validates in Google's Rich Results Test.
- `/brand` returns 200 and is in the sitemap.
- No meaningful `<img>` has empty alt text (rerun the script).
- A short report lists what the audit found, what changed, and the re-measure date.

Never edit the user's site without a yes; draft the changes into `geo/fixes/` first.

## Measuring it

Re-measure the same prompts, the same way, before and 1 to 2 weeks after shipping. For each run,
record which source page each brand's image came from, then report "own image in N of M runs" per
brand, never one screenshot.

- **By hand:** in ChatGPT, tap or share a brand's image tile and note the page it opens. A shared
  tile gives a `chatgpt.com/s/i_…` link that names the source.
- **Automated (iOS):** with Appium and the XCUITest driver on a real iPhone, each tile is a button
  whose accessibility label is `Open <source page title>`, so the page source lists every tile's
  source without tapping. Run 5 to 10 fresh temporary chats per prompt.
- Log rows to `geo/brand-image-runs.csv`:

```csv
date,engine,surface,prompt_id,run,brand,image_source_url,image_source_title,own_domain
```

Images vary run to run like answers do. With 9 runs, "own image 1 of 9 → 6 of 9" is a real change;
"2 of 9 → 3 of 9" isn't (`scripts/rate_compare.py 1/9 6/9`).

## Limits

- One engine and surface tested (ChatGPT iOS). Other engines and the web app may pick differently.
- Small samples, one category of prompts, one period. Treat the mechanism as a working theory.
- Image search ranking for a brand name moves slowly; expect weeks, not days.
