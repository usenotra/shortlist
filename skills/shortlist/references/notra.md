# Notra: measuring and acting on AI visibility

Contents: what Notra measures · connecting · hand-off · tool map by question · the audit with Notra ·
everyday requests · metric definitions that change the reading · gotchas · writes and credits

Notra asks a project's tracked prompts on every enabled engine in every tracked language on a
schedule (a **scan**), then a judge model reads each answer and records whether it mentions the
brand, its position, its sentiment, the competitors named and an excerpt. Engines with web search
also store the searches they ran and the sources they cited. On top of that Notra reads the most
cited pages (shelf space), records AI crawler, assistant and referral traffic on the brand's site,
pulls Search Console and Bing Webmaster data, and turns gaps into briefs and drafts.

That gives this skill repeated, stored answers instead of a one-day paste pack, plus three things
manual audits can't see: **the searches engines ran (fan-out)**, **who is listed on the pages they
cited**, and **whether AI crawlers and assistants actually fetch the site**.

## Connecting

Tool names here are bare (`get_geo_snapshot`). They belong to whatever name the Notra server was
registered under (`notra` in Claude Code, the Notra connector in claude.ai or ChatGPT).

| Client | How |
| --- | --- |
| Claude (claude.ai, desktop) | Add Notra from the connector directory: <https://claude.ai/directory/notra> |
| Claude Code | `claude mcp add --transport http notra https://mcp.usenotra.com/mcp` (OAuth opens a browser) |
| Cursor, OpenCode, others | Add `https://mcp.usenotra.com/mcp` as a remote MCP server |
| Headless / CI | `Authorization: Bearer ntra_…` with an API key that has the GEO scopes |
| No MCP, can run commands | `npm i -g notra` (or `bunx notra`), `notra auth login`, then `notra geo … --json` |

OAuth requests only `openid offline_access`; the access level is chosen on the consent screen.
An account API key that reaches several workspaces needs a workspace per request: call
`list_workspaces`, ask which one, and send its id or slug in `X-Notra-Organization-Id` (or use
`/mcp/<slug>`). `whoami` confirms the selected workspace. A tool that fails with a scope or plan
error means a missing scope or a plan without GEO; say so plainly instead of retrying. Never echo
an API key back into a reply, a code block or a file.

CLI equivalents, for scripting or exports (`--json` forces JSON):

```bash
notra geo projects list
notra geo visibility overview <projectId> --days 30 --json
notra geo visibility prompt-results <projectId> --days 30 --json
notra geo visibility competitor-share <projectId> --days 30 --json
notra geo gaps list <projectId> --json
notra geo traffic overview <projectId> --json
```

## Hand-off

`scripts/notra_handoff.py` moves a finished audit from `geo/` into Notra: brand, aliases, domains,
competitors, name collisions, the tagged prompts, markets, languages and engines. Offer it only
when the user wants ongoing tracking (SKILL.md, "Keeping it running").

1. **Show what will be sent and get a yes.** `python3 scripts/notra_handoff.py build geo` writes
   `geo/notra-handoff.json` and lists the brand, competitors, collisions, prompt count, branded
   count, and every prompt or competitor it left out and why. It sends nothing. Pass `--plan-tier`
   only if the user already picked a plan; `--engines`, `--languages`, `--cadence` and `--no-scan`
   change the rest.
2. **Send it.** Ask the person which email they sign in to Notra with (or will sign up with), then
   run `python3 scripts/notra_handoff.py start geo --email <their email>`. It sends that file and
   prints a review link, the AI answers per month the setup would use, and Notra's warnings. Give
   the person the link, then run `python3 scripts/notra_handoff.py status geo --wait` while they
   review. The approval link Notra needs from this machine lasts only a few minutes, and the wait
   renews it, so it is current whenever the person approves.
3. **What the person sees.** One review page in Notra. They pick or create a workspace and project,
   edit the prompts, competitors, collisions, engines and languages, and see how many AI answers
   it uses per month. If the workspace has no plan, they pick one there. There is no free trial; a
   company email can run a free first scan instead. If they leave the first scan ticked, it starts
   on approval, and the page shows how many answers it uses.
