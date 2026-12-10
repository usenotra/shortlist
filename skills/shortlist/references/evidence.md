# Evidence

Last reviewed: 2026-12-10. The dated facts behind the skill live here, which keeps `SKILL.md` short.
Name the source and date whenever you quote a figure to a user. If a finding is more than about a
year old, check whether newer work has replaced it before you rely on it.

Credibility levels: **High** is peer-reviewed work or a large study with a transparent method.
**Medium** is a large dataset from a vendor or the industry, usually correlational and sometimes
self-interested. **Low** is a small sample or a method nobody can inspect.

## What has the most support

| Finding | Source | Credibility |
| --- | --- | --- |
| Being retrieved matters more than how a page is written. On current models most content-rewriting methods moved citation rank by close to nothing or made it worse; only 3 of 54 cases were significant gains. Moving a document to the top of the retrieved list improved its rank by about 2 to 3 positions | C-SEO Bench, Puerto et al., NeurIPS 2025 Datasets & Benchmarks: <https://arxiv.org/abs/2506.11097> | High |
| A review of 45 GEO studies from Nov 2023 to Jul 2026 found no technique with a stable causal effect on discoverability that held over time and across platforms. Topical relevance and position in the context were the factors that held up | Critical survey, arXiv, Jul 2026: <https://arxiv.org/abs/2607.14035> | Medium-High |
| AI engines lean on earned third-party sources much more than Google does. In one consumer-electronics test about 92% of ChatGPT's sources were earned and none were brand-owned, while Google's results were roughly 52% earned. The engines also favored big brands | Chen et al., University of Toronto, Sep 2025: <https://arxiv.org/abs/2509.08919> | Medium-High (preprint) |
| Across 75K brands, branded web mentions correlated 0.664 with brand visibility in AI Overviews and backlinks only 0.218. A later analysis put the correlation for YouTube mentions at about 0.74 across AI Overviews, AI Mode and ChatGPT | Ahrefs, May 2025: <https://ahrefs.com/blog/ai-overview-brand-correlation/>; Ahrefs, Dec 2025: <https://ahrefs.com/blog/ai-brand-visibility-correlations> | Medium (correlational; Ahrefs calls the effects moderate to weak) |
| ChatGPT is more likely to cite a page whose title matches the prompt, and most likely when the title matches the best-fitting fan-out sub-query | Ahrefs, 1.4M ChatGPT prompts, Apr 2026: <https://ahrefs.com/blog/why-chatgpt-cites-pages/> | Medium-High |
| About 44% of the sentences ChatGPT cited came from the first 30% of the page | Kevin Indig, 18K verified citations, 2026: <https://searchengineland.com/chatgpt-citations-content-study-469483> | Medium |
| Only 38% of AI Overview citations ranked in the top 10 for the same query, down from 76%; query fan-out is part of the explanation. Among standalone assistants about 12% of cited URLs rank in Google's top 10 (28.6% for Perplexity) | Ahrefs via SEJ, Mar 2026: <https://www.searchenginejournal.com/google-ai-overview-citations-from-top-ranking-pages-drop-sharply/568637/>; Ahrefs, Aug 2025: <https://ahrefs.com/blog/ai-search-overlap/> | Medium-High |
| For the same queries AI Mode and AI Overviews shared only 13.7% of their cited URLs, yet their answers were semantically similar 86% of the time | Ahrefs via SEJ, 2025: <https://www.searchenginejournal.com/google-ai-mode-ai-overviews-cite-different-urls-per-ahrefs-report/563364/> | Medium-High |
| Pages cited by AI are on average about 26% fresher than Google's organic results, with ChatGPT showing the strongest correlation. AI Overview citations showed no freshness skew. In lab tests LLM rerankers pushed passages up sharply when newer dates were injected into them | Ahrefs, 17M citations, 2025: <https://ahrefs.com/blog/do-ai-assistants-prefer-to-cite-fresh-content>; Fang et al., Sep 2025: <https://arxiv.org/abs/2509.11353> | Medium / High (lab) |
| In 69% of cases (224 of 323) where an AI Overview cited a brand's own "best X" listicle, the Overview did not recommend that brand | Lily Ray, 100 B2B queries sampled, 80 of which showed an AI Overview, Jun 2026: <https://searchengineland.com/google-ai-overviews-cite-self-serving-listicles-recommend-competitors-480573> | Medium-Low |
| Of more than 220 sites publicly named as customers of AI content platforms, 54% lost at least 30% of their peak organic traffic and 22% lost at least 75%, usually within a year of the peak. Eight templates recur on the declining sites (comparisons, glossaries, listicles, location pages, FAQ farms and others); the study does not say which of them caused the losses, so never write that losses were "mostly" on one type | Lily Ray, "It works until it doesn't", 13 May 2026 (Ahrefs estimates, checked against Sistrix; sites and subfolders): <https://lilyraynyc.substack.com/p/it-works-until-it-doesnt-ai-content-risks> | Medium-Low (third-party estimates, correlational) |

