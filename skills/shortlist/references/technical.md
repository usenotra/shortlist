# Technical access

Contents: crawler matrix · robots.txt patterns · firewall and CDN blocks · JavaScript rendering ·
indexing · snippet controls · where each engine gets its pages · the scripts and how to read them ·
verifying access fixes · dead pages AI still cites · llms.txt and schema · Markdown copies ·
product data and shopping · AI agents using the site · moving domains

Check access before any content work. A page that an engine can't fetch can't be cited, and most
engines also need the page to sit in a search index first. These problems are all or nothing, and
nobody notices them until someone looks.

## Crawler matrix

AI crawlers do three different jobs: building a search index, fetching a page live for one user's
request, and collecting training data. Only the first two decide whether a site shows up in
answers. A site that blocks training crawlers stays in AI answers. A site that blocks search
crawlers drops out.

| User agent | Operator | Purpose | Blocking it costs |
| --- | --- | --- | --- |
| `OAI-SearchBot` | OpenAI | Indexes pages for ChatGPT search | Citations in ChatGPT search answers |
| `ChatGPT-User` | OpenAI | Live fetch when a user's request needs a page; robots.txt may not apply | Live, user-triggered reads |
| `GPTBot` | OpenAI | Training data | Use in future OpenAI model training only |
| `Claude-SearchBot` | Anthropic | Indexes pages to improve Claude's search results | Visibility in Claude's search answers |
| `Claude-User` | Anthropic | Live fetch for a Claude user's request | Live, user-triggered reads |
| `ClaudeBot` | Anthropic | Training data | Use in future Claude training only |
| `PerplexityBot` | Perplexity | Indexes pages for Perplexity answers; Perplexity says it isn't used to train foundation models | Citations in Perplexity |
| `Perplexity-User` | Perplexity | Live fetch for a user's request; generally ignores robots.txt | Live, user-triggered reads |
| `Googlebot` | Google | Google Search, *including* AI Overviews and AI Mode | All of Google Search and its AI features |
| `Google-Extended` | Google | A product token with no crawler of its own. It controls Gemini training **and grounding in the Gemini app and Vertex AI** | Gemini training and possibly Gemini app answers. AI Overviews are unaffected |
| `Bingbot` | Microsoft | Bing index, which powers Copilot and feeds other engines | Bing, Copilot and engines that use Bing results |
| `Applebot` / `Applebot-Extended` | Apple | Applebot crawls for Siri and Spotlight. Applebot-Extended never crawls; it only decides whether Applebot's data may train Apple's foundation models | Apple search features (Applebot) or Apple training only (Applebot-Extended). Blocking Applebot-Extended leaves pages in Apple search |
| `Meta-ExternalAgent` | Meta | Meta says it crawls "for use cases such as training AI models or improving products by indexing content directly" | Meta AI training and possibly Meta AI product answers |
| `Amazonbot` | Amazon | "used to improve our products and services", including model training. Amazon's search experiences use separate agents, `Amzn-SearchBot` and `Amzn-User` | Amazon training and product use, not Amazon search answers |
| `DuckAssistBot` | DuckDuckGo | Fetches for DuckAssist answers | DuckDuckGo AI answers |
| `MistralAI-User` | Mistral | Live fetch for Le Chat users | Le Chat answers |
| `CCBot` | Common Crawl | Open crawl that many model trainers use | Inclusion in third-party training sets |
| `Bytespider` | ByteDance | Training and ByteDance products | ByteDance AI surfaces |

Vendors rename crawlers and change what they do, so read each vendor's crawler page before writing
strict rules. Anthropic retired `anthropic-ai` and `Claude-Web`; rules that name them have no effect.

## robots.txt patterns

Three matching rules decide what a crawler may fetch:

1. A crawler follows the group with the most specific user-agent match. If a group names the bot,
   the bot ignores `*` completely. An `Allow: /` under `*` can't undo a `Disallow` in the bot's own
   group.
