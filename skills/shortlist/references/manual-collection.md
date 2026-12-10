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

**Claude (automatic, with care).** A Claude Code subagent picks up the user's CLAUDE.md files and
memory, and those may name the brand. To avoid that, start a separate Claude run per prompt from an
empty temp folder:

```bash
cd "$(mktemp -d)" && claude -p "<prompt> Answer as you would for a user asking this. Search the web if you would normally. End with the URLs you used."
```

Save each reply exactly as returned to `geo/answers/claude/<id>.md`. If a reply includes text that
isn't part of the answer (remarks about its own setup), remove it and add a line noting what you
removed. Label the engine "Claude (agent + web search)": it is close to claude.ai but not
identical. If you used subagents instead of clean runs, label the column "possibly contaminated".
If neither option is available, leave Claude out. Don't answer the prompts yourself, since you
already know the brand.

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
