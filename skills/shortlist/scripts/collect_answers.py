#!/usr/bin/env python3
"""Collect answers for the prompt set automatically from agent CLIs, each prompt in a clean session.

Usage:
  python3 collect_answers.py geo --dry-run                        what would run, and the rough cost
  python3 collect_answers.py geo                                  Claude and Codex, every prompt once
  python3 collect_answers.py geo --engines claude                 one engine only
  python3 collect_answers.py geo --samples 3 --ids p11,p12,p13    3 samples (answers-s2/, answers-s3/)
  python3 collect_answers.py geo --only discovery --parallel 6

Engines:
  claude  `claude -p` with web search. User, project and local settings, MCP servers, skills and
          saved sessions are off, so CLAUDE.md files, memory and connected tools can't name the
          brand. With ANTHROPIC_API_KEY set it also runs --bare. Label: "Claude (agent + web
          search, clean run)". Uses the account's Claude usage, about $0.08 per prompt.
  codex   `codex exec` with live web search, read-only sandbox, no saved session, the user's
          config.toml and rules ignored, ChatGPT apps, plugins and memories off, and HOME pointed at
          an empty folder so ~/.agents skills and AGENTS.md aren't read. Login stays in CODEX_HOME
          (never copied). Skills installed in CODEX_HOME/skills stay visible by name; the run log
          lists them. Label: "OpenAI model via Codex (agent + web search, clean run)". It is not
          the ChatGPT app. Uses the account's Codex usage.

Every prompt runs in its own empty temporary folder. Answers are saved verbatim to
<folder>/answers/<engine>/<id>.md (later samples to answers-s2/, answers-s3/), so score_answers.py
reads them like pasted answers. Lines where a run talks about its own setup (instructions, memory,
working folder, sandbox) are removed and a note says how many. A log of every run goes to
<folder>/answers/runs.json. Existing answers are skipped unless --force is given.

These are agent answers with web search, close to but not the same as the consumer apps. Report each
engine on its own and never present them as ChatGPT app, Gemini or Perplexity results.
Standard library only.
"""
import argparse
import concurrent.futures
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

PROMPT_ID = re.compile(r"^[pb]\d+$")
SUFFIX = ("Answer as you would for a user asking this. Search the web if you would normally. "
          "End with the URLs you used.")
SETUP_LINE = re.compile(
    r"claude\.md|agents\.md|system prompt|my instructions|memory (?:folder|notes|index|file)|memory\.md|"
    r"working (?:folder|directory)|temporary (?:folder|directory)|temp (?:folder|directory)|"
    r"account email|not a git repo|read-only sandbox|sandbox(?:ed)? (?:mode|environment)",
    re.IGNORECASE,
)
ENGINES = {
    "claude": {"cli": "claude", "label": "Claude (agent + web search, clean run)", "cost": 0.08},
    "codex": {"cli": "codex", "label": "OpenAI model via Codex (agent + web search, clean run)", "cost": None},
}


def read_prompts(folder):
    path = os.path.join(folder, "prompts.md")
    if not os.path.isfile(path):
        raise SystemExit(f"{path} not found. Write the prompt table first (references/manual-collection.md).")
    prompts = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.lstrip().startswith("|"):
                continue
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if cells and PROMPT_ID.match(cells[0]) and len(cells) > 1 and cells[1]:
                prompts.append({"id": cells[0], "prompt": cells[1]})
    if not prompts:
        raise SystemExit(f"No prompt rows like '| p01 | ... |' in {path}.")
    return prompts


def answers_dir(folder, engine, sample):
    name = "answers" if sample == 1 else f"answers-s{sample}"
    return os.path.join(folder, name, engine)


def codex_home():
    return os.environ.get("CODEX_HOME") or os.path.join(os.path.expanduser("~"), ".codex")


def visible_codex_skills():
    path = os.path.join(codex_home(), "skills")
    if not os.path.isdir(path):
        return []
    return sorted(n for n in os.listdir(path) if not n.startswith(".") and n != ".system")


