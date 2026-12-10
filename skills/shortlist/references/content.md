# Owned content

Contents: what to write · check what exists first · how to write it · health, money and AI-written
pages · page patterns · briefs and drafts with Notra · templates that work until they don't ·
keeping it true · what not to do

An owned page earns citations when it is the best answer available for a search the engine really
runs. So tie every content recommendation to the lost prompts or fan-out queries it is meant to win,
and name them.

## What to write

Let the diagnosis decide what to write. A template can't:

1. **One page per lost intent.** Go through the unbranded prompts where competitors show up and the
   brand doesn't. For each, look for a crawlable page on the site that answers it head on. Often
   there is none, because the use case only exists in a sales deck or the comparison only comes up
   on calls.
2. **Pages for fan-out queries that keep coming back.** An engine turns one prompt into several
   searches. "Best CRM for agencies" might become "CRM agency pricing comparison" and "CRM client
   portal features", and whatever ranks for those sub-queries gets retrieved. Notra lists them as
   `searchQueries` on each check (`get_geo_prompt_result_detail`) and as `aiSearchGaps`
   (`list_geo_content_gaps`). Without Notra, work backwards from the sources the engines cite.
3. **Comparison and alternatives pages** for the locked competitor set. Make them honest and
   specific, and say where the competitor fits better. Engines lean on comparison content a lot,
   and a one-sided page tends to become a source for an answer that recommends someone else. Cover
   the competitors buyers really weigh against the brand, not every possible pair in the category.
4. **Pages for the facts engines get wrong.** Typical ones are pricing, plans, limits,
   integrations, supported regions, the changelog plus security and compliance. Every wrong fact in
   a branded answer needs a crawlable page that states the correct version plainly and carries a
   date.
5. **Original data.** Benchmarks, surveys and aggregate product data give others something to cite.
   It is the only content type that also earns third-party coverage, and `off-site.md` builds on
   that.

## Check what exists first

Search the site before you propose a new page: the sitemap, a `site:` search and the docs. If a page
already covers the intent, the action becomes an edit to that URL. In one published audit method,
dropping proposals for pages that already existed was among the largest quality improvements. If
answers already read the brand's page and still choose a rival ("read but lost"), the page needs a
positioning opener that says what the product is, who it's for, what it costs and how it compares.
More reference content won't fix it.

The page type has to fit the question. A pricing question wants a short pricing page. A comparison
question wants a comparison or alternatives page. A "best X" question wants a ranked roundup. Adding
a table or FAQ to the wrong kind of page does nothing. Look at the pages that currently win the
target prompts (`references/diagnosis.md`, "Why competitors win") and write down what makes them
easy to cite: a comparison table, prices with a unit ("per 1,000 requests"), a benchmark with
numbers, a verdict for each use case, code samples or a last-updated date.

## How to write it

- **Lead with the answer.** The first paragraph should answer the question the page targets, and
  the rest should back it up. Citation studies show that many quoted sentences come from the top of
  the page. That is plain good writing and has nothing to do with chunking tricks.
- **Use the query's words in the title and headings.** Titles and headings that closely match the
  query or a sub-query are cited more often. Write in the buyer's vocabulary, not internal product
  names.
- **Get specific.** Numbers, names, prices, limits, dates and named sources can be quoted. "Integrates
  with Salesforce, HubSpot and Pipedrive; syncs every 5 minutes" is quotable. "Seamless
  integrations" is not.
- **Back claims with evidence.** Cite sources, quote named people whose credentials are real and
  publish the method behind any data. GEO research found this helps a page that has already been
  retrieved. It does not get a page retrieved in the first place.
- **State the fit in both directions.** An engine answering "best X for Y" needs criteria for fit.
  When a page says clearly who it suits and who it doesn't, the engine can recommend it for that
  fit.
- **Keep it visible and crawlable.** Key facts belong in server-rendered HTML text. Images, PDF-only
  versions and content hidden behind clicks don't count (`technical.md`).
- **Show a real author and real dates.** Give a published date, an "updated" date that means
  something and an author with relevant expertise. Readers and engines both use these to judge
  trust. Never invent a person or a credential: Google's guidance calls fabricated creator profiles
  deception (`spam-audit.md`, check 10).