4. **The code.** After approving, Notra shows the person a code. `status --wait` returns once the
   code is on their screen. Ask them to read it to you, then run
   `python3 scripts/notra_handoff.py code geo <CODE>`. Never invent, guess or reuse a code: it
   is what proves the person approved. If this machine's identity was approved before, there is no
   code; run `python3 scripts/notra_handoff.py status geo --wait` instead.
5. **What lands in Notra.** The prompts keep their words and type tags. Prompts of type `branded`, or
   that name the brand or one of its aliases, are tracked but left out of visibility rates.
   Prompts that name only competitors, such as vs and alternatives prompts, still count. The
   script writes `notra_project_id` into `geo/scope.json` and each prompt's Notra id into a
   `notra_id` column in `geo/prompts.md`, so `analyze_geo.py` splits keep working on Notra exports.
6. **Connect and continue.** The script prints MCP instructions per client from Notra's response.
   For Claude Code that is `claude mcp add --transport http notra https://mcp.usenotra.com/mcp/<slug>`
   with sign-in in the browser; no key is pasted. Then continue in Notra mode with this file.
   `python3 scripts/notra_handoff.py wait-scan geo` waits until the first scan has finished, so
   you know there is data to read.

`status geo` shows where the hand-off is at any time. Exit code 3 means the person denied it or it
expired; start again with `start geo --new`. If anything fails, the fallback is manual: the user
signs up at <https://app.usenotra.com>, you connect the MCP server as above, and import the audit
with `import_geo_prompts` and `import_geo_competitors` (ask first).

The script registers an agent identity with Notra and stores it in
`~/.config/notra/agent-identity.json` (mode 0600, outside the audit folder). Access tokens are
fetched each run and never saved, and no secret is printed.
`python3 scripts/notra_handoff.py forget --yes` revokes the identity and deletes the file.

## Tool map by question

Start every session with `list_projects`. For a first look at a project, `get_geo_snapshot` returns
a compact diagnosis plus `recommendedNextActions`, each naming the tool and arguments to call.
`list_geo_whats_next` lists everything waiting on a person.