2. Inside that group, the rule with the longest matching path applies.
3. When an `Allow` and a `Disallow` match with the same length, `Allow` applies.

For most businesses the right default is **maximum AI visibility**:

```
User-agent: *
Allow: /
Disallow: /admin/
Disallow: /cart/

Sitemap: https://www.example.com/sitemap.xml
```

To **opt out of training but stay in AI answers**:

```
User-agent: GPTBot
User-agent: ClaudeBot
User-agent: CCBot
User-agent: Google-Extended
User-agent: Applebot-Extended
Disallow: /

User-agent: *
Allow: /

Sitemap: https://www.example.com/sitemap.xml
```

Before recommending the second file, tell the user that blocking `Google-Extended` also stops
grounding in the Gemini app and Vertex AI. For `OAI-SearchBot`, OpenAI says a robots.txt change takes about 24
hours to apply.

The failures that show up most often:

- a `Disallow: /` under `*` left over from a staging site
- AI-bot blocks added by a CMS or security plugin
- a robots.txt managed by the CDN, with rules prepended that the team never wrote
- robots.txt answering with a 5xx, which Google reads as "don't crawl the site"

## Firewall and CDN blocks

A bot can be allowed in robots.txt and still get a 403 or a challenge page from the CDN or
firewall. Look in three places:

- **Cloudflare:** AI Crawl Control, "Block AI bots", Bot Fight Mode and the managed robots.txt.
  Since mid-2025 Cloudflare blocks AI crawlers by default on new zones.
- **Other WAFs** (Akamai, Fastly, AWS WAF, Vercel firewall, Sucuri, Wordfence): bot management rules
  and rate limits that catch crawlers.
- **Server logs:** the confirmation is a real AI crawler receiving 403s, or one that never shows up
  at all. Check the requesting IPs against the ranges each vendor publishes.

User agents alone mislabel traffic in both directions. On usenotra.com 10.5% of AI-related requests
over 90 days, and 59% of homepage requests, came from clients tied to no AI company (curl, HTTP
libraries, unclear user agents), and 48 of the 141 latest unnamed clients that asked for Markdown
used ordinary browser user agents (L8 in `evidence.md`, "Notra data", *First-party*). So a firewall
rule keyed on user agents can block people or let fake bots in, and content keyed on user agents can
reach people it wasn't meant for.

## JavaScript rendering

Googlebot runs JavaScript. Most AI crawlers do not: OpenAI's, Anthropic's and Perplexity's crawlers
read the raw HTML only. When the main content, product facts or prices appear only after
client-side rendering, these crawlers get an empty shell.

To check a page, fetch its raw HTML (`curl -s URL`) and search the output for a sentence you can
see in the browser. To fix it, render key pages on the server or generate them statically, and put
essential facts in the HTML itself. Tabs that load on click, accordions that fetch on open and
images of text all hide content from these crawlers.

## Indexing

- **Google:** use URL Inspection and the sitemap report in Search Console, plus the generative AI
  performance report to see which pages appear in AI features. Fix stray `noindex` tags, wrong
  canonicals and soft 404s.
- **Bing:** verify the site in Bing Webmaster Tools and submit sitemaps. The Bing index feeds Copilot
  and is one of ChatGPT's search sources. Its AI Performance report lists Copilot citations and
  grounding queries.
