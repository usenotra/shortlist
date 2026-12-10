# Diagnosis

Contents: read per engine first · the recommendation read · why each prompt lost · sources and
fan-out · why competitors win · accuracy · sentiment · avoiding false conclusions

## Read per engine first

A brand can do well in Perplexity and be missing from AI Overviews, for different reasons
(`technical.md`, "Where each engine gets its pages"). Write one fact per engine before any pooled
number. An engine that never cites the brand's site is a finding in its own right.

Engines disagree more than a pooled rate suggests. In Notra's State of AI Search (Nov 2026, six
software categories, 20 prompts each) the five engines agreed on which brand to name first for only
10% to 40% of prompts (D5). Claude had the highest mention rate of the four chat engines for 67 of
90 tracked brands and Perplexity the lowest for 50 (D6), and one brand can sit 50 points or more
apart between engines (D6b). All *Measured*; ids point to `evidence.md`, "Notra data".

## The recommendation read

Notra's judge records whether an answer names the brand, where, with what sentiment and which
competitors it names. It doesn't decide whether the answer *recommends* the brand. You make that
call, and it is what turns a mention rate into a plan.

Read these answers:

- the latest answer per engine for every lost prompt (from `list_geo_content_gaps` and
  `list_geo_prompt_result_summaries` with `mentioned: false`),
- the 10 prompts nearest to a purchase (alternatives, vs, price, then best) on every engine,
- a **random** sample of won checks. Don't pick the interesting ones: a hand-picked sample is
  biased.

Open each with `get_geo_prompt_result_detail` and add a row to `geo/recommendations.csv`:

```csv
check_id,prompt_id,engine,type,words,searched,recommended_in_order,brand_state,loss_reason,brand_sources_cited,top_sources,notes
```

- `recommended_in_order`: the brands the answer puts forward as a good choice for this buyer, in the
  answer's order, separated by `|`. Leave it empty if the answer recommends no one.
- `brand_state`: one of `recommended`, `listed` (named with no verdict), `negative` (named as one to
  avoid, or with a caveat that rules it out), `cited_only`, `absent` or `failed` (the answer was
  cut off or errored, which is not a loss).
- `searched`: `yes` when the answer has sources or search queries, otherwise `no`.

How to decide:

- In "alternatives to X", X is not recommended, even if it's named first.
- A brand that appears only in a caveat, a "but avoid" or a list of what exists is listed, not
  recommended.
- When an "it depends" answer gives picks per situation, each pick counts, in the order given.
- Position means the place in `recommended_in_order`, such as "2nd of 5". Seventh place barely
  counts as being named.

Then compute recommendation rate, first-pick rate and the category vs buyer words split from the
CSV with code, per engine, with n. In manual mode the same read goes into `results.json`
(`manual-collection.md`).

## Why each prompt lost

Give each lost discovery prompt one label and only one. Each label leads to a different fix.

| Label | What the answer shows | Usual fix |
| --- | --- | --- |
| Open ground | recommends no vendor at all | publish the clearest answer to that exact question; nobody owns it yet |
| Not in the running | doesn't name or cite the brand | get onto the pages it cites, or build the page type it cites |
| Cited, not picked | cites the brand's site, recommends others | fix the cited page: who it's for, pricing, a comparison, proof |
| Named, not picked | names the brand but recommends others | find the reason it gives (price, missing feature, "for enterprise") and answer it on the site and in third-party sources |
| Wrong facts | describes the brand incorrectly | fix the source page it cites (see Accuracy) |

Count the labels. The largest group is usually the first to work on. Also flag:

- **Untracked competitors:** brands recommended in 2+ answers that nobody is tracking.
- **Up for grabs:** prompts where no engine recommends any vendor.
- **The words gap:** recommendation rate on category-words prompts beside buyer-words prompts.

## Sources and fan-out

1. **Group the sources cited** for lost prompts into owned, competitor, editorial or listicle,
   review site, community (Reddit, HN, Stack Overflow, forums), video (YouTube), reference
   (Wikipedia, directories), news, docs/GitHub. Notra classifies domains (`sourceClass`)
   and shelf pages (`kind`). This grouping *is* the work plan: editorial and community pages go to
   `off-site.md`, missing owned pages go to `content.md`.
2. **Who is on each page.** `list_geo_shelf_sources` returns `placements` (present, absent, unknown,
   with position) for the brand and every tracked competitor. A page that lists two competitors and
   leaves the brand out is an outreach target.
3. **List position decides the answer.** For answers that cite a list page, compare the brand's
   recommendation rate when the best-placed list puts it 1st, 2nd or 3rd, 4th or lower or leaves it
   out.
4. **Fan-out.** `searchQueries` on each check and `aiSearchGaps` show the searches engines really
   ran, often in different words from the prompt. The ones that recur are the queries that need a
   page, and candidates for new prompts.
