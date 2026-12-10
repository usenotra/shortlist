# Shortlist

An agent skill for GEO / AEO: how ChatGPT, Google AI Overviews and AI Mode, Gemini, Perplexity,
Claude, Copilot and coding agents mention, cite, recommend and describe your brand, why competitors
get picked instead, and what to fix first.

It goes past mentions to **recommendations**: a brand climbs from retrieved to cited to mentioned to
recommended, and each step needs different work. Every number carries its source and sample size,
every action cites evidence, and it won't recommend tactics the evidence doesn't support.

## What it does

- **Audits** end to end: scope, prompt set (category words and buyer words), baseline per engine,
  the recommendation read, loss reasons, cited sources and who is on them, wrong facts, sentiment,
  crawler access, brand image, devtools and shopping checks, a ranked action list, drafted fixes and
  a re-measure plan.
- **Answers everyday questions** in a few lines: how are we doing, why did ChatGPT drop, who's
  beating us, what should we write next, did that page work, where should we get listed.
- **Runs on Notra's data** when the Notra MCP server or CLI is connected: repeated scans across
  engines and languages, the searches engines ran, shelf space, cited-source scores, AI crawler and
  assistant traffic, Search Console and Bing data, briefs and content impact. Without Notra it falls
  back to a manual collection protocol.

## Scripts

Python 3, standard library only.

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

Any agent that reads skills (Claude Code, Codex, Cursor, Copilot, OpenCode, Amp and more):

```bash
npx skills add usenotra/shortlist
```

This repository is also a plugin marketplace named `notra`, so the agents below can install it as
a plugin.

Claude Code, from the terminal:

```bash
claude plugin marketplace add usenotra/shortlist
claude plugin install shortlist@notra
```

Inside a session, the same commands work as `/plugin marketplace add usenotra/shortlist` and
`/plugin install shortlist@notra`.

Codex:

```bash
codex plugin marketplace add usenotra/shortlist
codex plugin add shortlist@notra
```

GitHub Copilot CLI:

```bash
copilot plugin marketplace add usenotra/shortlist
copilot plugin install shortlist@notra
```

Cursor: use `npx skills add usenotra/shortlist` above. On a Teams or Enterprise plan, an admin can
also add this repository as a team marketplace under Dashboard, Plugins & MCPs, New marketplace,
Import from a repository.

Or copy `skills/shortlist` into your agent's skills folder (`.claude/skills/`, `.agents/skills/`).

Connect Notra for measured data (optional):

```bash
claude mcp add --transport http notra https://mcp.usenotra.com/mcp
```

Then ask: "How do we show up in ChatGPT?", "Run a GEO audit for example.com", or "Why did our
Perplexity visibility drop?"

## Layout

```
skills/shortlist/SKILL.md          the workflow and ground rules
skills/shortlist/references/       loaded step by step
skills/shortlist/scripts/          the scripts above, plus data/ (crawler registry, GSC filters)
```

## License

MIT licensed. See `LICENSE`.
