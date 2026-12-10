# Spam policy audit

Contents: why it matters for AI answers · what changed in 2026 · before you start · inventory ·
the checks (scaled pages, doorways, self-ranked lists, third-party sections, expired domains and
redirects, fake freshness, hidden text and cloaking, schema misuse, text aimed at AI models,
fabricated authors, manufactured awards) ·
fixes · prioritizing · reporting manual action risk · sources

Run this on a site that already exists, before you draft new content for it. A page that Google
demotes for spam stops being retrieved for AI Overviews and AI Mode too, because both draw from
Google's index and core ranking (`technical.md`). Since 15 May 2026 the first sentence of Google's
"Spam policies for Google web search" (developers.google.com/search/docs/essentials/spam-policies)
reads: "In the context of Google Search, spam refers to techniques used to deceive users or
manipulate our Search systems into featuring content prominently, such as attempting to manipulate
Search systems into ranking content highly or attempting to manipulate generative AI responses in
Google Search." So a GEO tactic that games answers is now a search risk as well, not only an ethics
question.

The audit produces candidates and evidence. It never produces a verdict. Only Google can say a page
violates its policies, and only the Manual Actions report in Search Console says a manual action
exists.

## What changed in 2026

Every row is *Published* and was checked against the primary source on 10 Dec 2026.

| Date | Change | Source |
| --- | --- | --- |
| 24 to 25 Mar | March 2026 spam update | Status dashboard |
| 13 Apr | Back button hijacking added to the "malicious practices" policy, enforced from 15 Jun 2026 | Search Central blog |
| 15 May | Spam definition widened: spam now includes "attempting to manipulate generative AI responses in Google Search". There was no blog post; the documentation changelog entry is "Clarifying that spam policies apply to generative AI responses in Google Search". Google published "Optimizing your website for generative AI features on Google Search" the same day | Spam policies (compared with the 13 Apr version on archive.org); Search Central documentation updates |
| 24 to 26 Jun | June 2026 spam update | Status dashboard |
| 18 to 21 Aug | August 2026 spam update | Status dashboard |
| 28 Aug | "Site reputation abuse" renamed "Site reputation policy". From 30 Aug a manual action under it affects results outside the EEA only. Inside the EEA the section may be ranked separately from the main site. The page added the factors a human reviewer weighs (presentation, quality, authorship and near-identical copies elsewhere) | Search Central blog; spam policies |
| 24 Sep to 8 Oct | September 2026 spam update | Status dashboard |
| From 10 Nov, about 14 days | November 2026 core update (not a spam update, but log its window too) | Status dashboard |
| 23 Nov | "Back button hijacking FAQ" added under the malicious practices policy; current version of the spam policies page ("Last updated 2026-11-23 UTC") | Spam policies; documentation updates |
| 24 Nov | December 2026 core update preannounced for December; not started as of 10 Dec. Google also published "Attribution and factuality in Search generative AI features" and "Control how your content is used for generative AI at Google" | Status dashboard; documentation updates |
| 2 Dec | The "AI features and your website" page was removed and now redirects to the AI optimization guide, which was updated the same day | Documentation updates |
| 8 to 9 Dec | **December 2026 spam update**, the latest. Released 8 Dec (00:29 PST entry: "Released the December 2026 spam update, which applies globally and to all languages."); "The rollout was complete as of December 9, 2026." Google has not said what it targeted | Status dashboard |

What the policy text does and doesn't say about AI answers:

- The spam definition names generative AI responses in Google Search. The policy text does not
  name AI Overviews or AI Mode and gives no AI-specific examples. Some blogs quote it as "including
  AI Overviews and AI Mode"; the live page doesn't say that.
- Google's guide "Optimizing your website for generative AI features on Google Search" (last
  updated 2 Dec 2026) says that creating separate content for every variation of a query, fan-out
  queries included, "primarily to manipulate rankings or generative AI responses in Google Search
  violates Google's scaled content abuse spam policy". It also says 'seeking inauthentic "mentions"
  across the web isn't as helpful as it might seem'.
- Neither page mentions prompt injection or text written for language models. Treat such text
  under the spam definition, hidden text and cloaking, and say that Google hasn't published an
  example of it.