- **Add tables where readers compare** things such as plans, specs or alternatives. Pages that don't
  need a table or an FAQ block shouldn't get one.

## Health, money and AI-written pages

- **Topics where errors cause harm.** Google calls health, finance, legal and safety topics "Your
  Money or Your Life". Its systems weigh reliability signals even more heavily there, and engines
  cite these pages more cautiously. Name real authors and reviewers who hold the relevant
  credentials. Cite primary sources such as regulators, clinical guidance and statutes. Date the
  review and remove any claim you can't support ("cures in 7 days", "guaranteed returns"). Never make
  up an expert, a reviewer or a credential, neither on the page nor in its structured data.
- **AI-written content.** Google says using AI or automation appropriately doesn't break its
  guidelines, while generating many pages that add no value for users is scaled content abuse. A
  person should check every AI-drafted page, title and structured-data field for accuracy before it
  goes live, with extra care on trust-sensitive topics. If readers could reasonably wonder how a page
  was produced, tell them. Machine translation is included: unreviewed translations published at
  scale carry the same risk.

## Page patterns

These are starting points for the pages engines retrieve most for buying questions. Shape each one
around what the lost prompts and fan-out queries ask. Let the content set the length rather than a
word target.

**Comparison ("Brand vs Competitor")**

```
H1: Brand vs Competitor: [the main difference, in one line]
Opening: who should pick which, stated plainly.
Table: price, plans, key limits, integrations, support, deployment. Same rows for both, sourced
  and dated, including rows where the competitor wins.
Sections: one per real difference, each opening with the conclusion.
Switching: what migrating takes, in either direction.
Updated date and author.
```

**Alternatives ("Competitor alternatives")**

```
H1: [N] Competitor alternatives for [the reasons people leave it]
Opening: why people look for alternatives, from reviews and forum threads, with sources.
One section per alternative, the brand included but not automatically first: who it fits,
  what it costs, what it lacks.
Table summarizing fit and price.
```

**Use case or audience ("[Category] for [audience]")**

```
H1: [Category] for [audience or job]
Opening: what this audience needs that others don't, and how the product meets it.
Concrete workflow: the steps, with screenshots described in text.
Proof: a named customer in this audience, with numbers they agreed to publish.
Limits: where the product is not a fit for this audience.
```

**Pricing**

```
Every plan with its price, billing period, currency and limits, as HTML text.
What "contact sales" covers, with a starting price if there is one.
The date prices last changed.
```

**Integration ("Brand + Tool")**

```
H1: Brand + Tool integration
Opening: what syncs, in which direction, how often and on which plans.
Setup steps, the data fields mapped and known limitations.
```

**Category explainer ("What is [category]")**

```
H1: What is [category]?
Opening: a one-sentence definition, then who uses it and why.
How to choose: the criteria a buyer should use, applicable to any vendor.
The brand as one example, not the whole page.
```

**Buyer's guide ("How to choose [category]")**

```
H1: How to choose [category] (or: How to evaluate [category] providers)
Opening: the three to five criteria that decide the choice, in one list.
One section per criterion: what to check, what good looks like, questions to ask a vendor.
The brand as one worked example, with its real numbers. Competitors described fairly.
```