def run_claude(text, workdir, model, timeout):
    cmd = ["claude", "-p", text, "--setting-sources", "", "--strict-mcp-config",
           "--tools", "WebSearch,WebFetch", "--allowedTools", "WebSearch,WebFetch",
           "--no-session-persistence", "--disable-slash-commands", "--output-format", "json"]
    if os.environ.get("ANTHROPIC_API_KEY"):
        cmd.append("--bare")
    if model:
        cmd += ["--model", model]
    proc = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=timeout,
                          stdin=subprocess.DEVNULL)
    try:
        data = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return None, {"error": (proc.stderr or proc.stdout or f"exit {proc.returncode}").strip()[:500]}
    if data.get("is_error") or not data.get("result"):
        return None, {"error": str(data.get("result") or data.get("subtype") or "empty result")[:500]}
    return data["result"], {"cost_usd": data.get("total_cost_usd"), "turns": data.get("num_turns")}


def run_codex(text, workdir, model, timeout):
    home = os.path.join(workdir, "home")
    work = os.path.join(workdir, "work")
    os.makedirs(home)
    os.makedirs(work)
    out = os.path.join(workdir, "answer.md")
    env = {**os.environ, "HOME": home, "CODEX_HOME": codex_home()}
    cmd = ["codex", "exec", "--ephemeral", "--ignore-user-config", "--ignore-rules", "--skip-git-repo-check",
           "-s", "read-only", "-C", work, "-c", 'web_search="live"',
           "--disable", "apps", "--disable", "plugins", "--disable", "memories", "-o", out]
    if model:
        cmd += ["-m", model]
    cmd.append(text)
    proc = subprocess.run(cmd, cwd=work, env=env, capture_output=True, text=True, timeout=timeout,
                          stdin=subprocess.DEVNULL)
    answer = ""
    if os.path.isfile(out):
        with open(out, encoding="utf-8") as f:
            answer = f.read().strip()
    if proc.returncode != 0 or not answer:
        tail = (proc.stderr or proc.stdout or "").strip().splitlines()[-3:]
        return None, {"error": (" | ".join(tail) or f"exit {proc.returncode}")[:500]}
    return answer, {}


RUNNERS = {"claude": run_claude, "codex": run_codex}


def clean(text):
    kept, removed = [], 0
    for line in text.splitlines():
        if SETUP_LINE.search(line):
            removed += 1
            continue
        kept.append(line)
    body = "\n".join(kept).strip()
    if removed:
        body += f"\n\n_Removed {removed} line(s) where the run described its own setup._"
    return body + "\n", removed