## Practitioner datasets

The people who collected these numbers also reported them. Use them to explain a result or to pick
where to look first. Never present them as the user's own numbers, and always say where they come
from. Where Notra's own data covers the same question, it replaces the third-party sample (see
"Notra data" below).

| Finding | Source | Credibility |
| --- | --- | --- |
| Prompts in buyer words behave differently from prompts in category words. One brand appeared in 24 of 60 category-words answers but in only 1 of 360 buyer-words answers. Another appeared in 0 of 360 buyer-words answers, and 228 of those named no vendor at all | Published practitioner audits (29,025 answers across 40 audits), 2026 | Medium-Low |
| Three Claude answers cited a competitor's own post that still called an already shipped feature "coming soon". In another audit one competitor's comparison page was the source of a wrong price and an outdated description in 8 of 24 branded answers | Published practitioner test audits, Nov 2026 | Low (single audits) |
| For a brand with a weak image footprint, ChatGPT on iOS took the brand image tile from a third-party page in almost every run: 9 runs gave 7 different images and none came from the brand's site, even when the prompt named the domain. The favicon, the apple-touch-icon and the schema logo were never used | Notra internal test, Dec 2026, not published (`references/brand-image.md`) | *Sampled (n = 9, one engine, unpublished)*; the fixes are a hypothesis |

## Notra data

Notra's own published measurements of AI answers, citations and AI bot traffic. Other references
cite these rows by id ("D3", "L4"). Quote a row with its label, n and date. They describe Notra's
panels and Notra's own site: use them to explain a pattern or to pick where to look first, never as
the user's numbers.

Datasets:

| Id | Dataset | Window | Public URL |
| --- | --- | --- | --- |
| D | State of AI Search: 20 buyer prompts per software category (AI visibility tools, app hosting, auth, changelog, email API, Postgres), 15 tracked brands each, asked to ChatGPT, Claude, Gemini, Perplexity and Google AI Overview. Chat engines 10 times per prompt (200 answers per engine per category), AI Overview once per prompt where Google showed one. November: ChatGPT, Gemini and Google read from the US consumer apps, Claude and Perplexity through their APIs with web search. October: every engine through its API, so the two months are not like-for-like | Oct 2026 (collected 7 to 8 Oct), Nov 2026 (collected 3 Nov) | <https://www.usenotra.com/state-of-ai-search> (CSV: append `/data.csv` to a report URL) |
| C | Markdown and llms.txt citations: every citation in answers to prompts Notra customers track. 65,318 answers, 416,195 citations, 29 engines | 4 Nov to 3 Dec 2026 | <https://www.usenotra.com/data/markdown-and-llms-txt-citations> |
| L | usenotra.com AI bot logs, named by user agent without IP verification. The site sends its Markdown copy to several AI user agents unasked, so the counts below are what bots asked for | 27 Aug to 24 Nov 2026 | <https://www.usenotra.com/blog/who-reads-llms-txt>, <https://www.usenotra.com/blog/which-ai-bots-ask-for-markdown>, <https://www.usenotra.com/blog/cloaking-for-ai-crawlers>, <https://www.usenotra.com/blog/geo-vs-seo-what-the-data-shows> |
| T | State of AI Traffic: AI crawls and referrals across the sites that measure AI traffic with Notra, aggregated and anonymized. Rolling, so quote the snapshot date | snapshot 9 Dec 2026 | <https://www.usenotra.com/data> |

Answers (State of AI Search):