- **IndexNow:** a ping that tells search engines a URL is new or changed. It has seven participants
  (Bing, Yandex, Seznam, Naver, Yep, Internet Archive and Amazonbot), and Google is not one. One
  submission to any participant reaches all of them, a request can carry up to 10,000 URLs and the
  site proves ownership with a key file at `/<key>.txt`. It speeds discovery and doesn't rank a page
  or guarantee indexing. It can help Copilot, and possibly ChatGPT, see a changed page sooner, and
  does nothing for AI Overviews or Gemini. Submit new and changed URLs only, and keep the sitemap
  (R1 in `evidence.md`, <https://www.usenotra.com/blog/what-is-indexnow>).
- **Sitemaps:** give `lastmod` an accurate date for pages that really changed. Engines ignore
  `changefreq` and `priority`.
- To spot-check a key page, search each engine for an exact sentence from it.

## Snippet controls

- **Google:** `nosnippet`, `max-snippet` and `data-nosnippet` limit what AI Overviews and AI Mode can
  show, just as they limit normal snippets. One stray `nosnippet` takes a page out of AI features
  without any warning. The **Search generative AI** control in Search Console settings keeps a whole
  site out of generative AI features on Google Search and Discover, such as AI Overviews and AI Mode.
  Google says it "doesn't affect generative AI model training, and it isn't used as a ranking or
  inclusion signal for other parts of Google Search" ("Control how your content is used for
  generative AI at Google", `evidence.md`). A page can appear in those features only if it is
  indexed, eligible for a snippet and on a site that hasn't opted out.
- **Bing:** Bing's post "Announcing new options for webmasters to control usage of their content
  in Bing Chat" (22 Sep 2023, written before Bing Chat became Copilot) says that with `NOCACHE` "We
  will only display URL/Snippet/Title in the answer", that content tagged `NOARCHIVE` "will not be
  included in Bing Chat answers" and that a page with both is treated as `NOCACHE`
  (<https://blogs.bing.com/webmaster/2023/9/Announcing-new-options-for-webmasters-to-control-usage-of-their-content-in-Bing-Chat/>).
- Check the `<meta name="robots">` tag and the `X-Robots-Tag` header. Either one can carry these
  directives.

## Where each engine gets its pages

This table explains per-engine gaps found in step 4. Confirm each explanation with the brand's own
cited-source data. Global citation-share statistics change with every product update, so don't
build on them.

| Engine | Retrieval | What to check |
| --- | --- | --- |
| Google AI Overviews, AI Mode | Google's regular index. Google's "Attribution and factuality in Search generative AI features" (24 Nov 2026) says links come from that index after query fan-out, grounding and corroboration against web results, data feeds and the Knowledge Graph. More and more citations come from pages that rank for fan-out sub-queries rather than for the original query | Googlebot access, indexing, snippet eligibility, ranking for fan-out queries, snippet controls. IndexNow doesn't reach Google |
| ChatGPT search | OpenAI's own index (OAI-SearchBot), third-party search results (Bing, and reportedly others) and live fetches | `OAI-SearchBot` allowed, Bing indexing (IndexNow may help it see changes sooner), raw HTML content |
| Copilot | Bing index | Bing Webmaster Tools, IndexNow (speeds discovery of changed pages), `NOCACHE`/`NOARCHIVE` |
| Perplexity | Its own index (PerplexityBot) and live fetches | `PerplexityBot` allowed, raw HTML content |
| Claude | Claude-SearchBot, a third-party search provider and live fetches | `Claude-SearchBot` and `Claude-User` allowed |
| Gemini app | Google Search grounding | Google indexing; `Google-Extended` not blocked |

## The scripts

Run them yourself. If you can't run code, make the same checks by hand with `curl`.

| Script | What it checks |
| --- | --- |
| `scripts/check_robots.py <domain> [--fetch] [--robots-file draft.txt]` | robots.txt for 104 agents (the 87 AI agents in Notra's registry, `@usenotra/sdk` 2.0.1 export of 10 Dec 2026, plus 17 search bots, control tokens and other AI bots), grouped by what blocking costs; Content-Signal lines; robots.txt status; sitemaps; optional CDN fetch test. `--robots-file` tests a draft before shipping |
| `scripts/check_ai_access.py URL [URL ...]` | per page: robots per crawler, fetch status per crawler vs a browser, noindex/nosnippet (meta and header), words in raw HTML |
| `scripts/site_check.py <domain> --crawl 40 --out geo/site-check.json` | JS-only pages, prices as text, schema types, canonicals, llms.txt, sitemap dates, then a crawl of up to N sitemap pages for errors, noindex, canonical problems and empty pages |
| `scripts/brand_image_audit.py <url> --brand X` | the brand's image footprint (`references/brand-image.md`) |

With Notra you also have first-party evidence. `get_geo_traffic_overview` and
`list_geo_traffic_pages` show which crawlers and assistants really fetch which pages; a bot that
robots.txt allows but that never appears there may be stopped by the CDN. `get_geo_agent_readiness`
returns the agent readiness checks. The pages that assistants fetch live (`assistant-browse`) are
the pages AI answers from today.

### Reading check_ai_access.py

- **robots:** `allowed` or `blocked` per crawler token. Matching follows RFC 9309: the most specific
  user-agent group, then the longest matching path, with `*` and `$` wildcards.
- **fetch:** the HTTP status the page returns to each crawler's user agent, next to the status for a
  browser. If a crawler gets a 403, a 429 or a challenge page while the browser doesn't, the cause is
  either a firewall rule or bot verification turning away a spoofed user agent. Cloudflare and others
  check that a request calling itself "GPTBot" really comes from OpenAI's IP ranges. Confirm in the
  CDN settings or logs before you call it a block.
- **noindex / nosnippet:** read from the meta robots tag and from the `X-Robots-Tag` header.
- **raw HTML text:** how many words of visible text the page has before any JavaScript runs. A very
  low count next to a heavy script payload means the page most likely renders on the client.

## Verifying access fixes

Every fix in an access audit comes with a verify step: the command or tool to run after it ships
and what a pass looks like. A fix with no verify step isn't finished.

| Fix | Verify with | Pass |
| --- | --- | --- |
| robots.txt change | `scripts/check_robots.py <domain> --robots-file draft.txt` before shipping, then `scripts/check_robots.py <domain>` on the live file | every search and assistant bot you meant to allow shows `allowed`; every path you meant to close shows `blocked` for every bot |
| CDN or WAF rule | `scripts/check_robots.py <domain> --fetch`, or `check_ai_access.py URL` | each crawler gets the same 200 as the browser, no 403, 429 or challenge page; with Notra, the bot appears in `get_geo_traffic_overview` within a few days |
| Server rendering | `curl -s URL \| grep -c "<sentence from the page>"` | count above 0; `check_ai_access.py` shows a raw HTML word count close to what the browser shows |
| Stray `noindex` / `nosnippet` | `check_ai_access.py URL` and `curl -sI URL \| grep -i x-robots-tag` | no `noindex` or `nosnippet` in the meta tag or header; Search Console URL Inspection says indexing is allowed; the **Search generative AI** control in Search Console settings isn't opting the site out |
| Dead cited URL redirected | `curl -sI <old url>` | a single 301 to a live page that returns 200 |
| Sitemap or IndexNow | Search Console sitemap report, Bing Webmaster Tools | sitemap read without errors; changed URLs show the new `lastmod` |

### The group-override check

A bot follows only the most specific group that names it. When robots.txt has a group such as:

```
User-agent: Googlebot
Allow: /
```

Googlebot ignores the `*` group completely, so the `Disallow: /app/`, `/api/` or `/search` lines
written for everyone no longer apply to it. Check every named group against the `*` group in both
directions:

- **Accidental block:** a named group disallows something the `*` group allows, for example an old
  `User-agent: OAI-SearchBot` group with `Disallow: /` that keeps a search bot out.
- **Accidental exposure:** a named group with `Allow: /` drops the `*` disallows, so private or
  low-value paths (/app/, /api/, /search, /cart/) become open to that bot.

To fix it, repeat the shared disallows inside each named group, then verify with
`scripts/check_robots.py <domain>`: the shared paths show `blocked` for the named bot as well as
for `*`.

## Dead pages AI still cites

List every cited URL on the brand's own domain. With Notra these are the owned rows in
`list_cited_source_scores` with `urlLimit`; in manual mode they are in `results.json`. Check the
status of each one (`curl -sI <url>`) and redirect every 404 to the closest live page. Notra's
readiness checks also flag cited pages that are dead.

## llms.txt and schema

- **llms.txt** is optional. Jeremy Howard proposed it in 2024 (llmstxt.org) as a community idea,
  and it has not become a ratified standard, unlike robots.txt (RFC 9309; see `markdown.md`,
  "llms.txt is a proposal, robots.txt is a standard"). Google says Google Search doesn't use it. Notra's data
  shows AI bots rarely request it (0.3% of requests to usenotra.com) and engines almost never cite it
  (0.074% of 416,195 citations), with agents acting for a person and coding agents as its main
  readers. The numbers and what they don't show are in `markdown.md`. Ship it on developer docs,
  don't sell it as an AEO lever and leave it until access and indexing are clean.
- **Schema markup:** keep `Organization`, `Product`, `Article`, `BreadcrumbList` and similar markup
  valid. It earns rich results and ties the brand's entity together through `sameAs` links to
  official profiles. It does not earn AI citations, so don't promise that. Google says no special
  markup is needed, and live AI fetchers read the visible content. Every fact that matters has to be
  in visible text. Google's structured data policies also require markup to describe only content
  readers can see on the page, and that includes any FAQPage markup you keep. Google Search stopped
  showing FAQ rich results on 7 May 2026, so existing FAQPage markup does no harm there and earns
  nothing.

## Markdown copies

Serving a Markdown copy of a page (a twin) to agents that ask for it, the headers it needs and where
cloaking starts are covered in `markdown.md`, with `scripts/check_markdown.py` to verify it. The
short rule: same facts as the visible HTML, generated from the page, the HTML page named as
canonical. The facts engines need must still be in the server-rendered HTML, because chat-answer
fetchers open the HTML URL.

## Product data and shopping

Product data is the exception to the doubts about schema. For stores, Google's shopping experiences
(those in AI Mode included) read `Product` structured data and Merchant Center feeds, and Google says
supplying both gives the widest eligibility. Price, availability, currency and variants must match
across the feed, the markup and the visible page. A mismatch is the most common reason product data
is ignored or disapproved. Other engines read the visible product page, so the same facts must also
be in the HTML text. Google merchant listings need markup with at least `name`, `image` and an
`Offer` that has a `price` above zero and a `priceCurrency`.

ChatGPT picks its product results itself; merchants can't buy them. OpenAI says they are not ads
(ads carry a separate label). The merchant list comes from product metadata that third-party
providers supply or that merchants send through OpenAI's product feed program, and Shopify stores
take part through Shopify Catalog. No engine guarantees placement. Promise eligibility rather than
inclusion, and read each engine's current merchant documentation before recommending a program.

## AI agents using the site

Agents that browse on a user's behalf (to book a demo, compare plans or check out) see a page
through screenshots, the raw HTML or DOM and the accessibility tree, in varying mixes. Whatever
helps assistive technology helps them too:

- Use real `<button>`, `<a>`, `<label>` and form elements rather than clickable `<div>`s and
  unlabeled inputs.
- Avoid overlays, cookie walls and invisible layers that catch clicks, and avoid layout shifts that
  move targets after the page loads.
- Put key facts (prices, plans, availability) in text and not only in images or a canvas.

To test, inspect the accessibility tree in the browser's dev tools, run an automated accessibility
audit and complete the flow with the keyboard alone. If you have a browsing agent, ask it to do the
task.

## Moving domains

After a rebrand or a domain move, engines lose much of what they knew about the site. Send every old
URL to its new equivalent with a permanent server-side redirect (301 or 308); don't send everything
to the homepage. Update internal links, canonicals, sitemaps and structured data to the new URLs,
file the move with Search Console's Change of Address tool and keep the redirects for at least a
year. Search and AI visibility will swing for weeks while engines recrawl. Once that settles, track
down the old description wherever it still appears (`off-site.md`, "Consistent positioning").