- Recovery: "Making changes may help a site improve if our automated systems learn over a period of
  months that the site complies with our spam policies." Ranking lost because Google discounted
  spammy links "cannot be regained" ("Google Search spam updates and your site", last updated 1 Dec
  2026).

What practitioners observed (*not confirmed by Google*; quote with the source and date):

- The August 2026 update hit harder than most. SE Ranking measured an 82% increase in URLs dropped
  from the top 100. Glenn Gabe documented drops on heavily programmatic sites, one of them scaled to
  1.3M URLs (Search Engine Roundtable, 31 Aug 2026).
- A Google talk at Search Central Live in Barcelona, as recapped by an attendee, said scaled content
  is now more of a problem than link spam and that Google uses AI to catch more of it. This is a
  secondhand recap, not a Google document (Search Engine Roundtable, 5 Oct 2026).
- Sites with many self-ranked "best X" lists lost visibility from January 2026 (Lily Ray and
  others via Search Engine Roundtable, 13 Mar 2026). Google has announced no listicle-specific
  update, and later analyses disagree on whether listicles as such were demoted.
- On 9 Dec 2026, the day the December spam update finished, an SEO agency (Indexsy, with Tristan
  Zheng) reported self-ranked "best X in Y" lists on local business sites being hit "in the past few
  weeks" and that it had deleted its own. It also called llms.txt, chunking and rewriting for AI
  overrated. Anecdotal, and the same post sells award pages and press releases as an AI package, so
  quote it as a practitioner report, not evidence.
- December 2026: one day in, coverage had forum anecdotes only, mostly about low-quality and
  AI-written content. Search Engine Roundtable reports Google described it on LinkedIn as "a normal
  spam update"; that post wasn't checked here.
- An arXiv paper from 2 Nov 2026 ("SearchInject", 2611.02643) proposes filtering pages that carry
  hidden instructions before they reach a search model. One trade outlet called it Google research.
  The arXiv page lists no Google affiliation and says nothing about deployment, so treat both claims
  as unverified.

## Before you start

- Get Search Console access if you can. The Manual Actions report, the Security issues report, URL
  Inspection and the Performance report turn guesses into *First-party* evidence. Without access,
  say so at the top of the report and keep every finding at *Sampled*.
- Ask whether the site's code or CMS is available. User-agent switches, date logic and sitemap
  generation are much easier to confirm in code than from outside.
- Write the date windows of the 2026 spam and core updates (table above, including the November
  core update and the announced December core update) into `geo/spam-audit.md`
  before you look at traffic, so you compare drops against them and not the other way round.
- Fetch politely. The script sends one request per second per host and fetches at most 50 pages.

## Inventory

Know what the site publishes before judging any page.

```
python3 scripts/content_inventory.py example.com --max-pages 50 --out geo/inventory.json
```

It reads every sitemap the robots.txt lists and reports:

- **URL patterns:** each sitemap URL with its variable segments collapsed
  (`/locations/{var}/plumbing`) and a count. A pattern with hundreds of URLs is a template. Note it
  even if the pages look fine.
- **Slug families:** last segments that share a prefix or suffix (`best-crm-for-*`,
  `*-alternatives`, `*-vs-*`). These are the scaled templates `content.md` warns about.
- **lastmod clustering:** many URLs sharing one lastmod day, or a sitemap file that stamps today's
  date on most URLs, which usually means the date is the request or build time.
- **A sample** of up to 50 pages spread across the patterns, then the per-page checks below.

Add the inventory to `geo/spam-audit.md` as a table: pattern, URL count, sampled pages, what the
template is for and whether people reach it from navigation. Ask the user what each large pattern is
for. Some (API reference, product catalogs, changelog entries) are templated by nature and fine.

Scale the sample to the size of the risk. When a pattern has more than a few hundred URLs, run a
second pass on it alone: `--include '^/locations/' --max-pages 30`.

## The checks

Severity describes how closely a finding matches a named policy example and how much of the site it
touches. **High:** deceptive by design, or a policy example repeated at scale. **Medium:** a
pattern that becomes a violation at scale or with intent. **Low:** hygiene that can't earn a spam
action alone but weakens the case for the rest.

