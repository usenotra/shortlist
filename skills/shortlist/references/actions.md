# Deciding what to fix

An audit ends in a short, ranked list of actions. Each names a page, a prompt cluster or a source,
says who wins it today and why and cites its evidence.

## The evidence gate

Every action cites evidence from the answers or from a check you ran. If there's no evidence, the
action is dropped.

The gate is what keeps the plan relevant. Ideas that don't trace back to a tracked prompt usually
miss the point; a content plan for an LLM tooling company that suggests "join teams meeting" is the
classic example. If no buyer prompt leads to an idea, leave it out.

Evidence means: one or more prompts the brand loses, with counts; the pages those answers cite and
who they name; a live check of a page; a script result; a claim in an answer set against the brand's
own page; first-party traffic or Search Console data.

## Facts first

Before writing any action, write `geo/facts.md`: numbered facts, each one sentence whose numbers come
directly from a tool call, a script or `geo/recommendations.csv`, with its window and n. Compute them
with `scripts/analyze_geo.py` and `scripts/rate_compare.py` rather than by eye. Useful kinds of fact:

- **Per engine:** mention, citation and recommendation rate. An engine that never cites the brand.
- **Per topic or prompt type:** recommendation rate and who gets recommended instead.
- **Words gap:** the rate on category-words prompts against buyer-words prompts.
- **Owned source vs outcome:** how often the brand is recommended when one of its pages is among the
  answer's sources, compared with when none is. This is correlation, not proof.
- **List position decides the answer:** recommendation rate by the brand's place on the best-placed
  cited list (1st, 2nd or 3rd, 4th or lower, absent).
- **Read but lost:** prompts where answers read the brand's pages and still put a competitor first.
  Name the pages.
- **Figures next to the brand:** prices and limits that keep appearing beside its name, traced to
  their source.
- **Page type converts:** for each page type (pricing, comparison, listicle, docs, guide), how often
  a vendor gets recommended when its own page of that type is cited.
- **Competitor-written roundups** among the most cited pages. They are common: in Notra's email API
  data four of the top ten cited domains led with a vendor's "best email API" roundup (D9 in
  `evidence.md`, "Notra data"). The engines repeat what those pages say about the brand.
- **Names used:** the names answers use for the brand and which product they mean by them.
- **Crawling:** search and assistant bots that are blocked, or allowed but missing from traffic.
- **Demand:** Search Console query clusters with no tracked prompt (`searchGaps`,
  `scripts/gsc_filters.py classify`).

## Action types

Each type maps to plays in `playbooks.md`. Use the plays for the brand's vertical, and only where a
fact supports them.

| Type | When | Matching play |
| --- | --- | --- |
| **technical** | crawler blocks, bot challenges, copy missing from HTML, dead cited URLs, duplicate URLs splitting citations, brand image footprint | "Plays for every vertical" (facts in HTML); developer tools, machine-readable docs |
| **page edit** | the brand's page is already cited but the topic still loses, or a lost prompt maps to an existing page. Name the URL | "Win a prompt", step 4; SaaS, refresh on a trigger |
| **new page** | a prompt cluster the brand loses with no fitting page: comparison, alternatives, use case, pricing, guide, benchmark | SaaS, one page per buyer segment; AI startups, win prompts one at a time |
| **outreach** | a heavily cited third-party page an editor controls leaves the brand out, ranks it low or gets it wrong | SaaS, get onto the "best X" lists; e-commerce, shelf space first |
| **community** | a cited Reddit, HN, Stack Overflow or forum thread, or YouTube video, where the brand is a genuine answer. Name the thread | SaaS, Reddit and YouTube as a weekly program; developer tools, live where developers work |
| **profile** | review sites, directories, Wikidata, social bios describing the brand inconsistently | local businesses, identical name, address and phone |
| **measurement** | prompts missing for real demand, untracked competitors, name collisions, AI referral tracking | "First 30 days", week 1; "Report influence when traffic stays flat" |

Tag each action with the gap it closes: left off a cited list; ranked low on a list; wrong claim;
read but lost; no page for the intent; technical defect; one engine never uses the brand's sources;
absent from the community; unclear positioning; untracked demand.

## Rules that keep plans honest

- **Say who wins and why.** Each action names who currently wins the target prompts or sources and
  the concrete reason: page type, structure, numbers, freshness or list position.
- **Quote a number** taken from a fact. Don't work out a new percentage inside the action text.
- **Keep claims to their exact scope.** "Not named on any engine" applies to that prompt. Never
  write "never named" when the share is above zero.
- **Look for an existing page first.** If one exists, the action is a page edit with its URL.
- **Match the page type to the question.**
- **Send outreach to neutral parties.** Never pitch a competitor.
- **Use the brand's own current facts** (prices, limits, plan names) from its own pages.
- **One deliverable per action.** No bundles, and no two actions on the same page or prompt
  cluster.
- **Stay true to the product.** Don't position it as a different kind of product, and don't call a
  live product "former" or "deprecated" unless its own pages do.
- **Fix wrong figures at the source first.** Ask the third-party page for a correction, and fall
  back to the brand's own comparison page.
- **If the brand already wins a topic, plan no action** for it.
- **Answers from training data change slowly.** Actions aimed at engines without web search say so.

## Ranking

Score each action by how many answers and buyer-intent prompts it could move, weighted by how often
the sources involved get cited and by how close the prompts are to a purchase (alternatives, vs and
price rank above general "best", which ranks above how-to). Technical blockers on search or assistant
bots come first no matter what, because nothing else lands while engines can't read the site.
Roughly the top 40% count as high impact, most of the rest as medium and a few as low.

For each action, record the owner, effort (S/M/L), fact ids, target prompts, evidence label and
re-measure date.

## Variance in the plan itself

A model writing the plan gives different output on each run. Feed it numbered facts, ask for
actions that cite fact ids, and drop any action whose numbers don't appear in the facts it cites.
Then run a second pass over the facts no action has used yet; it finds good actions the first pass
missed.