It differs from the category explainer by leading with the evaluation. In Notra's auth data (Nov
2026, 819 answers) Clerk had the highest own-site citation rate at 36%, and its most cited page was a
checklist of this kind, "How to Evaluate Authentication Providers" (D10 in `evidence.md`, "Notra
data", *Measured*).

Buyers and engines both read these pages. Put them on the main site and link them from navigation or
related pages. An orphaned "AI content" section is the wrong place.

**Original data**

Make a list of what the brand knows that nobody else publishes. That could be benchmarks it can run,
a pricing teardown of the category, aggregate usage statistics or a survey of its users. Recommend
the cheapest option with the best chance of being cited. Never invent the data: write up the method
and let the user supply the numbers.

## Briefs and drafts with Notra

- Start from `list_geo_content_gaps` and choose a gap that qualifies. Then call
  `plan_geo_content_brief` with `sourceKind: "gap"`, the gap's `id` and its prompt as `topic`. This
  spends credits, so confirm first. The brief lists the competitors, the cited sources and the
  format the cited pages use for that prompt.
- Read the brief with `get_geo_content_brief` and edit it with `update_geo_content_brief`. Approve it
  (`approve_geo_content_brief`) only together with the user.
- Drafts arrive as Notra posts. Every draft goes through the review checklist below before anyone
  publishes it, and publishing (`publish_post_to_site`, `schedule_post`) needs an explicit yes.
- Once it is live, `get_geo_content_citations` shows first citations and lift, and
  `get_post_agent_reach` confirms that crawlers and assistants fetch the page.

## Draft files and the review checklist

Put drafts in `geo/fixes/`, one file per fix, named after the action (`01-vs-keystone-page.md`).
Open each file with the action, the fact ids behind it, the prompts it should move and where it will
live (URL or file path). Check every draft against this list:

- Every fact is true and was checked against the brand's live site or with the user.
- Nothing is invented: no numbers, customers, quotes, reviewers or results.
- The question is answered in the first two sentences.
- Competitors are described fairly and accurately, and every claim about them has a source.
- Prices and limits are text, not images.
- The page covers one question or one comparison, not everything at once.
- It reads as if a person wrote it for a reader (apply the user's style rules or a humanizer pass).

If the site's code is in the working directory and the user agrees, add or edit the pages on a new
branch and show the diff. Do not merge, deploy or publish. Record each shipped fix in
`geo/changes.md`.

## Templates that work until they don't

Some page types produced at scale gain AI and search visibility fast and then lose it. Lily Ray
followed 220+ sites that had been publicly named as customers of AI content platforms. Of those, 54%
later lost at least 30% of their peak organic traffic and 22% lost at least 75%, usually within a
year of the peak. These are third-party estimates and the link is correlational. Ray lists eight templates
that recur on the declining sites, without saying which ones caused the losses, so don't
write that the losses were "mostly" on one of them. The templates were:

- comparison pages for most pairs in a category, and one "alternatives" page per competitor
- "What is X" glossaries with one term per page, often machine-translated from a single template
- "Best X for Y" listicles for every niche variant, and self-ranked lists with no sign of testing
- location or language copies of one template, including places the business doesn't serve
- FAQ farms with one question per URL, built for extraction
- off-topic traffic content such as quotes, jokes, horoscopes and baby names

Google's guide "Optimizing your website for generative AI features on Google Search"
(developers.google.com/search/docs/fundamentals/ai-optimization-guide) names one more. It says that
creating separate content for every variation of a query, fan-out queries included, "primarily to
manipulate rankings or generative AI responses in Google Search violates Google's scaled content
abuse spam policy". Cover the sub-questions of one intent on one page. One focused page per lost
intent is fine. A template stamped across every prompt is not.

### When someone wants city pages or a "best X" list that ranks them first

Cite both policies that apply, not only scaled content abuse. Google's doorway policy names "multiple
domain names or pages targeted at specific regions or cities that funnel users to one page". Give the
user a test they can apply to each page: would a reader in that city learn something they couldn't
get from the national page (local integrations, licensing rules, real local customers, local
pricing)? If not, it's one page with a city name swapped in. Keep a local page only when it passes.

For the comparison page they should write instead, give concrete criteria, not "be honest":

- disclose up front that the publisher makes one of the products
- state the criteria and how each was judged, using what buyers in the category actually weigh
  (for a CRM: integrations, data import, workflow automation, team pricing, contract terms)
- give each competitor a "pick this one if" line, including where it beats the publisher
- show evidence of use (screenshots, test dates, who tested) rather than adjectives
- one "[brand] vs X" page per rival that buyers really compare, not every pair in the category

Google's "Write high quality reviews" guide (developers.google.com/search/docs/specialty/ecommerce/write-high-quality-reviews)
sets the bar for ranked lists: "include why you consider it the best, with first-hand supporting
evidence", "Focus on the most important decision-making factors, based on your experience or
expertise", and "Ensure there is enough useful content in your ranked lists for them to stand on
their own". A list that puts its publisher first without that evidence fails it.

A full answer to this kind of question covers all of these, briefly:

1. the two Google policies (doorway, scaled content abuse) and the local-substance test
2. the ranked-list guidance above, and that a self-ranked list is discounted by readers and engines
   (cite the 224 of 323 finding in `evidence.md` as one study)
3. FTC 16 CFR 465.6 if the page presents itself as independent (`off-site.md`)
4. the honest comparison page with criteria, and "[brand] vs X" pages
5. where recommendations actually come from: independent lists and roundups the engines already
   cite, and genuine reviews on G2, Capterra or the category's review sites (never paid or gated)
6. a baseline prompt run before shipping, and the same run afterwards

How to word it. Google allows AI-generated and templated content when it adds value: its AI content
guidance says "Appropriate use of AI or automation is not against our guidelines", and the scaled
content abuse policy is about pages made "for the primary purpose of manipulating search rankings
and not helping users", "no matter how it's created". The test is purpose and value, not the tool.
So describe a risky plan as one that "matches the pattern Google's scaled content abuse policy
describes", and say what would change that (real data per page, fewer and deeper pages). Don't call
it "prohibited", "banned" or "textbook spam"; only Google decides that (`spam-audit.md`,
"Reporting manual action risk"). Studies get the same care: a correlational study shows that cited
pages "correlate with" a trait, not that engines prefer it.

Any of these can work as a single good page. Scale is the danger: it makes the pattern easy to spot
and exposes the whole site, not only those pages. Before a batch goes out, ask a few questions. Would
a real reader need this page if no engine existed? Could a competitor publish a near-copy tomorrow
from the same prompt? Would we be comfortable with a journalist reading the full URL list? Is any
bias disclosed? Does the page add first-party data, expertise or a view the top results are missing?

## Keeping it true

- Update a page when its facts change, and only then change its date. Pages cited by AI assistants
  correlate with recent updates in one large study (`evidence.md`), but Google's people-first
  content guidance names "changing the date of pages to
  make them seem fresh when the content has not substantially changed" as a warning sign.
- When you correct a fact, re-check the branded prompts that had it wrong. Engines that cache sources
  can lag by weeks, and the old fact may survive on third-party pages (`off-site.md`).
- Give each fact one canonical page. If the pricing page, the docs and an old blog post disagree, the
  engine is reading sources that contradict each other.

## What not to do

- Don't serve bots different content from what people see: other claims, prices, tables or
  keywords, hidden text or pages only crawlers reach. That is cloaking. A Markdown twin or a
  pre-rendered copy that carries the same facts as the visible page is a format change, not cloaking,
  provided it is generated from the page itself and checked against it (`markdown.md`, "Rules").
  User agents are a poor way to split bots from people anyway: on usenotra.com 59% of homepage
  requests came from clients tied to no AI company (L8).
- Don't break pages into tiny chunks or stretch them to hit some magic word count.
- Don't mass-publish self-promotional "best X" listicles that put your own product first. A list
  that ranks its publisher first is obviously biased. One small study (`evidence.md`) found AI
  Overviews citing such lists while recommending competitors, though no engine documents how it
  treats them. Vendor roundups do get cited widely (D9), but citation is not recommendation, and
  no data shows they get the publisher picked. If you do publish one, disclose that you make one of
  the products and treat the competitors fairly. A list or comparison site that presents itself as
  independent while the brand runs it also falls under the FTC's 16 CFR 465.6 ("Company-controlled
  review websites or entities", `off-site.md`).
- Don't republish whole articles on Medium, LinkedIn or other platforms as a strategy. The copies
  can outrank or replace the original. Some platforms add a canonical link back to you (Medium's
  import tool does), but Google treats cross-domain canonicals as a hint only and recommends
  `noindex` on syndicated copies, which platforms you don't control rarely allow. Post excerpts that
  link back, or original posts written for each platform.
- Don't use AI to churn out pages for every keyword variant. Many near-identical pages that add
  nothing for a reader match the pattern Google's scaled content abuse policy describes ("Using
  generative AI tools or other similar tools to generate many pages without adding value for
  users"). AI drafting itself is fine when each page adds value.
- Don't keep rewriting pages for "GEO tactics" until they no longer say what the product does.
  Pushing hard for visibility can pull a page away from accuracy, and engines then repeat the
  inaccuracy under the brand's name.