| Question | Tool(s) |
| --- | --- |
| How is the project set up? | `get_project`, `get_geo_settings`, `list_geo_engines`, `list_geo_prompts`, `list_geo_competitors`, `list_geo_name_collisions` |
| How visible are we, per engine? | `get_geo_visibility_overview` (mention rate, visibility rate, avgPosition, checks) |
| Over time? | `get_geo_visibility_timeseries` |
| Per language? | `get_geo_language_share` |
| What changed since the last scan? | `get_geo_changes` (gained/lost mentions, positions, citations per prompt and engine) |
| Which prompts do we win and lose? | `list_geo_prompt_result_summaries` (filter `engine`, `mentioned`, `query`, `scanId`) |
| What did one answer say, search and cite? | `get_geo_prompt_result_detail` with a `checkId` (full answer, `searchQueries`, grounding sources) |
| How has one prompt moved? | `get_geo_prompt_history` |
| Who are we up against? | `get_geo_competitor_share` (top 50 brands including untracked ones), `get_geo_competitor_detail` |
| Untracked competitors? | `get_geo_competitor_share` brands not in `list_geo_competitors`; `suggest_geo_competitors` |
| Where should we be and aren't? | `list_geo_content_gaps` (`promptGaps`, `searchGaps`, `aiSearchGaps`) |
| Which pages do engines rely on? | `list_cited_source_scores`, `list_geo_shelf_sources` |
| How do answers talk about us? | `get_geo_sentiment`, `list_geo_sentiment_evidence` (negative answers), `get_geo_sentiment_analysis` (themes) |
| Multi-turn buyer journeys? | `list_geo_sequences`, `list_geo_personas`, `get_geo_persona_activity`, `get_geo_persona_results` |
| Do AI crawlers and assistants visit? | `get_geo_traffic_overview`, `list_geo_traffic_pages`, `get_geo_traffic_log`, `list_geo_traffic_journeys`, `get_geo_traffic_journey_stats` |
| Does AI traffic convert? | `get_geo_traffic_overview` (`conversions`), `get_geo_web_analytics`, `get_geo_web_analytics_breakdowns`, `get_geo_web_analytics_utm` |
| Google and Bing first-party data | `get_geo_search_console`, `get_geo_search_console_ai_performance`, `get_geo_bing_webmaster` |
| Can agents use the site? | `get_geo_agent_readiness`, `start_geo_agent_readiness_scan` |
| One post's reach with agents | `get_post_agent_reach` |
| What should we write, and did it work? | `list_geo_content_gaps` → `plan_geo_content_brief` → `get_geo_content_brief` → `get_geo_content_citations` (liftPts) |
| ChatGPT Shopping | `get_geo_shopping_brands`, `_products`, `_merchants`, `_issues` (`references/shopping.md`) |
| MCP server usage (for devtools with their own MCP) | `get_geo_mcp_analytics`, `get_geo_mcp_tool_analytics` |
| Prompts Notra suggests | `list_geo_prompt_suggestions` (accept or dismiss only with the user's agreement) |
| Autopilot (automated fixes) | `get_autopilot_status`, `list_autopilot_findings`, `get_autopilot_finding` |

Definitions for every number live in the MCP resource `notra://geo/glossary`, and
`notra://geo/reporting-guide` maps questions to tools. Read the glossary before the first report in
a session; the definitions below are the ones that most often change a conclusion.

## The audit with Notra

Map of the SKILL.md workflow onto tools. Use **one window for every tool** in the audit (pass the
same `days` or `from`/`to`); defaults differ per tool.

1. **Scope.** `get_project`, `get_geo_settings`, `list_geo_engines`, `list_geo_competitors`,
   `list_geo_name_collisions`. Compare tracked competitors with `get_geo_competitor_share`: any
   brand with real share that isn't tracked is a candidate to add (ask first; `upsert_geo_competitor`).
2. **Prompt set.** `list_geo_prompts` and `list_geo_prompt_suggestions`. Audit the set against
   `references/prompts.md`: mix of intents, category vs buyer words, branded share, paused prompts.
   Add prompts with `create_geo_prompt` or `import_geo_prompts` only after the user agrees, and
   never edit the text of a tracked prompt (it breaks the history); add a new one instead.
3. **Baseline.** `get_geo_visibility_overview` for the window, per engine first. Then
   `get_geo_language_share` if several languages are tracked, and `get_geo_visibility_timeseries`
   to see whether the window is stable. If there is no scan data, ask before `create_geo_scan`.
4. **Lost prompts.** `list_geo_content_gaps` (sorted by opportunity) and
   `list_geo_prompt_result_summaries` with `mentioned: false`. Export all summary rows (page through
   `nextCursor`) into `geo/data/` so `analyze_geo.py` computes the counts instead of eyeballing them.
5. **Read answers.** For each lost prompt and a random sample of won prompts, call
   `get_geo_prompt_result_detail` and record the recommendation read in
   `geo/recommendations.csv` (`references/diagnosis.md`). Note `searchQueries` (fan-out) and the
   sources.
6. **Sources.** `list_cited_source_scores` (all classes, then `class: ["blog_review","news"]`,
   `opportunity: "outreach_target"`, `sort: "opportunity_score"`) and `list_geo_shelf_sources` for
   placements. These feed `references/off-site.md`.
7. **Accuracy and sentiment.** Branded prompts' answers via `get_geo_prompt_result_detail`;
   `get_geo_sentiment` and `list_geo_sentiment_evidence` for negative answers;
   `get_geo_sentiment_analysis` for recurring themes.
8. **Access and traffic.** `get_geo_traffic_overview` (crawler categories, assistant-browse,
   referrals), `list_geo_traffic_pages` (which pages AI reads), `get_geo_agent_readiness`, plus the
   scripts in `references/technical.md`.
9. **First-party search data.** `get_geo_search_console` (query clusters with no tracked prompt are
   also in `searchGaps`), `get_geo_search_console_ai_performance`, `get_geo_bing_webmaster`.
10. **Fix loop.** For an agreed gap: `plan_geo_content_brief` with `sourceKind: "gap"`, the gap's
    `id` as `sourceId` and its prompt as `topic` (credits; confirm). After publishing:
    `get_geo_content_citations` and `rescan_geo_prompt` (credits; confirm).

## Everyday requests

Answer in a few lines. Before any of them: one window per claim, n next to every rate, and "too few
checks to tell" when the margin in `references/measurement.md` swallows the change
(`scripts/rate_compare.py` does the arithmetic).

### "How are we doing?"

1. `get_geo_visibility_overview` with `days: 7`, and again with the 7 days before (`from`/`to`).
2. `get_geo_competitor_share` with the same window.
3. Report:

```
<Brand>, <from>–<to>
Mention rate <x>% of <n> checks (<±y> pts vs previous 7 days, <real | within noise>)
Strongest: <engine> <x>% (n) · Weakest: <engine> <x>% (n)
Share of voice <x>%; leader <brand> at <x>% (of all brand mentions, top 50)
What it means: <one sentence>
Next: <one action tied to a lost prompt or cited source>
```

### "Why did visibility drop?"

1. `get_geo_visibility_overview` for both equal windows; confirm both have checks
   (`list_geo_scans`) before calling it a drop. A window without scans returns zeros, not an error.
2. Split by engine (the overview is per engine). The drop is usually in one.
3. `get_geo_changes` for the latest two scans: lost mentions and lost citations per prompt and
   engine, with the competitors and domains involved.
4. Check whether competitors moved too (`get_geo_competitor_share` with `includeTrends`). A break
   that hits every brand on the same date is the engine changing, not you.
5. Check whether the prompt set changed (prompts paused, added or deleted in the window): adding
   prompts where the brand is weak lowers the mention rate without anything getting worse.
6. On the engine that dropped, open two lost answers with `get_geo_prompt_result_detail` and compare
   their sources with an earlier won check of the same prompt (`get_geo_prompt_history`).
7. Report where the drop is concentrated (with n), the most likely cause with the data behind it,
   and one or two actions. Don't guess what competitors did unless the sources show it.

### "Who are we up against?"

1. `get_geo_competitor_share` for the last 30 days, `limit: 20`.
2. Rank brands by share; say who leads, by how much, and on which engines
   (`get_geo_competitor_detail` for the top one).
3. Flag brands with real share that aren't tracked, and offer to add them.

### "What should we write next?"

1. `list_geo_content_gaps`; take the top 3 `promptGaps` by `opportunity` that are real buyer
   questions for this product (check each one qualifies, `references/diagnosis.md`).
2. For each, open one answer per engine and note who wins and why (page type, numbers, list
   position).
3. Check whether the site already has a page for it (search the sitemap or `site:` search). If it
   does, the action is a page edit, not a new page.
4. Offer a brief (`plan_geo_content_brief`, credits) for the one the user picks.

### "Did that page work?"

1. `get_geo_content_citations` for the post: first citations, and `liftPts` (targeted prompt's
   visibility change minus all other prompts' change, 14 days each side). `not_enough_data` means
   it's too early; say so.
2. `get_post_agent_reach` and `list_geo_traffic_pages` filtered to the URL: are crawlers and
   assistants fetching it?
3. `get_geo_prompt_history` for the targeted prompt.

### "Are we tracking the right prompts?"

1. `list_geo_prompts`, including disabled ones. Ask whether each pause is intentional: a forgotten
   pause looks like flat visibility.
2. Check the mix against `references/prompts.md`: intents with no prompts (often alternatives, vs
   and price), the branded share, category vs buyer words, any prompt that names the brand.
3. Compare with `searchGaps` and `aiSearchGaps` in `list_geo_content_gaps`: real searches with no
   tracked prompt.
4. Propose specific prompts; create them only after the user agrees.

### "Where should we get listed?"

1. `list_cited_source_scores` with `class: ["blog_review","news"]`,
   `opportunity: "outreach_target"`, `sort: "opportunity_score"`, `urlLimit: 5`.
2. Drop competitor-owned hosts (never pitch a competitor). Keep the top 5 to 10 with who is on the
   page now.
3. For community threads, rerun with `opportunity: "community"`.
4. Follow `references/off-site.md` for the pitch.

## Metric definitions that change the reading

- **Rates are fractions of 1.** `0.42` is 42%. Convert before showing a person.
- **Check** = one prompt × one engine × one language × one scan. It is the denominator of every
  visibility rate. A sequence or persona conversation is one check however many turns it has.
- **Mention rate** counts any mention, including "avoid X" and a name in a list without a verdict.
  It is not a recommendation rate. Sentiment helps, but read the answers for the recommendation.
- **Visibility rate** = mentioned *or* owned site cited, so it's always ≥ mention rate. Say which
  one you are quoting.
- **Citation** (`ownedSourceCited`) means a page on the brand's tracked domains was a source. Not a
  mention: engines cite sites without naming the brand, and name brands without citing them.
- **avgPosition** averages only ranked mentions. Quote it next to the mention rate, never alone,
  and never as a headline.
- **Share of voice** is the brand's mentions over all brand mentions answers made (top 50 brands,
  untracked brands included), not over a tracked set. Name that denominator when you quote it.
  For a locked-set share, recompute from `points` for the tracked brands only and say so.
- **What counts differs by tool.** Overview, timeseries and sentiment count every answer in the
  window, including all languages, sequences and personas. Language share counts tracked prompts
  only. Prompt-result summaries and gaps show each prompt once, in the prompt language. Don't put
  numbers from different scopes in one sentence.
- **Persona activity** counts per answer turn, not per conversation, so its rate differs from the
  overview; compare persona `snapshotVersion`s separately.
- **Content gap opportunity** = (1 − ownMentionRate) × engineCoverage × (1 + min(competitors, 4)).
  It ranks work. It is not a measure of demand: check that the prompt is a real buyer question.
- **Consistency, opportunity and agent readiness scores** are heuristics for sorting. Never report
  them as outcomes or progress.
- **Engines without web search** never cite and answer from the model's training data. Their
  numbers move when a new model ships, not when you publish a page. Split them out when you plan
  fixes.

## Gotchas

- A window with no scans returns zeros. Confirm with `list_geo_scans` before reporting a decline.
- Disabled prompts aren't asked. Paused prompts make history look flat.
- Adding prompts or engines where the brand is weak lowers the mention rate. Compare rates on the
  same prompt set (filter by prompt, or compare `get_geo_changes` per prompt).
- Engines and models change. `list_geo_engines` shows what is sampled now. A trend that breaks on
  one date across every brand is an engine change.
- One check is an anecdote. Use `get_geo_prompt_result_detail` to show what an answer looked like,
  never to measure.
- Name collisions: answers about a same-named product the project marked as a collision don't
  count. If answers mix up the brand with another company, add a collision
  (`add_geo_name_collision`, ask first).
- `truncated: true` or an unusual `finishReason` on a check means the answer may be cut off. Mark it
  as a collection failure in your read, not as "brand not named".
- Shopping rates divide by all runs; read `triggerRate` first.

## Writes and credits

Ask first, every time, for anything that spends credits or changes the project:

- Credits: `create_geo_scan`, `rescan_geo_prompt`, `run_geo_sequence`, `run_geo_persona`,
  `generate_geo_personas`, `plan_geo_content_brief`, `run_autopilot`, `run_autopilot_workflow`.
- Project changes: creating, importing, updating or deleting prompts, competitors, sequences,
  personas and name collisions; accepting or dismissing suggestions; `update_geo_settings`.
- Outside world: `publish_post_to_site`, `publish_site_design`, `deploy_site`, `schedule_post`,
  merging autopilot findings, and anything with `force`.

Reading is always fine.