def run_one(job, model, timeout):
    workdir = tempfile.mkdtemp(prefix=f"shortlist-{job['engine']}-")
    started = time.time()
    entry = {"engine": job["engine"], "id": job["id"], "sample": job["sample"], "prompt": job["prompt"]}
    try:
        answer, meta = RUNNERS[job["engine"]](f"{job['prompt']}\n\n{SUFFIX}", workdir, model, timeout)
        entry.update(meta)
        if answer:
            body, removed = clean(answer)
            os.makedirs(os.path.dirname(job["path"]), exist_ok=True)
            with open(job["path"], "w", encoding="utf-8") as f:
                f.write(body)
            entry.update({"file": job["path"], "removed_setup_lines": removed})
    except subprocess.TimeoutExpired:
        entry["error"] = f"timed out after {timeout}s"
    finally:
        entry["seconds"] = round(time.time() - started, 1)
        shutil.rmtree(workdir, ignore_errors=True)
    return entry


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", help="the audit folder holding prompts.md (usually geo)")
    ap.add_argument("--engines", default="claude,codex", help="comma-separated: claude, codex (default both)")
    ap.add_argument("--ids", help="comma-separated prompt ids to run (default all)")
    ap.add_argument("--only", choices=["discovery", "branded"], help="run only p.. or only b.. prompts")
    ap.add_argument("--samples", type=int, default=1, help="samples per prompt, 1 to 5 (default 1)")
    ap.add_argument("--parallel", type=int, default=4, help="runs at the same time (default 4)")
    ap.add_argument("--model", help="model passed to the CLI (use with a single engine)")
    ap.add_argument("--timeout", type=int, default=420, help="seconds per run (default 420)")
    ap.add_argument("--force", action="store_true", help="re-run prompts that already have an answer file")
    ap.add_argument("--dry-run", action="store_true", help="list the runs and the rough cost, run nothing")
    args = ap.parse_args()

    engines = [e.strip() for e in args.engines.split(",") if e.strip()]
    unknown = [e for e in engines if e not in ENGINES]
    if unknown:
        raise SystemExit(f"Unknown engine(s): {', '.join(unknown)}. Use claude and/or codex.")
    if args.model and len(engines) > 1:
        raise SystemExit("--model applies to one CLI; pass a single engine with --engines.")
    if not 1 <= args.samples <= 5:
        raise SystemExit("--samples must be 1 to 5.")
    missing_cli = [e for e in engines if shutil.which(ENGINES[e]["cli"]) is None]
    if missing_cli and not args.dry_run:
        print(f"Skipping {', '.join(missing_cli)}: CLI not on PATH. Collect those answers by hand.")
        engines = [e for e in engines if e not in missing_cli]
        if not engines:
            sys.exit(1)

    prompts = read_prompts(args.folder)
    if args.ids:
        wanted = {i.strip() for i in args.ids.split(",") if i.strip()}
        absent = wanted - {p["id"] for p in prompts}
        if absent:
            raise SystemExit(f"Not in prompts.md: {', '.join(sorted(absent))}")
        prompts = [p for p in prompts if p["id"] in wanted]
    if args.only:
        prompts = [p for p in prompts if p["id"].startswith("p" if args.only == "discovery" else "b")]

    jobs, skipped = [], 0
    for engine in engines:
        for sample in range(1, args.samples + 1):
            for p in prompts:
                path = os.path.join(answers_dir(args.folder, engine, sample), f"{p['id']}.md")
                if os.path.exists(path) and not args.force:
                    skipped += 1
                    continue
                jobs.append({**p, "engine": engine, "sample": sample, "path": path})

    for engine in engines:
        n = sum(1 for j in jobs if j["engine"] == engine)
        cost = ENGINES[engine]["cost"]
        price = f"about ${n * cost:.2f} of Claude usage" if cost else "counts against the Codex plan's usage"
        print(f"{engine}: {n} run(s), {price}.")
    print(f"{skipped} already answered and skipped.")
    skills = visible_codex_skills() if "codex" in engines else []
    if skills:
        print(f"Note: Codex skills in {codex_home()}/skills stay visible by name: {', '.join(skills)}")
    if args.dry_run or not jobs:
        for j in jobs:
            print(f"  {j['engine']:6} {j['id']} s{j['sample']}  {j['prompt'][:80]}")
        return

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.parallel)) as pool:
        futures = [pool.submit(run_one, j, args.model, args.timeout) for j in jobs]
        for fut in concurrent.futures.as_completed(futures):
            r = fut.result()
            results.append(r)
            status = "error: " + r["error"][:100] if "error" in r else f"saved ({r['seconds']}s)"
            print(f"  {r['engine']:6} {r['id']} s{r['sample']}  {status}", flush=True)

    log_path = os.path.join(args.folder, "answers", "runs.json")
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    log = []
    if os.path.isfile(log_path):
        try:
            with open(log_path, encoding="utf-8") as f:
                log = json.load(f)
        except (OSError, json.JSONDecodeError):
            log = []
    stamp = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    for r in sorted(results, key=lambda r: (r["engine"], r["sample"], r["id"])):
        r.update({"at": stamp, "label": ENGINES[r["engine"]]["label"], "model": args.model or "default"})
        if r["engine"] == "codex" and skills:
            r["visible_skills"] = skills
        log.append(r)
    with open(log_path, "w", encoding="utf-8") as f:
        json.dump(log, f, indent=2)

    failed = [r for r in results if "error" in r]
    cost = sum(r.get("cost_usd") or 0 for r in results)
    print(f"\nDone: {len(results) - len(failed)} saved, {len(failed)} failed"
          f"{f', ${cost:.2f} reported Claude cost' if cost else ''}. Log: {log_path}")
    print(f"Next: python3 {os.path.join(os.path.dirname(os.path.abspath(__file__)), 'score_answers.py')} {args.folder}")
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
