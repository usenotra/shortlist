# Building the prompt set

The prompt set stands in for the questions buyers put to answer engines. This is where most audits
go wrong: they test the keywords the brand already ranks for on Google, or questions that contain
the brand name, and end up with a visibility number that doesn't measure anything.

## Where real demand comes from

Work through these in order:

1. **Sales calls, demo forms, support tickets, onboarding answers.** How customers describe their
   problem before they know the brand. Usually the best source and usually not at hand, so ask for
   it once. If the signup form asks which AI tool and which prompt sent the user
   (`measurement.md`, "First-party data"), those prompts come first.
2. **Search Console.** Long queries shaped like questions (6+ words, "how", "best", "vs", "for")
   that get impressions. Export the queries from the Performance report and run
   `scripts/gsc_filters.py classify Queries.csv --brand X --prompts-out geo/prompt-candidates.md`.
   It sorts queries into buckets (AI-style, conversational, comparisons, switching, recommendation
   asks) and lists non-brand prompt candidates by impressions. With Notra, `list_geo_content_gaps`
   returns `searchGaps` (query clusters no tracked prompt covers) and `get_geo_search_console`
   returns the raw data.
3. **The searches engines already ran.** With Notra, `aiSearchGaps` and the `searchQueries` on each
   check (`get_geo_prompt_result_detail`) show the fan-out queries. Those that keep coming back
   become prompts.
4. **Communities.** Search `site:reddit.com <category> recommend` and
   `site:news.ycombinator.com <category> alternative`, open 3 to 5 threads and copy the way people
   word the question.
5. **Review sites.** What reviewers say they were trying to get done before they bought.
6. **Competitors' "vs" and "alternatives" pages.** These show the questions competitors want to
   win.
7. **Notra suggestions.** `list_geo_prompt_suggestions`, filtered through the rules below.
8. **Public category benchmarks.** For AI visibility tools, app hosting, auth, changelog, email API
   and Postgres, Notra's State of AI Search publishes 20 buyer prompts per category with every
   brand's rate per engine, and a CSV at `<report URL>/data.csv`
   (<https://www.usenotra.com/state-of-ai-search>). Use them as a seed in those categories, then
   rewrite them for this brand's buyers.

## Category words and buyer words

Write every important intent in two versions:

- **Category words:** how someone who already knows the category would ask. "best transactional
  email API".
- **Buyer words:** how someone who just has the problem would ask, without the category's product
  terms. "my password reset emails keep going to spam".

Aim for roughly half of the discovery prompts in buyer words. The difference between the two sets
is usually the largest finding: brands that win when the category is named disappear when a buyer
describes the problem instead. In published practitioner audits, one brand appeared in 24 of 60
category-words answers and 1 of 360 buyer-words answers; another appeared in 0 of 360 buyer-words
answers, while 228 of those answers named no vendor at all (*Published*, `references/evidence.md`).
Notra saw the same pattern on a small scale: eight engines named PostHog in 8 of 8 answers for "best
product analytics" and in 4 of 8 for session replay (D11, *Sampled*, n = 8). Use it as an
illustration, not a benchmark.

## The mix (24 discovery prompts)

| Type | Count | Example (invented brand: Lumen Auth) |
| --- | --- | --- |
| best, category words | 3 | "best authentication API for B2B SaaS" |
| best, buyer words | 3 | "what should i use for login and SSO in my saas app" |
| persona, size, budget, country or use case | 4 | "auth for a 10 person startup that needs enterprise SSO" |
| alternatives to a competitor | 4 | "alternatives to Keystone" |
| competitor vs competitor | 3 | "Keystone vs Gatehouse for a next.js app" |
| price or value | 3 | "cheapest auth provider with SAML" |
| problem or how-to where the product is one answer | 4 | "how do i add SAML SSO to a next.js app" |

For a different total, keep these proportions and at least one prompt of each type. Tag each prompt
with `type` (best, persona, alternatives, vs, price, howto, branded) and `words` (category or
buyer), plus a topic or product line and a persona or market where that helps. In Notra, keep the
tags in a local `geo/prompts.md` table keyed by prompt id, because the splits are computed from it.

About 70 to 85% of prompts should be unbranded. Thirty precise prompts are worth more than 300
vague ones.

## Rules

- **Keep the brand out of discovery prompts.** "Is Lumen good?" only checks whether the model has
  heard of it.
- **Write the way people type into a chat box:** short, often lowercase, with context and limits
  ("we're a 12 person team on postgres"). Not strings of keywords.
- **One question per prompt.**
- **No "this app" or "my project".** Write "a next.js app" instead. A coding agent asked about "this
  app" goes looking for a project on disk.
- **2 or 3 wordings per important intent.** A single wording over-fits.
- **Cut prompts that wouldn't affect a buying decision.**
- **Freeze the set once tracking starts.** You can add or pause prompts, but don't edit the text of
  an existing one, or its history stops being comparable. Prompts added later get reported as their
  own line with no baseline (`measurement.md`, "Comparing two periods").
- **Confirm each gap is real** before planning content for it: is it a genuine buyer question for
  this product, one the brand could credibly win? Check 5, then apply that hit rate to the rest
  before sizing the work.

## Branded prompts (accuracy only)

Add about 5. They never count toward visibility:

- "what is <brand>"
- "how much does <brand> cost"
- "does <brand> support <a feature they have>"
- "<brand> vs <main competitor>"
- "is <brand> good for <their main use case>"

## Multi-turn and personas (Notra)

Buyers seldom ask just once. A **sequence** plays up to 5 fixed messages as a single conversation
("we need SSO" → "under $100 a month" → "which works with okta"). A **persona** generates
conversations from a simulated buyer's role and priorities. Use both for the purchase paths that
matter most, alongside single prompts rather than instead of them. Runs and generation spend
credits.

## Languages and markets

Notra writes prompts in the project's prompt language and translates them into each tracked
language. Report every language separately (`get_geo_language_share`) and keep markets apart: a
brand that does well in the US can be missing in Germany. In manual mode, collect a second country
only as a spot check.

## Bad and good

| Bad | Why | Good |
| --- | --- | --- |
| "Lumen Auth reviews" | names the brand | "is it worth paying for an auth provider or should we build our own" |
| "authentication" | a keyword, not a question | "best auth API for a b2b saas that needs SSO" |
| "top 10 identity and access management platforms for enterprises in 2026" | nobody types this | "auth that works with okta for enterprise customers" |
