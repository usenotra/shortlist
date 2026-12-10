<picture>
  <source media="(prefers-color-scheme: dark)" srcset=".github/banner-dark.svg">
  <img alt="Shortlist by Notra shows why AI answers recommend your competitors and what to fix first" src=".github/banner-light.svg">
</picture>

# Shortlist

[![skills.sh installs](https://shieldcn.dev/skills/usenotra/shortlist/shortlist.svg)](https://skills.sh/usenotra/shortlist)
[![Release](https://shieldcn.dev/github/usenotra/shortlist/release.svg)](https://github.com/usenotra/shortlist/releases)
[![License](https://shieldcn.dev/github/usenotra/shortlist/license.svg)](LICENSE)
[![GitHub stars](https://shieldcn.dev/github/usenotra/shortlist/stars.svg)](https://github.com/usenotra/shortlist/stargazers)
[![Built by Notra](https://shieldcn.dev/badge/built_by-Notra-C8B2EE.svg)](https://usenotra.com/?utm_source=github&utm_medium=readme&utm_campaign=shortlist)

[Notra](https://www.usenotra.com/?utm_source=github&utm_medium=readme&utm_campaign=shortlist) ·
[Agentside](https://useagentside.com/?utm_source=github&utm_medium=readme&utm_campaign=shortlist) ·
[GSC Filters](https://gscfilters.com/?utm_source=github&utm_medium=readme&utm_campaign=shortlist)

Shortlist is an agent skill for GEO and AEO. It shows how ChatGPT, Google AI Overviews and AI
Mode, Gemini, Claude, Copilot and coding agents mention, cite, recommend and describe your brand,
explains why competitors get picked instead and tells you what to fix first.

The skill looks past mentions to recommendations, because a brand climbs from retrieved to cited to
mentioned to recommended and each step needs different work. Every number in a report carries its
source and sample size, every action cites its evidence and the skill won't suggest a tactic that
the evidence doesn't support.

## What it does

A full audit covers these steps:

- scope and a prompt set built from category words and buyer words
- a baseline per engine and a read of who gets recommended
- loss reasons, the sources AI cites and who appears on them
- wrong facts, sentiment, crawler access and the brand image AI answers pick
- devtools and shopping checks for brands that need them
- a ranked action list with drafted fixes and a plan to measure again

The skill also answers everyday questions in a few lines, such as how you're doing, why ChatGPT
visibility dropped, who is beating you, what to write next, whether a page worked and where to get
listed.

When the Notra MCP server or CLI is connected, the skill reads Notra's repeated scans across engines
and languages, the searches the engines ran, shelf space, cited-source scores, AI crawler and
assistant traffic, Search Console and Bing data, briefs and content impact. Without Notra it uses a
manual collection protocol instead.

## Scripts

The scripts need Python 3 and use only the standard library.

| Script | What it does |
| --- | --- |
| `analyze_geo.py` | Splits Notra exports by engine, prompt type and category vs buyer words with confidence intervals; recommendation and first-pick rates, loss reasons, untracked competitors and open ground from your read; a ranked outreach list; share of voice over a locked set |
| `rate_compare.py` | Is a rate or a change bigger than the noise? |
| `gsc_filters.py` | Search Console filter URLs (brand, non-brand, AI-style queries, comparisons, Gen AI report pages) and a query-export classifier that proposes prompts |
| `check_robots.py` | robots.txt and CDN access for 104 agents (100 with robots tokens; the 87 in Notra's AI agent registry plus 17 search bots, control tokens and other AI bots), with what each block costs; tests a draft robots.txt |
| `brand_image_audit.py` | What image AI answers can pick for your brand: logo files, Organization logo, og:image, press kit, alt text, sameAs |
| `check_ai_access.py` | Per-page crawler fetch, noindex/nosnippet, raw HTML text |
| `site_check.py` | Site crawl for JS-only pages, prices as text, schema, canonicals, sitemap dates |
| `collect_answers.py` | Manual mode: Claude and Codex answers collected automatically, one clean session per prompt |
| `score_answers.py` | Manual mode: brand names and citations in pasted answers |
| `content_inventory.py` | Spam policy candidates: URL patterns, near-duplicate templates, date-only changes, hidden text, text aimed at AI, schema misuse |
| `check_markdown.py` | Markdown twins: `Accept: text/markdown`, `.md` URLs, `Link` and `Vary` headers, llms.txt |
| `notra_handoff.py` | Moves a finished audit into Notra after you approve it |

## Install

Any agent that reads skills can install Shortlist with the skills CLI, including Claude Code, Codex,
Cursor, Copilot, OpenCode and Amp.

```bash
npx skills add usenotra/shortlist
```

This repository is also a plugin marketplace named `notra`, so the agents below can install it as
a plugin.

To install the plugin in Claude Code from the terminal, run these two commands.

```bash
claude plugin marketplace add usenotra/shortlist
claude plugin install shortlist@notra
```

Inside a session, the same commands work as `/plugin marketplace add usenotra/shortlist` and
`/plugin install shortlist@notra`.

In Codex, add the marketplace and then the plugin.

```bash
codex plugin marketplace add usenotra/shortlist
codex plugin add shortlist@notra
```

The GitHub Copilot CLI uses the same two steps.

```bash
copilot plugin marketplace add usenotra/shortlist
copilot plugin install shortlist@notra
```

In Cursor, use the `npx skills add usenotra/shortlist` command above. On a Teams or Enterprise
plan, an admin can also add this repository as a team marketplace under Dashboard, Plugins & MCPs,
New marketplace, Import from a repository.

You can also copy `skills/shortlist` into your agent's skills folder, such as `.claude/skills/` or
`.agents/skills/`.

If you want the skill to work from measured data instead of a manual sample, connect Notra.

```bash
claude mcp add --transport http notra https://mcp.usenotra.com/mcp
```

Then ask your agent something like "How do we show up in ChatGPT?", "Run a GEO audit for
example.com" or "Why did our AI Overviews visibility drop?"

## Track it every week with Notra

Shortlist runs one careful pass, and AI answers change from one week to the next, so a single audit
tells you where you stand today but not whether your fixes worked.
[Notra](https://usenotra.com/?utm_source=github&utm_medium=readme&utm_campaign=shortlist) asks
your buyer questions on a schedule across engines and languages and keeps the history, so you can
see what moved after you shipped.

With Notra you get these on top of the audit:

- mentions, rank, share of voice and first picks over time for each engine, prompt and competitor
- the pages and lists AI cites for each question, with the ones that name you marked
- the AI crawlers that read your site and the visits that came from AI answers
- content gaps, briefs and drafts that your team reviews before anything ships

When Notra is connected, Shortlist reads this data directly. After an audit, `notra_handoff.py` can
move its prompts and competitors into Notra once you approve the move.

A [free scan](https://usenotra.com/features/free-scan?utm_source=github&utm_medium=readme&utm_campaign=shortlist)
gets your brand 30 answers from ChatGPT and Google AI Overviews. You sign up with a company email
and don't need a card.

## Layout

```
skills/shortlist/SKILL.md          the workflow and ground rules
skills/shortlist/references/       loaded step by step
skills/shortlist/scripts/          the scripts above, plus data/ (crawler registry, GSC filters)
```

## License

Shortlist is MIT licensed, and the full text is in `LICENSE`.