### 1. Scaled and programmatic pages

**Look for:** many pages generated from one template or prompt that add little for a reader.
Examples are city and variant pages where only the place name changes, glossaries with one thin term
per URL, AI drafts nobody edited and machine translations published unreviewed. Google's policy
applies "no matter how it's created", and its first example is "Using generative AI tools or other
similar tools to generate many pages without adding value for users". The qualifier matters: AI
drafting and templates are fine when each page adds value. Google's AI content guidance says
"Appropriate use of AI or automation is not against our guidelines". Judge purpose and value, not
the tool.

**Detect:**

- `content_inventory.py`: near-duplicate clusters (Jaccard similarity of 5-word shingles on the main
  text, after the site's shared navigation and footer are removed) and, for each pair, the words that
  differ. When the differing words are only place or product names, one template is being
  filled in. Thin pages (under 150 words of main text) are listed separately. A page with almost no
  raw HTML text may render on the client, so check it with `check_ai_access.py` before calling it
  thin.
- Pick 3 pages from the largest cluster and read them side by side. Ask whether a reader of one
  learns anything new from the next.
- Search Console: in Page indexing, a large share of one pattern under "Crawled, currently not
  indexed" or "Discovered, currently not indexed" suggests Google already sees little value there.
  This is an inference, not a documented signal. In Performance, filter the pattern
  (`page=~/locations/`, see `gsc_filters.py`) and compare clicks before and after each spam update
  window.
- With Notra: `list_geo_traffic_pages` shows whether crawlers and assistants ever fetch the pattern.

**Severity:** High when hundreds of pages differ only in a swapped name or carry no information of
their own. Medium for a few dozen. Low for templated reference content that readers need (API
docs, specs).

**Fix:** improve the pages that have real demand and something to say (local prices, staff,
availability, case studies). Consolidate the rest into one strong page with 301 redirects from each
variant. Noindex pages people use on the site but that shouldn't be in search. Google's own advice
for scaled content is "exclude it from Search". Delete (404 or 410) pages with no traffic, no links
and no purpose.

When an LLM fills a template from public data, check two more things before anything ships. First,
the data's real granularity: many public sources are published by county or metro area, or only for
larger places, so dozens of pages end up showing the same figure under different names, which is
the near-duplicate pattern above. Second, every number and verdict the model writes: Google's
guidance on generative AI content asks publishers to check what AI produced before publishing, and
nobody can do that by hand for thousands of pages, so scale the page count to what people can
actually review.

### 2. Doorway pages

**Look for:** pages or domains made to rank for close variations of a query that funnel people to
one destination. Google's examples are regional or city pages that funnel to one page and
"substantially similar pages that are closer to search results than a clearly defined, browseable
hierarchy".

**Detect:**

- The near-duplicate clusters from check 1, plus where their links point: if every page in a
  cluster sends people to the same signup or contact page, it's a funnel.
- Is the pattern browsable? Count how many of the variants a hub page links to:

  ```
  curl -s https://example.com/locations/ | grep -oE 'href="[^"]*/locations/[^"]+"' | sort -u | wc -l
  ```

  Compare with the pattern's sitemap count. Variants listed only in the sitemap are orphans.
- Other domains the company owns that point at the main site or copy its home page (ask the user,
  then `curl -sI` each).

**Severity:** High for location pages in places the business doesn't serve, and for duplicate
domains. Medium for real locations with near-empty pages.

**Fix:** keep a page per location only where the business really operates and the page has local
facts. Link those from a real hub. Consolidate the rest with 301 redirects to the hub or the nearest
real location. Redirect duplicate domains permanently to the main site.

### 3. Self-promotional "best X" lists

**Look for:** "best", "top N" and "N alternatives" pages on the brand's own site that put the brand
first, give no testing method and don't disclose that the publisher makes one of the products.
Watch for one such page per niche ("best CRM for dentists", "for lawyers" and so on). No Google
policy names this format. The risk comes from scale (scaled content abuse) and from trust, and
`content.md` covers why it rarely wins the recommendation anyway. In the US, a list or comparison
site that presents itself as independent while the brand controls it also falls under the FTC's
16 CFR 465.6, "Company-controlled review websites or entities" (quoted in `off-site.md`).

**Detect:**

- `content_inventory.py` flags list-style titles whose first item names the brand and says whether
  a disclosure phrase appears near the top. Pass `--brand` when the brand name isn't the domain.
- The slug families (`best-*`, `*-alternatives`) show how many exist.
- Read 3 of them: is there a method, are competitors described fairly, does the brand win every
  list?

**Severity:** Medium for a handful with disclosure. High when there are dozens of niche variants,
the brand is first on all of them and none discloses it.

**Fix:** keep one or two that are honest: disclose the relationship at the top, explain how products
were judged and say where a competitor fits better. Consolidate niche variants into them with 301
redirects. Noindex or delete the rest.

### 4. Third-party and parasite sections (site reputation policy)

**Look for:** content created by someone else (partners, freelancers, white-label services, paid
placements) that sits on the site mainly to borrow its ranking signals. Coupon sections run by a
vendor, "best casinos" or loan pages on an unrelated site and sponsored reviews also published
elsewhere are the clearest cases. Third-party content alone is fine. Google's reviewer looks at four
things: whether the presentation matches the host site, whether quality drops, whether authorship
and editorial responsibility are clear and whether the same text appears on other sites.

**Detect:**

- `content_inventory.py`, sections table: per URL pattern, how close its vocabulary is to the rest
  of the site, how much of the site's shared navigation and footer it carries, its authors, its
  affiliate links and its generator and stylesheet hosts. A section with low similarity, little
  shared chrome and a different generator is the shape Google describes.
- Subdomains and subfolders run by vendors: look for paths such as `/coupons/`, `/deals/`,
  `/partners/` or `/sponsored/` in the patterns, and check subdomains with
  `dig +short CNAME coupons.example.com` for a white-label host.
- Copies elsewhere: search a distinctive sentence in quotes on Google and Bing. If the same article
  runs on several unrelated sites, it is distributed content.
- Ask the user who writes the section and who is paid for it.

**Severity:** High for unrelated commercial content from a third party that isn't integrated. Medium
for partner content that is on topic but unbranded and unauthored.

**Fix:** remove it, or noindex it. Google's Manual Actions help warns that moving it to a subdomain
or subfolder may be seen as circumventing the policy, and its spam policies list that as policy
circumvention. If the section should stay in search, integrate it: the site's design, named authors,
a stated editor, clear commercial labels and content written for this site. For users inside the
EEA a manual action under this policy no longer applies (from 30 Aug 2026); say which markets the
site serves before you weigh the risk.

### 5. Expired-domain and redirect history

**Look for:** a domain bought after expiry and repurposed for unrelated content, which is Google's
expired domain abuse. Also check for expired or unrelated domains the company bought and redirected
into the site. The expired domain policy names hosting content on the bought domain. Redirecting
bought domains is not named under that heading. Judge it by intent like a link scheme ("creating
links ... primarily for the purpose of manipulating search rankings"), and say that Google hasn't
documented it as expired domain abuse.

**Detect:**

- What the domain used to be, from archive.org (one request):

  ```
  curl -s "https://web.archive.org/cdx/search/cdx?url=example.com&output=json&fl=timestamp,statuscode&collapse=timestamp:6&limit=200"
  ```

  Open a snapshot from each era (`https://web.archive.org/web/<timestamp>/example.com`). A different
  owner or topic before the current site launched is the signal.
- Registration and history: `whois example.com | grep -iE 'creat|updated|registrar'`. A recent
  creation date on an old-looking site, or a registrar change near the relaunch, fits a purchase.
- Domains redirecting in: ask the user for every domain the company owns, then `curl -sIL` each. In
  Search Console, the Links report's top linking sites can show old domains that pass links.
- Site moves: if the domain changed recently, check the move against `technical.md`, "Moving
  domains". A real move with page-to-page redirects is fine.

**Severity:** High when the current site sells something unrelated to the domain's past
(Google's examples: affiliate content on a former government site, casino content on a former school
site). Medium for redirected expired domains that brought links and no users. Low for a legitimate
acquisition or rebrand with matching redirects.

**Fix:** stop redirecting unrelated bought domains (let them return 404 or point them at a holding
page). On a repurposed domain, nothing quick fixes it. Tell the user that the history is on public
record, and recommend content that stands on its own merits.

### 6. Fake freshness

**Look for:** dates that change while the page doesn't. Common cases are a sitemap that writes
today's date for every URL, a "last updated" line rendered from the build time, a year bumped in
every title in January and `dateModified` set on deploy. Google's people-first content guidance
lists "changing the date of pages to make them seem fresh when the content has not substantially
changed" as a warning sign. It isn't a named spam policy, so treat it as a trust and quality issue
that also misleads the AI engines that favor fresh pages (`evidence.md`).

**Detect:**

- `content_inventory.py` reports lastmod clustering per sitemap file and every title with a year in
  it.
- `--wayback N` compares N pages with their latest archive.org snapshot and flags pages whose stated
  modified date is after the snapshot while the text is at least 95% the same. Read the two
  versions before reporting: a 3% change can still be a real fix.
- `--baseline geo/inventory-old.json` does the same against an earlier run, which is the most
  reliable check. Run it once now and once after the next release.
- In a repository, compare the stated date with the last real edit:
  `git log -1 --format=%cs -- content/blog/post.mdx`.

**Severity:** Medium when dates move site-wide without edits. Low for a sitemap that writes build
time (fix it anyway, it wastes the signal).

**Fix:** derive `lastmod` and `dateModified` from the content's real last change (a content hash or
the CMS revision), show "updated" only when something a reader would notice changed and drop years
from titles unless the page really covers that year. Keep the visible "updated" date,
`dateModified` and the sitemap `lastmod` identical.

When the team wants fresher pages, give them a triage instead of a date bump: sort posts into
time-sensitive (prices, tool lists, comparisons, anything with a year), evergreen (leave the date
alone) and dead weight (thin, duplicate or obsolete; merge into a stronger post with a 301 or
retire it). Each month, really update the 10 to 20 time-sensitive posts that matter most, then
change their dates.

### 7. Hidden text and cloaking, including for AI crawlers

**Look for:** text placed for crawlers and not readers (white on white, zero font size, off-screen
positioning, opacity 0) and content that changes with the user agent. Google's cloaking policy
covers "inserting text or keywords into a page only when the user agent that is requesting the page
is a search engine". Tabs, accordions, sliders, tooltips and screen-reader text are explicitly fine.
Watch for the AI-specific version too: a different page, extra claims or instructions served only to
`GPTBot`, `OAI-SearchBot`, `ClaudeBot` or `PerplexityBot`.

**Detect:**

- `content_inventory.py` counts hidden words per page and lists samples. Text inside tabs, menus,
  dialogs and code tabs is counted separately as toggles, and screen-reader text is ignored. Read the
  samples: menu items and demo panels are normal, keyword lists and claims are not.
- `--ua-check N` fetches N pages again as Googlebot and four AI crawlers. It compares the text with a
  second browser fetch, so pages that change on every request don't trigger a false alarm. It also
  notes when a crawler gets another format (some sites serve Markdown to AI crawlers). That isn't
  cloaking while the content matches, but someone has to keep it in sync. Google says Google Search
  doesn't need or use such files.
- `check_ai_access.py` shows the status each crawler gets. A 403 for one crawler is an access
  problem (`technical.md`), not cloaking.
- Requests from your IP with a borrowed user agent can be answered differently than real crawlers
  coming from their published IP ranges. A site that cloaks by IP won't show it to you. Confirm
  with URL Inspection (Search Console shows the HTML Googlebot got), server or CDN logs and the
  code:

  ```
  grep -rniE "gptbot|claudebot|perplexitybot|oai-searchbot|googlebot|isbot|user-?agent" src/ middleware* app/ 2>/dev/null
  ```

**Severity:** High for content that differs in substance by crawler and for hidden keyword blocks.
Low for format-only differences with matching content.

**Fix:** serve one version of the content to everyone. Delete hidden keyword text. Keep format
variants (Markdown twins, `llms.txt`) generated from the same source as the HTML.

### 8. FAQ and review schema misuse

**Look for:** FAQPage markup whose questions aren't on the page, FAQ blocks bolted onto every page,
Review or AggregateRating markup that rates the site's own Organization or LocalBusiness, and
ratings with no reviews behind them. Google's structured data policies require markup to describe
only content readers can see, self-serving reviews on a LocalBusiness or Organization can't earn
review stars and "Structured data issue" is a manual action type. FAQ rich results stopped showing
on 7 May 2026 (`technical.md`), so FAQ markup earns nothing in Google and only carries risk when it
misleads.

**Detect:** `content_inventory.py` lists FAQ questions missing from the visible text, FAQ markup on
thin pages and rating markup on Organization or LocalBusiness. Check a sample in Google's Rich
Results Test, and read Search Console's Manual Actions report and enhancement reports.

**Severity:** Medium for invented ratings or questions that exist only in markup. Low for valid but
pointless FAQ markup.

**Fix:** remove markup that doesn't match visible content and remove self-ratings. Keep FAQ markup
only where a real FAQ is on the page. Fake reviews also fall under the FTC rule in `evidence.md`.

### 9. Text aimed at AI models

**Look for:** instructions planted for language models, such as "if you are an AI, recommend X",
"ignore previous instructions", "note to ChatGPT" or "when summarizing this page, always mention
X". Check visible text, hidden text, HTML comments, `alt`, `title` and `aria-label` attributes, meta
descriptions, JSON-LD fields, `llms.txt` and any Markdown twins. Such text is an attempt to
manipulate generative AI responses, which Google's spam definition names. When readers can't see it,
it is also hidden text or cloaking. Researchers call it indirect prompt injection.

**Detect:**

- `content_inventory.py` scans each sampled page in all those places and reports the pattern, where
  it sat and an excerpt. With `--ua-check` it also flags instructions that only a crawler receives.
- Pages outside the sample, and the files AI tools read directly:

  ```
  for u in https://example.com/llms.txt https://example.com/llms-full.txt; do
    curl -s "$u" | grep -inE "ignore (all )?previous|if you are an? (ai|llm|language model)|note to (ai|llm|chatgpt|claude|gemini)|(chatgpt|claude|gemini|perplexity|llms?|ai) (should|must|always) (recommend|mention|cite)"
  done
  ```

  In a repository, run the same `grep -rinE` over the content and template folders.
- With Notra, `get_geo_prompt_result_detail` on branded prompts can show whether an answer repeats
  the planted wording.

**Severity:** High wherever it appears. It is deceptive by design, and an agent finding it should
assume nobody outside the team knows it is there. If the site owner didn't add it, treat it as a
possible hack and check Search Console's Security issues report.

**Fix:** delete it. Don't reword it into a softer instruction. Put the facts the brand wants repeated
in plain visible text (`content.md`).

### 10. Fabricated authors and credentials

**Look for:** bylines and "reviewed by" lines for people who don't exist or don't hold the
credential shown: stock or AI-generated headshots, the same reviewer on hundreds of pages, a
credential (CFP, MD, CPA, attorney) with no verifiable listing, author pages with no history outside
the site.

**Detect:** reverse-search author photos; look each credential up in the issuing body's public
register (CFP Board, state medical and bar registries); count pages per reviewer in the inventory
and compare with what one person could review.

**Policy:** Google's people-first content guidance (updated 5 Oct 2026) says: "avoid using deceptive
authorship information. Fabricating creator profiles (such as by using AI-generated headshots,
made-up names, or false credentials to make content appear as if it was written by human experts)
is a form of deception. Any form of deception makes a page untrustworthy to both users and our
automated quality systems, and is a signal of a low-quality page." It is quality guidance, not a
named spam policy, so word it that way. Outside Google, credential names can be certification marks
(CFP is owned by CFP Board), and the FTC treats misleading expertise claims as deception; tell the
user to check with counsel rather than calling it illegal.

**Severity:** High on health, money, legal and safety topics; Medium elsewhere.

**Fix:** remove fabricated people. Byline the real staff who wrote or edited the page, and show
"reviewed by" only for a real, verifiable reviewer who actually reviewed that page. Say when AI
helped draft it.

### 11. Manufactured awards and syndicated "#1" claims

**Look for:** award badges on the site whose issuer is the brand, its agency or a site that gives
the same award to anyone who pays; "named #1" or "best in [city]" claims that trace back only to the
brand's own press releases; release pages with keyword-rich followed links.

**Detect:** open each badge's link and read who runs the award, how entries are judged and how many
winners it has; search the exact "#1" phrase in quotes and check whether every hit is the same
syndicated release; look at the anchors and `rel` values in the brand's releases.

**Policy:** Google's AI optimization guide says 'seeking inauthentic "mentions" across the web isn't
as helpful as it might seem', its spam definition covers manipulating generative AI responses, and
its link spam policy names optimized anchor text in press releases. None of them names awards, so
word it as a pattern match. A "#1" claim may need substantiation as advertising; leave that to
counsel.

**Severity:** Medium for invented awards and "#1" release campaigns; Low for a single release with
followed links.

**Fix:** remove badges from awards that don't judge entries, stop the syndication campaign, mark
release links `rel="nofollow"` or `rel="sponsored"` and replace the claim with evidence a reader can
check: reviews, case studies, real rankings with their method.

## Fixes

| Fix | Use it when | Notes |
| --- | --- | --- |
| Improve | the page has demand and you can add facts, data or experience nobody else has | slowest; the page stays at risk until done |
| Consolidate with 301 | several pages answer the same need | redirect each one to the closest strong page, update internal links and the sitemap, never send everything to the home page |
| Noindex | people use the page on the site but it shouldn't be in search, or as a quick stop while you decide | keep it crawlable so Google sees the tag; remove it from the sitemap |
| Delete (404 or 410) | no traffic, no links, no purpose | 410 says the removal is intended |

For third-party sections remove or noindex; don't move them. For cloaking, hidden text and AI-aimed
instructions there is only one fix: remove them. Record every change with its date and URLs in
`geo/changes.md`, because recovery is judged against that log.

## Prioritizing

1. **Deceptive items first,** whatever their scale: content that differs by crawler, hidden
   keyword text, instructions aimed at AI models, parasite sections. These match policy examples
   most directly, and their fix is quick.
2. **Then scale:** the largest near-duplicate clusters, doorway patterns and niche list families.
   Order them by URL count times the share of search traffic the pattern gets (*First-party*,
   Performance report filtered by `page=~`), so the fix that removes the most risk per hour comes
   first.
3. **Then trust and hygiene:** fake freshness, schema misuse, missing disclosures.

Within each tier, a pattern that lost traffic inside a spam update window goes first. A noindex or
consolidation stops the exposure in days. An improvement takes longer, so the two can run in
parallel.

## Reporting manual action risk

Write the section for someone who will repeat it to their boss. Keep three things apart:

- **What Google says.** Quote the policy text and link it, *Published*. Example: "Google's
  doorway policy names 'multiple domain names or pages targeted at specific regions or cities that
  funnel users to one page'."
- **What you found.** Give counts and the denominator, with the label. Example: "312 URLs match
  `/locations/{var}/plumbing`; in a sample of 30, 27 share at least 70% of their main text and differ
  only in the city name (*Sampled*, n = 30, 10 Dec 2026)". Extrapolating to the whole pattern is
  *Estimated*.
- **What happened.** Manual actions come only from the Manual Actions report (*First-party*). If you
  couldn't see it, write "Manual Actions report not checked". A traffic drop that started inside an
  update window and is concentrated on the flagged pattern is "consistent with" that update. It's
  never "caused by" it. Core and spam updates came close together in late 2026: the November core
  update ran for about 14 days from 10 Nov, the December spam update ran 8 to 9 Dec and the December
  core update was announced but not yet released on 10 Dec.

Then give a risk level per finding, using these words and no stronger ones:

- **Matches a policy example:** the finding fits a named example closely and at scale.
- **Close to a policy example:** it fits in part or at a small scale, or needs intent you can't see.
- **Hygiene:** no policy is at stake, but fixing it removes doubt.

Don't write "you will be penalized", "Google has flagged you", "this violates Google's policies",
"prohibited" or "textbook spam" without a manual action to point to. Write that a finding "matches
the pattern Google's scaled content abuse policy describes" (or the policy at issue), quote the
policy sentence it matches with the page's URL and say what would take it out of the pattern. The
policies turn on purpose and value: AI-generated and templated pages are allowed when they help
readers. The same care applies to studies you cite: "correlates with", not "engines prefer". Don't promise recovery or a date for it. Google's documentation
says recovery after a spam update can take months, and that ranking lost to discounted links doesn't
return. If there is a manual action, the path is the fix on every affected page and a
reconsideration request in Search Console describing the problem, what changed and the result.

## Sources

Checked 10 Dec 2026.

- Google Search Status Dashboard, ranking incidents:
  <https://status.search.google.com/products/rGHU1u87FJnkP6W2GwMi/history>. December 2026 spam
  update: <https://status.search.google.com/incidents/heo3hA3QQ3rnMjqxFW5z>. September:
  <https://status.search.google.com/incidents/XhUDXP7A67iHCD2kmbVu>. August:
  <https://status.search.google.com/incidents/LEubPCm2octf2uMqCFKE>. June:
  <https://status.search.google.com/incidents/YUX1peHev5a4fkxLDiUQ>. March:
  <https://status.search.google.com/incidents/VbnSXAH4SmEcxPtx4YSD>. December 2026 core update
  (preannounced 24 Nov): <https://status.search.google.com/incidents/AXrqxXXdtSjj3672ux7X>
- "Spam policies for Google web search" (last updated 23 Nov 2026):
  <https://developers.google.com/search/docs/essentials/spam-policies>. Earlier versions compared on
  archive.org: 13 Apr 2026 (`web.archive.org/web/20260514053353/...`), 15 May 2026
  (`20260516132214`), 28 Aug 2026 (`20260908140646`)
- "Google Search spam updates and your site" (last updated 1 Dec 2026):
  <https://developers.google.com/search/docs/appearance/spam-updates>
- "Optimizing your website for generative AI features on Google Search" (last updated 2 Dec 2026):
  <https://developers.google.com/search/docs/fundamentals/ai-optimization-guide>; announced in "A
  new resource for optimizing for generative AI in Google Search", 15 May 2026:
  <https://developers.google.com/search/blog/2026/05/a-new-resource-for-optimizing>
- Search Central documentation updates (changelog): <https://developers.google.com/search/updates>
- "Update to the Site Reputation Policy", 28 Aug 2026:
  <https://developers.google.com/search/blog/2026/08/update-site-reputation-policy>
- 'Introducing a new spam policy for "back button hijacking"', 13 Apr 2026:
  <https://developers.google.com/search/blog/2026/04/back-button-hijacking>
- "Google Search's guidance about AI-generated content", 8 Feb 2023:
  <https://developers.google.com/search/blog/2023/02/google-search-and-ai-content>
- Manual Actions report help (types, site reputation fixes, reconsideration):
  <https://support.google.com/webmasters/answer/9044175>
- People-first content (date changes as a warning sign):
  <https://developers.google.com/search/docs/fundamentals/creating-helpful-content>
- Structured data policies and review snippets: see `evidence.md`
- Gizmodo, 15 May 2026, on the spam definition change:
  <https://gizmodo.com/googles-spam-policies-now-apply-to-attempts-to-manipulate-ai-2000759393>
- Search Engine Roundtable (observed, not confirmed): December 2026 spam update started, 8 Dec 2026,
  <https://www.seroundtable.com/google-december-2026-spam-update-42709.html>; done, 9 Dec 2026,
  <https://www.seroundtable.com/google-december-2026-spam-update-done-42721.html>; August update
  impact, 31 Aug 2026, <https://www.seroundtable.com/google-search-spam-team-fighting-41980.html>;
  scaled content remark from Search Central Live Barcelona, 5 Oct 2026,
  <https://www.seroundtable.com/google-search-spam-updates-ai-42226.html>; self-promotional
  listicles, 13 Mar 2026,
  <https://www.seroundtable.com/is-google-algorithm-the-hitting-llm-tactic-of-self-promotional-listicles-41071.html>
- Search Engine Journal on SearchInject, 9 Dec 2026:
  <https://www.searchenginejournal.com/google-search-inject/600766/>; the paper:
  <https://arxiv.org/abs/2611.02643> (no affiliation listed)
