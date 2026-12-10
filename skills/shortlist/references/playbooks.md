# Playbooks

Last reviewed: 2026-12-10. Built from Notra's published playbooks, data pages and blog posts.

Contents: plays for every vertical · software and B2B SaaS · developer tools · AI startups ·
e-commerce · agencies · local businesses · procedure: first 30 days · procedure: win a prompt ·
procedure: report influence when traffic stays flat

Use this file at audit step 9, once the diagnosis shows which prompts the brand loses and why. Pick
only the plays the facts support. Every play still has to pass the evidence gate in `actions.md`:
run it when the brand's own answers, sources or logs point to it, and drop it otherwise.

Each vertical says when it applies, what to set up, which plays to run, what to measure and which
audit step and Notra tools it uses. The three procedures at the end apply to every vertical.

Company results quoted here are what those companies said about themselves. Label them *Published
(company-reported)* and never present them as an expected result. Notra data ids (D3, L4 and so on)
point to `evidence.md`, "Notra data".

Sources: Notra docs playbooks (<https://www.usenotra.com/docs/playbooks/software-companies>,
<https://www.usenotra.com/docs/playbooks/developer-tools>,
<https://www.usenotra.com/docs/playbooks/ecommerce>, <https://www.usenotra.com/docs/playbooks/agencies>,
<https://www.usenotra.com/docs/playbooks/first-30-days>,
<https://www.usenotra.com/docs/playbooks/win-a-prompt>), website playbooks updated November 2026
(<https://www.usenotra.com/playbooks/b2b-saas>, <https://www.usenotra.com/playbooks/developer-tools>,
<https://www.usenotra.com/playbooks/ai-startups>) and industry guides
(<https://www.usenotra.com/seo-for-hotels>, <https://www.usenotra.com/seo-for-local-businesses>).

## Plays for every vertical

These hold in every Notra playbook and in Notra's own data. Treat them as the default plan and let
the vertical sections add to it.

| Play | Audit step | Notra tools |
| --- | --- | --- |
| Track buyer prompts, not brand prompts. Cover problem, category and comparison intents, each with a buyer detail (team size, stack, budget, location) | 1 | `list_geo_prompts`, `list_geo_prompt_suggestions`, `import_geo_prompts` |
| Lock the prompt set before the first report. Changing prompts changes the numbers | 1, 11 | `list_geo_prompts` |
| Report per engine. In November 2026 AI Overviews cited YouTube in 44% to 70% of answers and the ChatGPT app in 0% (D3) | 2, 3 | `get_geo_visibility_overview` |
| Find the pages engines cite, then work three fronts: owned pages, the comparison and "best X" pages in the category and the communities each engine leans on. Tracked brands were named in 28% of answers and had their own site cited in 7.7% (D2) | 4, 10 | `list_cited_source_scores`, `list_geo_shelf_sources` |
| Put prices, limits and comparisons as text in server-rendered HTML, not behind JavaScript or a click | 6 | `get_geo_agent_readiness`, `scripts/site_check.py` |
| Ask buyers which AI tool and which prompt sent them (`measurement.md`, "First-party data") | 2, 11 | `get_geo_web_analytics` |
| Re-measure once, 2 to 4 weeks after the fixes ship; recurring checks belong in Notra | 11 | `get_geo_changes`, `rescan_geo_prompt` |

## Software and B2B SaaS

**When it applies:** buyers build a vendor shortlist before they talk to sales, and prompts look like
"best X for Y", "X vs Y" or "alternatives to X".

**Set up (steps 0 and 1)**

- Prompts in three intents, each with a buyer detail: problem ("how do i automate release notes"),
  category ("best changelog tools for startups") and comparison ("globex alternatives").
- Competitors: the direct ones plus the indirect ones buyers weigh, such as spreadsheets or an
  in-house build. In Notra mark those as **Indirect** (`upsert_geo_competitor`, ask first).
- One persona per buying role, such as engineering lead and founder (`generate_geo_personas`, spends
  credits).
- Connect Search Console so prompt suggestions come from queries the site already ranks for
  (`get_geo_search_console`).

**Plays**

1. **Measure the dark funnel first.** Add AI tools and a required free-text "which prompt" field to
   signup and demo forms, segment `chatgpt.com` referrals and track a fixed prompt set by buyer
   stage. Step 2.
2. **Pick one category to win first.** List the URLs engines cite for it today and the content types
   the site's SEO skipped. Steps 4 and 9 (`list_cited_source_scores`).
3. **One page per buyer segment.** "X for small businesses", "best X for [industry]", "X vs Y",
   "free X alternative". Answers reward the page that fits the exact question. Step 10
   (`content.md`, "Page patterns"; `plan_geo_content_brief`).
4. **Comparison and alternatives pages written by hand.** Honest, specific and with the cases where
   the competitor fits better. Step 10.
5. **Get onto the "best X" lists engines cite.** Find cited articles that leave the brand out and
   offer the author a ready-to-publish section or an update, not a link request. Steps 4 and 10
   (`list_geo_shelf_sources`, `off-site.md`).
6. **Keep docs and pricing current.** Assistants fetch them live: on usenotra.com ChatGPT-User fetched
   `/pricing` 172 times in 90 days (L5). Step 6 (`list_geo_traffic_pages`).
7. **Run Reddit and YouTube as a weekly program** for the engines that cite them (D3): replies from
   real staff with the affiliation stated. One-off stunts don't move citations. Step 10
   (`off-site.md`).
8. **Refresh on a trigger.** Update a page when its facts change or its clicks drop (one company used
   a 15% to 20% drop in Search Console). Change the date only with the content (`content.md`,
   "Keeping it true").

**Measure:** share of voice on category prompts against the locked set
(`get_geo_competitor_share`); named first on comparison prompts, reported beside mention rate
(D8: Auth0 named in 68% and first in 11%); AI referrals reaching `/signup` or `/pricing`
(`get_geo_traffic_overview`, `conversions`); self-reported AI signups.

**Published results (company-reported):** Ramp went from 3.2% to 22.2% AI visibility in accounts
payable after building a page per company size. Webflow reported 8% of new signups from AI, up from
2%, and a 58% lift in AI visits from question headings against control pages; its llms.txt test
showed no significant lift. Docebo found 12.7% of high-intent leads came through AI (Q3 2025).
Source: <https://www.usenotra.com/playbooks/b2b-saas>. The same page lists FAQ schema and conversion
multipliers. Schema is not a citation lever, and conversion multipliers stay out of business cases
(`evidence.md`, Myths).

## Developer tools

**When it applies:** developers pick the product inside a coding agent or ask ChatGPT which library
or API to use. Coding agents then read the docs and may install the product without asking. Run it
with `devtools.md` (step 7).

**Set up**

- Prompts written the way a developer types into an agent: "how do i add rate limiting to a next.js
  api route". Never "this app".
- Engines: the main chat engines, then the coding-agent engines Notra adds on request
  (`list_geo_engines`).
- Install the tracker on the docs site as well as the marketing site and add the docs domain under
  **Tracked domains**.

**Plays**

1. **Measure with first-party data.** Ask at signup which AI tool and prompt sent the user, and read
   AI referrers and crawler logs, because many AI visits land as direct traffic. Step 2.
2. **Win problem prompts, not only category prompts.** Eight engines named PostHog in 8 of 8 answers
   for "best product analytics" and in 4 of 8 for session replay (D11, *Sampled*). Write one page per
   problem, in the buyer's words. Steps 1 and 10.
3. **Publish the definitive page** on questions competitors answer poorly: original data, benchmarks
   and code, the answer in the first sentence. Step 10.
4. **Make docs machine-readable.** Server-rendered HTML, Markdown twins and llms.txt for agents
   (`markdown.md`). Claude Code asked for Markdown in 98.5% of its requests to usenotra.com (L4). It
   won't move chat answers. Step 6 (`scripts/check_markdown.py`).
5. **Give agents the whole product** (`devtools.md`, section 7). Step 7.
6. **Live where developers work:** integrations with AI app builders, open-source libraries useful on
   their own, real answers on Reddit, Hacker News, GitHub and Stack Overflow. No paid links. Step 10.
7. **Build on what models already know.** Open standards and familiar APIs get recommended more.
   Re-test the prompts whenever a new model ships.
8. **Collect agent feedback** through a feedback inbox or `feedback.md`.

**Measure:** mention rate on "how do i" prompts per engine, coding agents split out; which docs pages
coding agents fetch and their Markdown share (`list_geo_traffic_pages`); the routes agents take
through the docs (`list_geo_traffic_journeys`); for agent-first products, the share of new resources
agents create.

**Published results (company-reported):** Vercel reported 10% of new signups referred by ChatGPT in
June 2025, up from 1% six months earlier. PostHog reported 41x growth in LLM-referred traffic over 23
months. Neon reported more than 80% of databases created by AI agents (May 2025). Source:
<https://www.usenotra.com/playbooks/developer-tools>.

## AI startups

**When it applies:** a young company that training data barely knows, competing by name with older
rivals. Most of its answers will come from searched pages, not memory.

**Plays**

1. **Ask whether AI sent them,** on sales calls and in onboarding. One team saw about 10% of prospects
   mention ChatGPT and took that as the signal to start. Step 2.
2. **Map the questions buyers ask before choosing** and use them as both search keywords and
   prompts. Step 1.
3. **Diagnose every miss before writing:** no page, a weak page, a crawl problem or a third party
   winning. Rewrite weak pages before adding new ones. Step 3 (`diagnosis.md`, "Why each prompt
   lost").
4. **Sort every cited source four ways:** own it, claim it, earn it or contest it. Step 4.
5. **Win prompts one at a time** with the "win a prompt" procedure below. One focused page per lost
   intent. A template stamped across every prompt matches the pattern Google's scaled content abuse
   policy describes (`content.md`, "Templates that work until they don't").
6. **Honest comparison and alternatives pages** give engines a reason to name a new brand next to
   incumbents. Step 10.
7. **Run the pipeline with agents and a human editor.** Agents find gaps, draft pages and refresh
   pages whose data changed; a person checks every draft (`content.md`, review checklist).
8. **Give assistants a way to use the product:** an MCP server, an app in ChatGPT and an llms.txt on the
   developer docs, where coding agents read it (`markdown.md`). Don't expect it to change what
   assistants say about you.
9. **Smooth the noise.** Read rates over a rolling window (`measurement.md`, "Sampling").

**Measure:** non-branded mention and citation rates per engine (`get_geo_visibility_overview`),
AI-sourced signups or activated users, demo bookings from `chatgpt.com` referrals.

**Published results (company-reported):** Granola reported +4,600% monthly activated users from AI
search (Jan to Aug 2026). OpusClip reported brand visibility rising from 30% to 45% and +37% signups in
30 days. Source: <https://www.usenotra.com/playbooks/ai-startups>.

## E-commerce

**When it applies:** shoppers ask for products with constraints ("best running shoes for flat feet
under 150") and Google shows AI Overviews above the results. Run it with `shopping.md` (step 8).

**Set up**

- Keep Google AI Overview on beside the chat engines.
- Prompts at product level with real constraints: budget, use case, size, location.
- Competitors are brands, not retailers. Add product line names as synonyms.
- Track every language the store sells in (`get_geo_language_share`).

**Plays**

1. **Shelf space first.** Review sites, "best of" lists, Reddit threads and YouTube reviews shape
   most product recommendations. Work the cheapest wins first. Step 4 (`list_geo_shelf_sources`).
2. **Product and category pages state the facts engines compare** as text: price, materials, sizes,
   ratings. Step 6.
3. **Buying guides** in listicle or comparison format that answer the constrained question. Step 10.
4. **Identical product data** across the feed, the markup and the visible page. Step 8
   (`get_geo_shopping_issues`).

**Measure:** mention rate and position per engine, AI Overview first; results per language; AI
referrals reaching checkout (add `/checkout` as a conversion path). Product cards are a separate
signal from the answer text (`shopping.md`).

## Agencies

**When it applies:** one team runs GEO for several clients.

**Set up a client**

1. One project per client with its own brand, prompts, competitors and scan schedule, so data never
   mixes.
2. Import prompts and competitors by CSV (`import_geo_prompts`, `import_geo_competitors`).
3. Daily scans for active campaigns, weekly for retainers.
4. Install the tracker with the token bound to that client's project.

**Reporting:** lock each client's prompt set before the first report; report per engine, never one
blended number; build the monthly report on **What changed** (`get_geo_changes`); pull numbers
through the API or MCP with keys that have **GEO Access** only, so reporting tools can't touch
content.

**Workflow:** assign shelf tickets to each client's account manager. Give client stakeholders the
**Client** role, scoped to their projects. Source: <https://www.usenotra.com/docs/playbooks/agencies>.

## Local businesses and hospitality

**When it applies:** hotels, restaurants, trades and other businesses people find with "near me",
"in [town]" or specific questions.

**Plays**

1. Make name, address, phone and booking link identical on the site, the Business Profile and every
   directory or booking platform. Engines name the businesses their sources agree on. Step 10
   (`off-site.md`, "Consistent positioning").
2. Complete the Business Profile: the most precise primary category, services, hours, photos and
   service areas.
3. One page per service, room type, amenity or town served, with prices or ranges, rules and
   distances in text. Step 10.
4. Answer on the site the questions customers email about (parking, pets, late arrival, permits,
   call-out fees).
5. Reviews from every customer through normal channels, replies to all of them and no incentive tied
   to a positive review (`off-site.md`, "Review platforms").
6. Let OAI-SearchBot crawl the site. Step 6 (`scripts/check_robots.py`).

**Measure:** mention rate per engine on local prompts that carry constraints ("quiet hotel with spa
near the old town"). Sources: <https://www.usenotra.com/seo-for-hotels>,
<https://www.usenotra.com/seo-for-local-businesses>.

## Procedure: first 30 days

From <https://www.usenotra.com/docs/playbooks/first-30-days>. Each week builds on the one before, so
don't skip ahead to writing.

**Week 1: make the data trustworthy (steps 0 to 2)**

1. Open a few answers and list every name engines use for the brand: product names, abbreviations,
   the bare domain. Add each as an alias. Missing aliases are the most common reason a mention rate
   looks too low.
2. Complete the competitor list (`import_geo_competitors`, synonyms). Share of voice and gaps only see
   tracked competitors.
3. Pause prompts that name the brand or are too broad to ever mention it. Add the questions sales
   hears.
4. Pick the engines and languages where buyers are.
5. Install the tracker so crawler and referral data starts on day one.

**Week 2: find where you lose (steps 3 to 6)**

1. Read content gaps sorted by opportunity (`list_geo_content_gaps`).
2. In shelf space, note third-party pages that list competitors and not the brand
   (`list_geo_shelf_sources`).
3. Run agent readiness and fix the **Must do** items (`get_geo_agent_readiness`).
4. Pick five targets, mixing prompts to answer with owned pages and pages to get listed on.

**Week 3: ship (steps 9 and 10)**

1. Plan briefs for the top gaps (`plan_geo_content_brief`, spends credits) and publish the reviewed
   drafts. Add real statistics, named quotes and cited sources because they make the page specific
   and quotable. Don't promise a lift from them.
2. Update existing pages as well as writing new ones, and change the date only with the content.
3. Open shelf tickets with owners and due dates.
4. Check that crawlers visit the new pages (`get_post_agent_reach`, `list_geo_traffic_pages`).

**Week 4: measure (step 11)**

1. Read **What changed** to see which prompts moved (`get_geo_changes`).
2. Compare share of voice with week 1 on the same prompt set (`scripts/rate_compare.py`).
3. Repeat with the next five targets.

Judge new content by crawler visits first and mentions second (`measurement.md`, "Comparing before
and after").

## Procedure: win a prompt you are losing

From <https://www.usenotra.com/docs/playbooks/win-a-prompt>. Pick one prompt with a high opportunity
score where engines recommend competitors and not the brand, and work it end to end before starting
the next.

1. **Read the answers.** Per engine, note which brands it recommends, in what order and why
   (`get_geo_prompt_result_detail`). The reasons engines give are the content brief. Step 3.
2. **Read the citations** the grounded engines built the answer from. Step 4.
3. **Get on the shelf.** Open a ticket for each cited third-party page that lists competitors and not
   the brand. Step 10 (`off-site.md`).
4. **Publish your own answer** in the format engines already cite for this prompt: comparison,
   listicle or guide. Answer the prompt directly and add specific statistics, quotes from named
   people and links to sources. Don't quote expected lift figures (`evidence.md`, Myths). Step 10.
5. **Make it readable for agents.** Run agent readiness and confirm that crawlers and assistants fetch
   the new page. Step 6.
6. **Measure.** Over the next scans watch **Gained mention** and **Citation gained** on this prompt
   (`get_geo_changes`, `get_geo_content_citations`). Compare equal windows with
   `scripts/rate_compare.py` before calling it a win. Step 11.

## Procedure: report influence when traffic stays flat

From <https://www.usenotra.com/blog/how-to-measure-ai-assistant-influence-when-traffic-stays-flat>.
Flat traffic can mean three things: engines don't name the brand, engines name it and buyers don't
click, or buyers click and analytics files the visit elsewhere. Only the answers show the second
case.

This is a view the user reviews each week themselves. Don't schedule it (`SKILL.md`, ground rule 10).

| Row | Source |
| --- | --- |
| Mention rate per engine | Scans (`get_geo_visibility_overview`) |
| Share of voice against the top 3 competitors | Scans (`get_geo_competitor_share`) |
| Own pages cited in answers | Scans (`list_cited_source_scores`) |
| Live-answer fetches (ChatGPT-User, Claude-User) | AI traffic (`get_geo_traffic_overview`) |
| AI referral sessions and key events | Analytics: GA4 AI Assistant channel, `chatgpt.com` source |
| Self-reported "AI assistant" signups | Signup or demo form |
| Top 3 prompts the brand is missing from | `list_geo_content_gaps` |

Read the rows together:

| What you see | Likely meaning | Next step |
| --- | --- | --- |
| Mention rate up, referrals flat | Buyers see the brand and don't click | Watch direct and branded search, add a self-report field |
| Live-answer fetches up, mention rate flat | Engines read the pages and name someone else | Compare the pages fetched with the pages cited |
| Competitor share of voice up, the brand's down | The brand is dropping out of shortlists | Prioritize the prompts it misses |
| Referrals up, mention rate flat | A few prompts or pages send most clicks | Find the cited pages behind them and keep them current |
| Only training crawls rising | Not a buyer signal | Don't report it as visibility |

Never count a crawler fetch as a citation. GA4's AI Assistant channel is a floor
(`measurement.md`, "First-party data").
