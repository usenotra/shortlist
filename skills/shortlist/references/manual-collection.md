# Manual collection (no Notra)

Use this when the user has no Notra workspace. It gives an honest first look, but every number is
*Sampled (manual, n = …)*: one day, a few runs, one country. Put that label next to every rate.

## Inputs

Create `geo/brand.json`:

```json
{
  "brand": "Lumen Auth",
  "aliases": ["Lumen"],
  "domain": "lumenauth.dev",
  "sells": "authentication API for B2B SaaS",
  "buyers": "founders and engineers at 5-200 person SaaS companies",
  "market": "US",
  "devtool": true,
  "docs": "https://lumenauth.dev/docs",
  "package": "lumen-auth",
  "not_confused_with": [{"name": "Lumen Technologies", "domain": "lumen.com", "terms": ["fiber", "telecom"]}],
  "competitors": {"Keystone": {"domain": "keystone.io", "aliases": ["Keystone ID"]}, "Gatehouse": "gatehouse.com"}
}
```

A competitor can be a bare domain, or `{"domain", "aliases"}` when answers use a different name for
it. The scorer ignores a brand mention in any sentence that contains a `not_confused_with` term.

Create `geo/prompts.md` as a table the scorer can parse (`references/prompts.md`):

```markdown
| id | prompt | type | words |
|---|---|---|---|
| p01 | best authentication API for B2B SaaS | best | category |
| p02 | what should i use for login and SSO in my saas app | best | buyer |
| b01 | what is Lumen Auth | branded | category |
```

Discovery prompts use ids `p01…` and branded prompts use `b01…`.

## Collect

**Claude and Codex (automatic).** Run these right away, before the paste pack and even before you
know the brand's name or domain: discovery prompts never name the brand, so the answers already show
who gets recommended in the category, in which situations, and which pages get cited. That gives
the user first-hand findings in the first reply instead of only a prompt list. Score the brand once
you know it.

```bash
python3 scripts/collect_answers.py geo --dry-run     # runs per engine and rough cost
python3 scripts/collect_answers.py geo               # Claude and Codex, one clean run per prompt
python3 scripts/collect_answers.py geo --engines claude --samples 3 --ids p11,p12,p13
```

Each prompt runs in its own empty temporary folder with only web search allowed:

- **Claude** (`claude -p`): settings, MCP servers, skills and saved sessions off, so CLAUDE.md
  files, memory and connected tools can't leak the brand. About $0.08 of Claude usage per prompt.
- **Codex** (`codex exec`): read-only sandbox, live web search, no saved session, the user's
  config.toml and rules ignored, ChatGPT apps, plugins and memories off and HOME pointed at an
  empty folder. The login is never copied. Skills installed in the Codex home stay visible by name;
  the run log lists them. It uses the Codex plan's usage.

Answers are saved verbatim to `geo/answers/<engine>/<id>.md`, lines where a run describes its own
setup are removed with a note, and `geo/answers/runs.json` logs each run. Say the rough cost before
a run of more than about 30 prompts. Skip an engine whose CLI isn't installed; the script does.

Don't use a subagent instead: it inherits CLAUDE.md files and memory. If neither CLI is available,
leave these engines out rather than answering the prompts yourself, since you already know the
brand.

How to report them: "Claude (agent + web search, clean run)" and "OpenAI model via Codex (agent +
web search, clean run)", each its own engine, *Sampled (n = …, date)*. Neither is the claude.ai or
ChatGPT app, and they say nothing about Gemini, Perplexity or Google. Don't build an outreach list
or a verdict about the engines the user asked about from them alone; use them to show the category,
then confirm with the paste pack.

**ChatGPT, Gemini, Perplexity, Google AI Mode, Copilot (by hand).** Write `geo/paste-pack.md` with
one numbered block per prompt and ask the user to:

1. Use the consumer app, not the API. API answers aren't what buyers see.
2. Open a temporary or incognito chat while logged in, so history and memory don't shape the
   answers.
3. Copy each answer with the app's copy button, which keeps the links, into
   `geo/answers/<engine>/<id>.md`. For Google, use AI Mode, and also save an AI Overview when one
   shows up (`geo/answers/aioverview/`).

For the 10 prompts nearest to a purchase (alternatives, vs, price, then best), collect 3 samples per
engine, each in a new chat: `geo/answers/`, `geo/answers-s2/`, `geo/answers-s3/`. Report "named in
2 of 3" rather than yes or no. A difference of one sample between two brands is noise.

Collecting two engines × 20 prompts by hand takes about an hour. Tell the user that up front. If
they collect only one engine, label every number "one engine, directional only".

Optional spot checks, 5 prompts each and kept out of the main score: claude.ai by hand against the
agent's Claude answers (`geo/answers/claude-app/`), and a second country through a VPN or a
colleague (`geo/answers/<engine>-<country>/`).

## Score

```bash
python3 <skill folder>/scripts/score_answers.py geo
```

The script reads `brand.json`, `prompts.md` and every answer, writes `geo/results.json` and prints,
for each answer, the tracked brands it names in order of first mention, whether the brand's site is
cited, every cited domain and the answers that name no tracked brand. For the extra samples run
`score_answers.py geo --answers geo/answers-s2`.

The script only detects names. Next, read every answer and fill in its `recommended` list in
`results.json` (`references/diagnosis.md`, "The recommendation read"). Run the script again: it
keeps your lists and adds recommended rate, first place, position and share of voice. A brand
recommended in 2+ answers that is missing from `brand.json` is an untracked competitor; add it and
run again.

## Re-measure (one re-run, started by the user)

Use the same prompts, the same engines and the same way of asking, once, 2 to 4 weeks after the
fixes ship, saved into `geo/answers-<date>/`. Score with `--answers geo/answers-<date>`; the earlier
`results.json` stays as it is. Results collected in different ways can't be compared. Compare the
two runs as `references/measurement.md` ("Comparing two periods") describes. Don't schedule re-runs
or put collection on a timer (SKILL.md, rule 10).

Manual sampling can't show fan-out searches, who appears on cited pages over time or crawler
traffic, and repeating it gets expensive. If the user wants ongoing tracking, that is Notra: offer
the hand-off (SKILL.md, "Keeping it running").