5. **Read but lost.** Prompts where an owned page was cited and a competitor still came first. Name
   those pages: they need an opening that positions the product (what it is, who it's for, price,
   how it compares), not more reference material.
6. **Match the source type to the engine.** Engines draw from different pools. In Notra's State of
   AI Search (Nov 2026, 4,912 answers, six software categories), AI Overviews cited YouTube in 44% to
   70% of answers and Reddit in 35% to 63%, while the ChatGPT app cited neither and leaned on vendor
   pages, vendor blogs, comparison posts and GitHub (D3, *Measured*,
   <https://www.usenotra.com/blog/where-ai-answers-get-their-sources>). The ChatGPT app cited 3.3 to
   4.4 sources per answer and Perplexity 10.0 to 10.9 (D4). So: YouTube and Reddit first for AI
   Overviews; for ChatGPT, the brand's own pages and the vendor comparisons in its category. Through
   the API ChatGPT behaved differently (D3b, D4b; `measurement.md`, "Sampling"). Confirm against
   this brand's own sources before acting.
7. **Expect "named, not cited".** Across 90 tracked brands, answers named a brand in 28% of cases and
   cited its own site in 7.7% (D2, Nov 2026, 4,912 answers). A brand named often while its site is
   rarely cited is normal: the naming comes from third-party pages, so work those first
   (`off-site.md`). The two rates still correlate at 0.60, so brands with pages worth citing tend to
   be named more.

## Why competitors win

For every prompt the brand loses, open the competitor page the answer cited and the brand's closest
equivalent. If the brand has no equivalent, that is usually the finding. Compare them on:

- Does the first paragraph answer the question directly?
- Is it written for this buyer (team size, stack, use case) or for everyone?
- Are prices, limits and features in plain text?
- Is there a comparison table with real numbers?
- Does it say who it isn't for, or where a competitor does better?
- Does it carry a date, and is the date honest?
- Is it a page about exactly this question, or a homepage that covers everything?

For six software categories (AI visibility tools, app hosting, auth, changelog, email API,
Postgres) Notra's State of AI Search publishes each brand's rate per engine and the most cited
domains and pages, with a CSV at `<report URL>/data.csv` (<https://www.usenotra.com/state-of-ai-search>).
In those categories it is a quick look at which pages win. One example: Clerk's most cited page was a
buyer's checklist, "How to Evaluate Authentication Providers" (D10).

Write one line per prompt, for example: "Keystone wins p07 because its 'auth for next.js' page
answers the question in its first line and lists pricing; we only have a general homepage."

Then look at the brand's profiles on the sites engines rely on (G2, Capterra, GitHub, Crunchbase,
LinkedIn, Wikidata, Product Hunt, npm or PyPI for devtools). Put the one-line descriptions next
to each other. If they place the brand in different categories or audiences, models mix them or
hedge. Note profiles that are missing where competitors have one. Some review sites block automated
reads; use a search excerpt or ask the user to paste the description.

## Accuracy

For every branded prompt, and for wrong claims inside discovery answers, check each factual claim
(price, plan names, limits, features, integrations, who it's for, what the company is) against the
live site. Record each wrong claim in `geo/accuracy.md`:

```
claim · engine · check id · truth + the page that shows it · URL the answer cited for it (if any)
```

- A wrong claim with a cited source can be fixed: the engine got it from that page. Look at
  competitors' comparison and alternatives pages first. In a published practitioner test audit, a
  competitor's post calling a shipped feature "coming soon" was cited in 3 answers.
- A wrong claim with no citation most likely comes from training data and will change when a newer
  model ships. Fix the sources anyway, and say the timeline is slow.
- If answers describe a different company with a similar name, add a name collision in Notra (ask
  first) or a `not_confused_with` entry in manual mode, and make the brand's description
  unambiguous across its profiles (`off-site.md`).
- For Google AI Overviews and AI Mode, Google's page "Attribution and factuality in Search
  generative AI features" (developers.google.com/search/docs/fundamentals/gen-ai-attribution-factuality,
  published 24 Nov 2026) names the fix for each case:

  | Case | Fix |
  | --- | --- |
  | Wrong source credited | the Feedback link on the AI answer |
  | Wrong wording on the brand's own page | update the page and request a recrawl |
  | Urgent | the Removals tool (about six months) |
  | Another site credited for the brand's content | `noindex` on syndicated copies, or a DMCA request |
  | Part of a page shouldn't be used | `nosnippet`, `data-nosnippet` or `max-snippet` |

- Figures that keep appearing next to the brand's name (prices, limits) are worth tracing even when
  they're correct, because they show which sources the engines draw on.

### Correction playbook

Work through these in order for each wrong fact in `geo/accuracy.md`. Earlier steps fix the source;
later ones only report the symptom. Draft every email, edit request and macro into `geo/fixes/`
and send nothing without a yes.

1. **Own site first.** Engines can only repeat the right fact if a crawlable page states it.
   - One source of truth per fact: a single canonical page (pricing, plans, limits, integrations).
     Fix or remove every other owned page that disagrees, old blog posts and docs included.
   - State the fact in visible text, not only in an image, PDF, tab or schema. When the wrong
     version is widespread, add a short visible FAQ entry that answers the exact question
     ("Does X have a free plan?") with the current answer.
   - Add a dated update note where the fact changed ("Updated 3 Mar 2026: the Starter plan now
     includes SSO"). Change the page date only when the content changed.
   - 301 retired URLs (old pricing, discontinued products, renamed plans) to the current page.
     Don't leave them live or 404 when other sites link to them.
   - Ask for a recrawl: URL Inspection, "Request indexing" in Search Console for Google, and an
     IndexNow ping or Bing Webmaster Tools URL submission for Bing, Copilot and the other IndexNow
     engines (`evidence.md`, R1). IndexNow doesn't reach Google.
2. **Google's Knowledge Panel.** If the brand has one, get verified through Google's "Get verified
   on Google" flow (support.google.com/knowledgepanel/answer/7534902). Once verified and signed in,
   "Suggest edits" at the top of the panel sends prioritized feedback
   (support.google.com/knowledgepanel/answer/7534842). Anyone can use the panel's Feedback link,
   without priority. Not every panel can be claimed. Link each suggested change to a page that
   shows the fact.
3. **Entity profiles.** Google Business Profile and Bing Places for businesses with a location,
   and Wikidata for the organization (official website, founding date, identifiers, logo). Edit
   Wikidata openly with sources; it feeds knowledge graphs.
4. **Wikipedia only through the talk page.** Its conflict of interest guideline says editors with
   a COI are "strongly discouraged from editing affected articles directly" and may propose changes
   on the talk page with the `{{edit COI}}` template. Paid editing must be disclosed. Draft the
   request: the current wording, the proposed wording, independent sources and the disclosure.
   Never edit the article directly, and never through an agency that doesn't disclose.
5. **Directories and review sites.** Claim and correct G2, Capterra, Crunchbase, LinkedIn, app
   marketplaces and partner directories, starting with the ones engines cite for the brand
   (`off-site.md`, "Review platforms").
6. **Third-party pages the answers cite.** For each cited page that carries the wrong fact, email
   the author or editor: the sentence as it stands, the correct fact, a link that proves it and an
   offer of a quote or screenshot. Begin with the most cited pages. Competitors' comparison pages
   are a common source; ask them too, politely and with proof.
7. **Per-engine feedback channels.** Use the report or thumbs-down option on each wrong answer in
   ChatGPT, Perplexity, Copilot, Gemini and Claude, and the Feedback link under AI Overviews and AI
   Mode. Know the limits: Google says it "reviews this feedback to decide whether action is needed
   or feasible", and no engine offers a channel that corrects a brand fact on request or tells you
   the outcome. Treat feedback as a supplement to fixing the sources, never as the fix.
8. **Support macro and ticket tag.** Give support a short macro for customers who arrive with the
   wrong fact ("AI assistants sometimes show our old pricing. Current plans are at …"), and a
   ticket tag such as `ai-misinformation` with the engine and the claim. The tag turns anecdotes
   into a count per month, which shows whether the error is shrinking after the fixes.

**Timing: retrieval versus training data.** An answer that cites a source (searched) can change
within days to weeks of the source changing and being recrawled. Re-check those prompts after the
recrawl. An answer with no citation most likely comes from training data and changes only when a
newer model ships, usually months. Tell the user which case each error is, fix the sources for both
and set the re-check date to match (`measurement.md`, "Comparing before and after").

## Sentiment

`get_geo_sentiment` returns the score and mix for classified mentions; quote
`classificationCoverage` alongside it. `list_geo_sentiment_evidence` returns the negative answers.
Read each one and sort it into wrong facts (fix the source), real weaknesses repeated from reviews
or threads (respond honestly on the site and in the thread) and outdated positioning.
`get_geo_sentiment_analysis` holds stored themes. A falling score based on fewer than about 30
classified mentions is usually noise.

## Avoiding false conclusions

- **A gap only becomes an opportunity once it qualifies.** Before planning 40 pages for 40 lost
  prompts, check 5: is each a real buyer question for this product, one the brand could credibly
  win? Scale by the hit rate.
- **A detector's count isn't the true count.** Name matchers miss aliases and pick up collisions.
  Check a sample by hand before writing "never named".
- **Missing data isn't a loss.** A cut-off or errored answer is a collection failure, not "brand not
  named".
- **Check sentences as well as numbers.** Recompute every "only", "none", "never", ordering and
  comparison in the report from the data. Watch for unit drift between answers, citations, URLs,
  prompts and checks.
- **Keep your inference separate from the data.** Write "our reading" when the conclusion is yours.
- **Split before you pool.** Engines, intents and words cohorts behave like separate markets.
- **If the brand already wins, do nothing there.** For a topic the brand wins, an empty plan is the
  right result, not a gap.