| Id | Finding | n / window | Label |
| --- | --- | --- | --- |
| D2 | Named is not cited. The 90 tracked brands were named in 28.0% of answers on average and had their own site cited in 7.7%. Neon was named in 82% and neon.com cited in 21%. The two rates correlate at 0.60. October, through the APIs: 29.9% named, 10.7% cited. <https://www.usenotra.com/blog/where-ai-answers-get-their-sources> | 4,912 answers, 6 categories, Nov 2026 | Measured |
| D3 | Engines draw from different pools. AI Overviews cited YouTube in 44% to 70% of answers and Reddit in 35% to 63% in every category where those domains made the top ten (five of six each). The ChatGPT consumer app cited them in 0% of this sample (D3b shows the API cited Reddit in October, and other studies find ChatGPT citing Reddit), so say "in Notra's November sample of ChatGPT app answers", never "ChatGPT doesn't cite Reddit". Claude cited Reddit in 3% to 16%. ChatGPT leaned on vendor pages, vendor blogs and GitHub. Same URL as D2 | 4,912 answers, AI Overview n = 18 to 20 per category, Nov 2026 | Measured |
| D3b | Through the API in October, ChatGPT cited Reddit in 1% to 44% of answers depending on category. In the November consumer app it cited none. Surface and month both changed, so this shows that API and app answers differ, not why | report CSVs, Oct and Nov 2026 | Measured (recomputed) |
| D4 | Sources per answer, range across six categories: ChatGPT app 3.3 to 4.4, Gemini 5.3 to 7.4, Claude 6.1 to 8.6, AI Overviews 6.1 to 8.5, Perplexity 10.0 to 10.9. Same URL as D2 | 200 answers per chat engine per category, Nov 2026 | Measured |
| D4b | ChatGPT through the API cited 13.7 to 17.5 sources per answer in October, against 3.3 to 4.4 in the consumer app in November | 200 answers per category | Measured (recomputed) |
| D5 | The five engines agreed on which brand to name first for 10% to 40% of prompts, depending on category | 20 prompts per category, Nov 2026, category reports | Measured |
| D6 | Claude had the highest mention rate of the four chat engines for 67 of the 90 tracked brands and Perplexity the lowest for 50. Average mention rate: Claude 39.7%, Gemini 30.4%, ChatGPT 26.7%, AI Overview 26.2%, Perplexity 17.8% | 90 brands × 5 engines, Nov 2026, report CSVs | Measured (recomputed) |
| D6b | One brand can sit 50 points or more apart between engines: Fly.io, Claude 80% vs AI Overview 28%; SendGrid, Claude 89% vs Perplexity 33% | per brand, Nov 2026, report pages "By assistant" | Measured |
| D7 | Google showed an AI Overview for 112 of 120 prompts (18 to 20 of 20 per category). At n = 20 the margin on a 50% rate is about ±22 points, against about ±7 for a chat engine's 200 answers | 120 prompts, US desktop, Nov 2026 | Measured |
| D8 | Named first is a separate signal. Auth: Auth0 named in 68%, first in 11%; WorkOS named in 50%, first in 15%. App hosting: Railway named in 67%, first in 8% (<https://www.usenotra.com/state-of-ai-search/auth/2026-11>, <https://www.usenotra.com/state-of-ai-search/app-hosting/2026-11>) | per brand, Nov 2026 | Measured |
| D9 | Vendor roundups get cited widely. In email APIs the most cited page on four of the top ten domains was a vendor's "best email API" roundup, and a vendor that wasn't one of the 15 tracked brands was the most cited domain at 21% of answers (45% on Perplexity). Same URL as D2 | 818 answers, Nov 2026 | Measured |
| D10 | The top owned page can be a buyer's guide. Clerk had the highest own-site citation rate (36%), and its most cited page was "How to Evaluate Authentication Providers", cited 70 times (<https://www.usenotra.com/state-of-ai-search/auth/2026-11>) | 819 answers, Nov 2026 | Measured |
| D11 | Eight engines named PostHog in 8 of 8 answers for "best product analytics" and in 4 of 8 for session replay (<https://www.usenotra.com/playbooks/developer-tools/posthog>) | 8 answers per prompt, one run, 2026 | Sampled (n = 8) |

Citations of Markdown and llms.txt:

| Id | Finding | n / window | Label |
| --- | --- | --- | --- |
| C1 | 98.65% of citations pointed to normal web pages, 1.26% to Markdown files (5,247) and 0.074% to llms.txt files (308) | 416,195 citations, 29 engines, 4 Nov to 3 Dec 2026 | Measured |
| C5 | Coding agents (Codex, Claude Code, OpenCode) cited llms.txt in 0.37% of their citations and Markdown in 2.08%. About half of all llms.txt citations came from coding agents and 43% from Grok. Outside those two, llms.txt got 19 of 273,641 citations (0.007%) | same | Measured (recomputed) |
| C6 | Google's engines (AI Overview, AI Mode, Gemini) cited a Markdown file 24 times and llms.txt once in 86,766 citations (<https://www.usenotra.com/blog/how-google-picks-links-in-ai-overviews-and-ai-mode>) | same | Measured |

These counts don't show whether publishing either file leads to more citations, or whose `.md` files
were cited.

AI bots on usenotra.com:

| Id | Finding | n / window | Label |
| --- | --- | --- | --- |
| L1 | 860 of 291,830 AI-related requests (AI bots plus the 10.5% of clients tied to no AI company, L8) went to `/llms.txt` (0.3%). GPTBot asked once in 874 requests, ClaudeBot 3 times in 1,801, PerplexityBot once in 1,969 | 90 days to 24 Nov 2026 | First-party |
| L3 | Most OpenAI and Anthropic llms.txt requests came from agents acting for a person: 13 of OpenAI's 16 from ChatGPT-User. Meta-ExternalAgent's 179 came from a crawler that fetched everything (190,504 requests over 1,112 URLs) | same | First-party |
| L4 | Share of each bot's requests that asked for Markdown: Claude Code 98.5% (131 of 133), GPTBot 30.7%, ClaudeBot 18.3%, ChatGPT-User 3.4% (18 of 537, 8 of them llms.txt), Claude-User 1 of 44, Perplexity-User 0 of 10 | 11 to 24 Nov 2026 | First-party |
| L5 | Bots fetching for a live answer open the URL a person would open. `/pricing` vs `/pricing.md`: ChatGPT-User 172 vs 0, Claude Code 161 vs 2, Claude-User 33 vs 0 | 90 days to 24 Nov 2026 | First-party |
| L6 | Bots read far more than they send. 261,117 requests from known AI bots, 8,034 of them live fetches for an answer, and 14 visitors sent by AI assistants. Google Search sent 674 clicks over nearly the same window. Meta-ExternalAgent alone made 190,504 of the requests | 90 days to 24 Nov 2026 | First-party |
| L8 | User agents can't separate bots from people. 10.5% of requests came from clients tied to no AI company, 59% on the homepage (9,284 of 15,721). Of the 141 latest unnamed clients that asked for Markdown, 48 used ordinary browser user agents | 90 days to 24 Nov 2026 | First-party |

Across sites measured with Notra:

| Id | Finding | n / window | Label |
| --- | --- | --- | --- |
| T1 | 2,778 AI crawls for every visitor an AI assistant sent. 34.3% of crawls collect training data, 47.0% build a search index and 18.8% fetch a page for a live answer. 25.8% asked for Markdown | crawls 3 to 9 Dec, referrals 28 days, snapshot 9 Dec 2026 | First-party (aggregated) |
| T2 | Crawls per referral: Perplexity 759:1, OpenAI 714:1, Anthropic 404:1. Two weeks earlier: OpenAI 3,286:1, Anthropic 961:1, Perplexity 296:1. The ratios swing several-fold between snapshots, so use them for scale only | 28 days, snapshots 9 Dec and 24 Nov 2026 | First-party (aggregated) |
| T3 | Share of the sites each bot visited where it fetched `/llms.txt`: Claude Code 46%, GPTBot 21%, ChatGPT-User 20%, PerplexityBot 20%, ClaudeBot 14% (`llmsTxtReach` in <https://www.usenotra.com/data/index.json>) | 28 days, snapshot 9 Dec 2026 | First-party (aggregated) |
| T4 | Share of each bot's crawls that asked for Markdown: Exa 72.0%, Parallel 69.3%, Claude Code 50.9%, GPTBot 6.3%, OAI-SearchBot 0.81%, ClaudeBot 0.50%. ChatGPT-User 0.93% in the week of 17 to 23 Nov | 3 to 9 Dec 2026 | First-party (aggregated) |

The aggregate is not a random sample of the web: sites hosted on Notra Sites serve Markdown and
llms.txt by default, so sites without them will see lower Markdown shares. It counts requests and
referrals, never citations, and leaves out Google's AI features, which run on Googlebot.

Reference facts from Notra posts (not Notra measurements):

| Id | Finding | Date | Label |
| --- | --- | --- | --- |
| R1 | IndexNow has seven participants (Bing, Yandex, Seznam, Naver, Yep, Internet Archive, Amazonbot), not Google. One submission reaches all of them, up to 10,000 URLs per request. It speeds discovery and doesn't rank or guarantee indexing (<https://www.usenotra.com/blog/what-is-indexnow>) | Dec 2026 | Published (protocol and vendor docs) |
| R2 | Summary of Google's "Attribution and factuality in Search generative AI features" (24 Nov 2026): AI Overviews and AI Mode link pages from the regular index after fan-out, grounding and corroboration (<https://www.usenotra.com/blog/how-google-picks-links-in-ai-overviews-and-ai-mode>). The fan-out content warning is in a different Google page, the AI optimization guide; quote both from "Platform documentation" below | Dec 2026 | Published (Google) |

## Volatility and measurement

| Finding | Source | Credibility |
| --- | --- | --- |
| The same list of brands came back in fewer than 1 in 100 runs, and the same list in the same order in about 1 in 1,000. The top brands still showed up in 55% to 77% of runs | SparkToro/Gumshoe, 2,961 runs, Jan 2026: <https://sparktoro.com/blog/new-research-ais-are-highly-inconsistent-when-recommending-brands-or-products-marketers-should-take-care-when-tracking-ai-visibility/> | Medium |
| AI Overview content differed between consecutive checks 70% of the time, and each regeneration brought 45.5% new cited URLs. The meaning stayed stable at 0.95 similarity | Ahrefs, 43K keywords, Nov 2025: <https://ahrefs.com/blog/ai-overview-change> | Medium-High |
| Running each prompt about 5, 10 or 15 times gives exploratory, confirmatory or rigorous reliability respectively | "Dice Roll Method", ~190K observations, Sep 2026: <https://arxiv.org/abs/2609.04047> | Medium (preprint) |
| Measure visibility as a distribution over runs, prompts and time rather than as a single snapshot | Schulte et al., Apr 2026: <https://arxiv.org/abs/2604.07585> | Medium (preprint) |

## Platform documentation

Each entry gives the page title as Google or the vendor shows it, its URL and, where the page shows
one, its date. All were checked against the live page on 10 Dec 2026. Quote the sentence in quotation
marks with the URL rather than paraphrasing a policy. If a page shows no date, don't give one.

Google Search Central:

- "Spam policies for Google web search", last updated 23 Nov 2026:
  <https://developers.google.com/search/docs/essentials/spam-policies>. Opening sentence: "In the
  context of Google Search, spam refers to techniques used to deceive users or manipulate our Search
  systems into featuring content prominently, such as attempting to manipulate Search systems into
  ranking content highly or attempting to manipulate generative AI responses in Google Search."
  Scaled content abuse: "Scaled content abuse is when many pages are generated for the primary
  purpose of manipulating search rankings and not helping users. This abusive practice is typically
  focused on creating large amounts of unoriginal content that provides little to no value to users,
  no matter how it's created." First example: "Using generative AI tools or other similar tools to
  generate many pages without adding value for users". Link spam includes "links with optimized
  anchor text in articles, guest posts, or press releases distributed on other sites". Policy
  circumvention includes "Using existing or creating new subdomains, subdirectories, or sites with
  the intention of continuing to violate our policies". The generative AI wording was added on 15
  May 2026 (documentation updates, "Clarifying that spam policies apply to generative AI responses
  in Google Search").
- "Optimizing your website for generative AI features on Google Search" (the AI optimization
  guide), published 15 May 2026, last updated 2 Dec 2026:
  <https://developers.google.com/search/docs/fundamentals/ai-optimization-guide>. "You don't need
  to create new machine readable files, AI text files, markup, or Markdown to appear in Google
  Search (including its generative AI capabilities), as Google Search itself doesn't use them."
  "There's no requirement to break your content into tiny pieces for AI to better understand it."
  "Structured data isn't required for generative AI search, and there's no special schema.org markup
  you need to add." On fan-out content: creating separate content for every variation of a query
  "primarily to manipulate rankings or generative AI responses in Google Search violates Google's
  scaled content abuse spam policy." On mentions: 'seeking inauthentic "mentions" across the web
  isn't as helpful as it might seem.' Eligibility: a page must be indexed and eligible to be shown
  with a snippet, and the site must be included in Search generative AI features in Search Console.
  The older "AI features and your website" page (search/docs/appearance/ai-features) was removed on
  2 Dec 2026 and redirects here.
- "Attribution and factuality in Search generative AI features", published 24 Nov 2026:
  <https://developers.google.com/search/docs/fundamentals/gen-ai-attribution-factuality>. Links come
  from the Search index, related searches ("query fan-out") and "Grounding and corroboration";
  before a response is shown it is "checked against a range of reliable sources, such as web
  results, data feeds, and Google's Knowledge Graph". Google is "designed to not show an
  AI-generated response when it could pose safety risks, violate Search policies, or lack reliable
  consensus". "Only pages that are indexed and eligible to be shown in Search with a snippet,
  meeting the technical requirements, can be shown as supporting links." On feedback: "Google
  reviews this feedback to decide whether action is needed or feasible". Its troubleshooting table
  covers inaccurate attribution, issues on your own page, the Removals tool ("Removals last for
  about 6 months"), another site credited for your content and snippet controls.
- "Control how your content is used for generative AI at Google", published 24 Nov 2026:
  <https://developers.google.com/search/docs/fundamentals/gen-ai-controls>. The Search generative
  AI control in Search Console settings "doesn't affect generative AI model training, and it isn't
  used as a ranking or inclusion signal for other parts of Google Search". "Google-Extended status
  is not used as a ranking signal in Search and doesn't affect a site's inclusion in Search."
  Disallowing Google-Extended limits training and grounding in other Google generative AI products
  while staying in AI Overviews and AI Mode.
- "Introducing Search Generative AI performance reports in Search Console", 3 Jun 2026:
  <https://developers.google.com/search/blog/2026/06/gen-ai-performance-reports>. Note on the post:
  "As of August 31, 2026, we've rolled out these insights to all websites worldwide." The data "is
  included in the overall performance report".
- "Deeper insights into your Search generative AI and property group performance in Search
  Console", 1 Dec 2026: <https://developers.google.com/search/blog/2026/12/search-generative-ai-insights>.
  Adds clicks and CTR to the generative AI reports, and AI query groups with impression share in the
  Insights report (rolling out gradually). Individual AI queries are not shown.
- Search Central documentation updates (dated changelog of every doc change):
  <https://developers.google.com/search/updates>. FAQ rich results: "This feature will no longer
  appear in Google Search starting May 7, 2026" (entry of 8 May 2026); the FAQ structured data
  documentation was removed on 15 Jun 2026 and its old URL redirects to the changelog. Existing
  FAQPage markup is not named as harmful.
- "Changes to HowTo and FAQ rich results", Aug 2023:
  <https://developers.google.com/search/blog/2023/08/howto-faq-changes>
- "Google Search's guidance about AI-generated content", 8 Feb 2023:
  <https://developers.google.com/search/blog/2023/02/google-search-and-ai-content>. "Appropriate use
  of AI or automation is not against our guidelines."
- "Creating helpful, reliable, people-first content" asks: "Are you changing the date of pages to
  make them seem fresh when the content has not substantially changed?":
  <https://developers.google.com/search/docs/fundamentals/creating-helpful-content>
- "Google Search spam updates and your site", last updated 1 Dec 2026:
  <https://developers.google.com/search/docs/appearance/spam-updates>
- Product structured data. "Providing both structured data on web pages and a Merchant Center feed
  maximizes" eligibility: <https://developers.google.com/search/docs/appearance/structured-data/product>
- Structured data policies. "Don't mark up content that is not visible to readers of the page":
  <https://developers.google.com/search/docs/appearance/structured-data/sd-policies>
- Review snippets. A `LocalBusiness` or `Organization` reviewing itself can't get stars (the
  "self-serving reviews" guideline): <https://developers.google.com/search/docs/appearance/structured-data/review-snippet>
- Syndication. "The link rel=canonical is a signal which helps us with canonicalization, as a
  hint" and syndicated copies should carry noindex ("June 2023 Google SEO Office Hours
  Transcript"): <https://developers.google.com/search/help/office-hours/2023/june>
- Marking paid links with rel="sponsored": <https://developers.google.com/search/docs/crawling-indexing/qualify-outbound-links>
- Site moves with URL changes: <https://developers.google.com/search/docs/crawling-indexing/site-move-with-url-changes>
- Google's common crawlers, including the Google-Extended token (moved to the crawling docs):
  <https://developers.google.com/crawling/docs/crawlers-fetchers/google-common-crawlers>
- Manual Actions report help: <https://support.google.com/webmasters/answer/9044175>
- Knowledge Panel: "Get verified on Google"
  (<https://support.google.com/knowledgepanel/answer/7534902>) and "Submit feedback on content about
  you", where a verified, signed-in user clicks "Suggest edits" at the top of the panel
  (<https://support.google.com/knowledgepanel/answer/7534842>). "Not all knowledge panels are
  claimable as of now."

Other platforms and regulators:

- OpenAI, "Shopping with ChatGPT search": "Product results are not ads":
  <https://help.openai.com/en/articles/11128490>
- OpenAI crawlers (OAI-SearchBot, GPTBot, ChatGPT-User): <https://developers.openai.com/api/docs/bots>
- Anthropic crawlers (ClaudeBot, Claude-SearchBot, Claude-User): <https://privacy.claude.com/en/articles/8896518-does-anthropic-crawl-data-from-the-web-and-how-can-site-owners-block-the-crawler>
- Anthropic Usage Policy, version effective 8 Dec 2026, "Do Not Engage in Deceptive Campaigns or
  Artificial Activity": bars using Claude to "Manipulate the sources from which search engines or AI
  systems draw answers by seeding them with content that misrepresents its origin, authorship, or
  independence (e.g., networks of sites posing as unaffiliated sources corroborating the same
  claims)", and to build tools designed for deceptive campaigns: <https://www.anthropic.com/legal/aup>
- Perplexity crawlers: <https://docs.perplexity.ai/docs/resources/perplexity-crawlers>
- Apple. Applebot-Extended does no crawling and plays no part in search ranking: <https://support.apple.com/en-us/119829>
- "Introducing AI Performance in Bing Webmaster Tools Public Preview", 10 Feb 2026:
  <https://blogs.bing.com/webmaster/2026/2/Introducing-AI-Performance-in-Bing-Webmaster-Tools-Public-Preview/>
- FTC, "Trade Regulation Rule on the Use of Consumer Reviews and Testimonials", 16 CFR Part 465,
  effective 21 Oct 2024: <https://www.ecfr.gov/current/title-16/chapter-I/subchapter-D/part-465>. It
  covers fake and AI-generated reviews (465.2), buying reviews conditioned on sentiment (465.4),
  insider reviews (465.5), company-controlled review websites (465.6), review suppression (465.7)
  and fake social media indicators (465.8).
- 16 CFR 465.6, "Company-controlled review websites or entities": "It is an unfair or deceptive act
  or practice and a violation of this part for a business to materially misrepresent, expressly or
  by implication, that a website, organization, or entity that it controls, owns, or operates
  provides independent reviews or opinions, other than consumer reviews, about a category of
  businesses, products, or services including the business or one or more of the products or
  services it sells.": <https://www.ecfr.gov/current/title-16/part-465/section-465.6>
- FTC, "Guides Concerning the Use of Endorsements and Testimonials in Advertising", 16 CFR Part 255.
  Material connections must be disclosed: <https://www.ecfr.gov/current/title-16/chapter-I/subchapter-B/part-255>
- RFC 9309, "Robots Exclusion Protocol", IETF Standards Track, Sep 2022: <https://www.rfc-editor.org/rfc/rfc9309.html>
- "The /llms.txt file", a proposal by Jeremy Howard, published 3 Sep 2024 (now v2.1), which
  describes itself as "A proposal to standardise on using an /llms.txt file": <https://llmstxt.org/>
- Wikipedia, "Conflict of interest" guideline: editors with a COI are "strongly discouraged from
  editing affected articles directly" and may propose changes on talk pages with `{{edit COI}}`;
  paid editing must be disclosed: <https://en.wikipedia.org/wiki/Wikipedia:Conflict_of_interest>
- AI crawlers and JavaScript rendering: <https://vercel.com/blog/the-rise-of-the-ai-crawler>

## Myths

| Claim | What the evidence says |
| --- | --- |
| "Quotes raise AI visibility 42.6%, statistics 32.8%, sources 27.7%" | These come from the same GEO paper as the next row and carry the same caveats. Many GEO guides repeat them, Notra's own docs among them as of Dec 2026. Quote them only as word share in a simulated engine and never as an expected lift. |
| "GEO boosts AI visibility by 40%" | The GEO paper (Aggarwal et al., KDD 2024, <https://arxiv.org/abs/2311.09735>) measured *word share* in a simulated engine, where GPT-3.5 summarized five fixed Google results. **Adding quotations** did best (about +41%), then statistics (about +30% to +34%) and citing sources (about +27% to +30%). An "authoritative tone" gained only about +11% to +13%, and keyword stuffing hurt. Most of the gains went to sources ranked 5th and came out of the share of sources ranked 1st. C-SEO Bench later found that these rewrites mostly don't work on current models. Some popular skills list the methods in the wrong order and inflate the figure for authoritative tone. |
| "Expert quotes raise citation probability by 40.9%" | This garbles the GEO paper. The paper tested *adding quotations* and measured word share; it never measured citation probability. |
| "llms.txt helps you get cited" | Engines almost never cite it: 0.074% of 416,195 citations went to llms.txt files, about half of those from coding agents, and outside coding agents and Grok it was 0.007% (C1, C5). Bots rarely ask for it: 0.3% of AI bot requests to usenotra.com, GPTBot once in 874 (L1). Its readers are agents acting for a person and crawlers that fetch everything (L3, T3). Google's AI optimization guide says Google Search "doesn't use" such files. No data shows that publishing it changes who gets cited. It does help docs that coding agents read (`markdown.md`). |
| "Schema markup increases AI citations" / "FAQ schema +40%" | A difference-in-differences study compared 1,885 pages with 4,000 controls and found no lift. AI Overviews fell 4.6%, and the changes for AI Mode and ChatGPT were within noise (Ahrefs, May 2026, <https://ahrefs.com/blog/schema-ai-citations/>). In testing, live AI fetchers ignored JSON-LD (searchVIU, Oct 2025). Google says no special schema is needed. The "+40%" figure has no primary source. |
| "Chunk content for LLMs" / "write 40 to 60 (or 134 to 167) word passages" | Danny Sullivan of Google said plainly not to chunk content (Jan 2026), and Google's AI optimization guide says "There's no requirement to break your content into tiny pieces for AI to better understand it." None of the passage lengths can be traced to a primary source. The evidence supports putting the answer first, not breaking pages into fragments. |
| "Reddit is 40% of AI citations" | In one Semrush sample, 40.1% of *responses* cited Reddit at least once. Reddit's share of all citations was about 1.8% in ChatGPT and 6.6% in Perplexity (Profound, 680M citations, 2025), and ChatGPT cut its Reddit citations sharply in Sep 2025. |
| "Wikipedia is 48% of ChatGPT citations" | The 47.9% figure is Wikipedia's share among ChatGPT's top 10 domains only. Across all citations its share was 7.8% (Profound). |
| "ChatGPT just uses Bing" | Estimates of the overlap run from 87% (100 queries, Seer) down to about 8% (15K queries, Ahrefs). ChatGPT also has its own index (OAI-SearchBot) and uses other search data. Bing indexing matters but doesn't explain everything. |
| "Rank #1 on Google and AI will cite you" | Only 38% of AI Overview citations rank in the top 10 for the query, and about 12% of the citations in standalone assistants do. Ranking for fan-out sub-queries counts as well. |
| "Our brand ranks #3 in ChatGPT" | The same list in the same order comes back about once in 1,000 runs. The share of runs that mention the brand is the only measure stable enough to track. |
| "Backlinks are dead; mentions beat links 3:1" | Both figures are weak correlations confounded by brand size. Traditional ranking still decides which pages get retrieved. |
| "Update the date and AI will cite you" | In the Ahrefs study above, AI Overview citations were no fresher than organic results; the freshness correlation is with other assistants and shows correlation, not cause. Google's people-first guidance names changing dates without substantial changes as a warning sign. Change the content first, then the date. |
| "AI traffic converts 23× (or 4.4×) better" | The 23× figure is one company's anecdote and the 4.4× figure is a modeled estimate for marketing topics. Amsive found no significant difference. Keep these numbers out of business cases. |
| "There's no AI reporting in Search Console" | Out of date since Jun 2026. The generative AI performance reports show impressions in AI Overviews and AI Mode per page, and since 1 Dec 2026 clicks and CTR too. |
| "Block Google-Extended to get out of AI Overviews" | Google's "Control how your content is used for generative AI at Google" says disallowing Google-Extended limits training and grounding in other Google generative AI products and that its status "doesn't affect a site's inclusion in Search". AI Overviews and AI Mode stay. Use the `nosnippet` controls or the Search generative AI control in Search Console instead. |
| "GEO score: 72/100" | Composite scores rest on made-up weights that nobody has checked against observed citations, and "monitoring" such a score just runs the same heuristic again. |

## Unverifiable figures (don't cite)

Aggregator sites credit figures such as "FAQPage schema = 4.7× citations" and "listicles = 63% of
citations" to an "Authoritas AI Overview Study 2026". No Authoritas publication contains them. Treat
these, and any statistic that lacks a primary source, as unverified.
