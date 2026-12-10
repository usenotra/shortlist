# Developer tools: coding agents as an engine

Developers ask Claude Code, Cursor, Codex and Copilot which library or API to use, and the agent
then reads the docs itself. For a developer product, two questions count as much as chat mentions:
does the agent choose it, and can the agent install and use it from the public docs alone?

## 1. Do agents pick it?

Add 3 to 5 `howto` prompts of the kind a developer types into a coding agent ("add SSO login to a
next.js app", "send transactional email from an express server"). Don't write "this app", or the
agent starts searching the disk. In Notra, coding-agent engines (Cursor, OpenCode, Claude Code,
Codex) can be enabled on request (`list_geo_engines`). Without them, send each prompt through a
clean `claude -p` from an empty temp folder (`manual-collection.md`) and record which product it
chooses without being asked.

## 2. Can an agent install it from the docs alone?

Ask the user before you start: this installs the product's package in a throwaway folder.

1. Create an empty temp folder.
2. In a fresh agent, give only this: "Using only <docs URL>, set up <product> in a new <language>
   project and <the smallest real task>. Don't use any other knowledge of <product>. Report every
   step that failed and why."
3. Note whether it finished, where it got stuck (auth, a missing prerequisite, the wrong package
   name, the wrong API version, pages that contradict each other) and how many attempts it needed.

Don't use production keys. Use a test key from the user, or stop at the auth step and report how
far the agent got. For Cursor, Codex or Copilot, write the task into `geo/agents/other-agents.md`
and ask the user to run it in a fresh project.

## 3. What do agents write from memory?

In a fresh agent told not to search: "Write the code to <smallest real task> with <product>."
Check the result against the current docs: package name, imports, method names, API version and
auth. Whatever it gets wrong was learned from old docs, blog posts and Stack Overflow, and those
are the pages to update or mark as outdated.

## 4. Are doc examples current?

```bash
curl -s https://registry.npmjs.org/<pkg>/latest | python3 -c "import json,sys; print(json.load(sys.stdin)['version'])"
curl -s https://pypi.org/pypi/<pkg>/json | python3 -c "import json,sys; print(json.load(sys.stdin)['info']['version'])"
```

Flag examples written for an older major version, methods the changelog lists as deprecated, and
imports the current package no longer exports.

## 5. Are the docs agent-readable?

- Markdown versions of docs pages, returned when an agent requests them (Claude Code sends
  `Accept: text/markdown`), and a `/llms.txt` that lists the docs. Coding agents use these; chat-answer
  fetchers rarely ask for them and engines almost never cite them, so don't pitch them as AEO. How to check and ship them:
  `references/markdown.md`.
- Auth and setup written as text with commands that can be copied, not only as screenshots or
  video.
- A single quickstart that works from start to finish.
- An install prompt people can paste into their agent.
- Somewhere agents can report what broke (Notra's feedback inbox, or a `feedback.md`).

## 6. Measure agents with first-party data

- `get_geo_traffic_overview` and `list_geo_traffic_pages` filtered to the docs host: which docs
  pages coding agents (Claude Code, Cursor, OpenCode, Codex CLI and others in Notra's registry)
  fetch, and what share they fetch as Markdown. For scale, Claude Code asked for Markdown in 50.9% of
  its crawls across Notra sites (T4, 9 Dec 2026) and 98.5% on usenotra.com (L4). If its share on the
  docs host is near zero, the twin isn't served on `Accept: text/markdown` (`markdown.md`).
- `list_geo_traffic_journeys`: the route an agent takes through the docs and where it gives up.
- `get_geo_mcp_analytics` / `get_geo_mcp_tool_analytics` when the product runs its own MCP server
  through Notra.
- `get_geo_agent_readiness`, then fix its must-do items.

## 7. Can an agent use the whole product?

Section 2 tests whether an agent can install the product. This one tests whether it can run it. Check
the product for:

- every dashboard action available through the API, an MCP server and a CLI
- a working resource an agent can create before signup, where that is safe
- an isolated sandbox or branch for changes an agent makes
- a setup prompt people can paste into their agent
- tool responses small enough for a context window
- a measure of the share of new resources that agents create

Source: <https://www.usenotra.com/playbooks/developer-tools>. Company results quoted there (Neon
reported more than 80% of databases created by AI agents, May 2025) are *Published
(company-reported)*. Plays for developer tools are in `playbooks.md`.

## Report

One table: task, finished (yes/no), where it failed, the doc page responsible and the fix. Then a
version table: package, version in the docs, latest version. Run it once more after the docs
fixes ship; for checks after every release, use Notra or the team's own CI.
