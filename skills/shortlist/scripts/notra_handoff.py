#!/usr/bin/env python3
"""Move a Shortlist audit folder into Notra for ongoing tracking, approved by the person on one page.

Reads geo/scope.json (or geo/brand.json in manual mode) and geo/prompts.md. Usage:

  python3 notra_handoff.py build geo        write geo/notra-handoff.json and show what would be sent (sends nothing)
  python3 notra_handoff.py geo              same as `start geo`: send it and print the review link
  python3 notra_handoff.py status geo --wait
  python3 notra_handoff.py code geo <CODE>  the code Notra showed the person after they approved
  python3 notra_handoff.py finish geo       write the Notra ids back once the hand-off is complete
  python3 notra_handoff.py wait-scan geo    wait until the first scan has finished
  python3 notra_handoff.py forget --yes     revoke and delete this machine's Notra agent identity

The agent identity lives in ~/.config/notra/agent-identity.json (or $XDG_CONFIG_HOME/notra/), mode
0600. Access tokens are fetched every run and kept in memory. No secret is printed or written into
the audit folder. Local development: --api-base http://localhost:3002 or NOTRA_API_BASE, and
--issuer or NOTRA_OAUTH_ISSUER.

Exit codes: 0 ok, 1 usage or validation, 2 network or API error, 3 hand-off denied or expired.
Standard library only.
"""
import argparse
import base64
import hashlib
import json
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone

DEFAULT_API_BASE = "https://api.usenotra.com"
DEFAULT_ISSUER = "https://oauth.usenotra.com"
DEFAULT_RESOURCE = "https://api.usenotra.com"
DEFAULT_AGENT_NAME = "Shortlist skill"
USER_AGENT = "shortlist-notra-handoff/1 (+python)"
JWT_BEARER = "urn:ietf:params:oauth:grant-type:jwt-bearer"

EXIT_OK, EXIT_USAGE, EXIT_API, EXIT_CLOSED = 0, 1, 2, 3

HANDOFF_FILE = "notra-handoff.json"
STATE_FILE = "notra-handoff-state.json"
INPUT_FILES = ("scope.json", "brand.json", "prompts.md")

PROMPT_TYPES = ("best", "persona", "alternatives", "vs", "price", "howto", "branded", "other")
BRANDED_TYPES = ("branded",)
WORDS = ("category", "buyer")
CADENCES = ("daily", "every_other_day", "weekly")
CADENCE_HOURS = {"daily": 24, "every_other_day": 48, "weekly": 168}
TIERS = ("starter", "growth", "scale")
INTERVALS = ("month", "year")

SHORT_MAX = 128
DESCRIPTION_MAX = 2000
AGENT_NAME_MAX = 60
MAX_ALIASES = 10
MAX_DOMAINS = 20
MAX_COMPETITORS = 200
MAX_COMPETITOR_ALIASES = 8
MAX_COLLISIONS = 20
MAX_COLLISION_TERMS = 8
MAX_PROMPTS = 500
PROMPT_MIN, PROMPT_MAX = 8, 300
REF_MAX = 40
MAX_MARKETS = 10
MAX_LANGUAGES = 4
MAX_ENGINES = 20

KNOWN_MARKETS = {
    "us", "usa", "united states", "uk", "gb", "united kingdom", "great britain", "ie", "ireland", "ca",
    "canada", "au", "australia", "nz", "new zealand", "in", "india", "de", "germany", "at", "austria",
    "ch", "switzerland", "fr", "france", "be", "belgium", "es", "spain", "mx", "mexico", "ar",
    "argentina", "br", "brazil", "pt", "portugal", "nl", "netherlands", "it", "italy", "jp", "japan",
    "kr", "korea", "south korea", "cn", "china", "tw", "taiwan", "pl", "poland", "se", "sweden", "dk",
    "denmark", "no", "norway", "fi", "finland", "tr", "turkey",
}

TWO_PART_SUFFIXES = {
    "co.uk", "org.uk", "ac.uk", "gov.uk", "me.uk", "ltd.uk", "plc.uk", "com.au", "net.au", "org.au",
    "co.nz", "org.nz", "co.jp", "ne.jp", "or.jp", "co.kr", "co.in", "com.br", "com.mx", "com.ar",
    "com.tr", "com.sg", "com.hk", "com.cn", "com.tw", "co.za", "co.il", "com.es", "co.id",
}

STAGE_MESSAGES = {
    "awaiting_review": "Waiting for the person to open the review link, check the setup and approve it.",
    "awaiting_payment": "Approved. Waiting for the plan checkout on the review page to finish.",
    "applying": "Approved. Notra is creating the project.",
    "awaiting_code": "Approved. Notra is showing the person a code: ask them to read it to you, then run "
                     "`notra_handoff.py code <folder> <CODE>`.",
    "complete": "Done. The project is set up in Notra.",
}

SECRET_KEYS = {"assertion", "refresh_token", "access_token", "token", "claim_token", "user_code", "value"}


class ApiError(Exception):
    def __init__(self, status, payload, url):
        self.status, self.payload, self.url = status, payload if isinstance(payload, dict) else {}, url
        super().__init__(describe_error(status, self.payload))

    @property
    def code(self):
        return str(self.payload.get("code") or self.payload.get("error") or "")


def note(msg):
    print(f"note: {msg}", file=sys.stderr)


def die(msg, code=EXIT_USAGE):
    print(f"error: {msg}", file=sys.stderr)
    sys.exit(code)


def describe_error(status, payload):
    parts = []
    for key in ("error", "code", "message", "error_description"):
        val = payload.get(key)
        if isinstance(val, str) and val and val not in parts and key not in SECRET_KEYS:
            parts.append(val)
    text = f"HTTP {status}" + (": " + " / ".join(parts) if parts else "")
    for issue in payload.get("issues") or []:
        if isinstance(issue, dict):
            text += f"\n  - {issue.get('path', '')}: {issue.get('message', '')}"
    return text


def bare_host(value):
    value = re.sub(r"^[a-z][a-z0-9+.-]*://", "", str(value or "").strip(), flags=re.I)
    value = re.split(r"[/?#]", value, 1)[0].split("@")[-1].split(":")[0].strip(".").lower()
    return value[4:] if value.startswith("www.") else value


def is_subdomain(host):
    labels = host.split(".")
    suffix = 2 if ".".join(labels[-2:]) in TWO_PART_SUFFIXES else 1
    return len(labels) > suffix + 1


def text_list(value):
    if value is None:
        return []
    if isinstance(value, str):
        return [v.strip() for v in value.split(",") if v.strip()]
    if isinstance(value, (list, tuple)):
        return [str(v).strip() for v in value if isinstance(v, (str, int, float)) and str(v).strip()]
    return []


def dedupe(values):
    seen, out = set(), []
    for v in values:
        if v.lower() not in seen:
            seen.add(v.lower())
            out.append(v)
    return out


def short(values, what, notes, limit=None):
    kept = []
    for v in values:
        if len(v) > SHORT_MAX:
            notes.append(f"{what} '{v[:40]}...' is longer than {SHORT_MAX} characters; left out")
        else:
            kept.append(v)
    kept = dedupe(kept)
    if limit is not None and len(kept) > limit:
        notes.append(f"{len(kept)} {what}s; Notra takes {limit}, so only the first {limit} are sent")
        kept = kept[:limit]
    return kept


def load_scope(folder):
    for name in ("scope.json", "brand.json"):
        path = os.path.join(folder, name)
        if os.path.exists(path):
            try:
                with open(path, encoding="utf-8") as f:
                    data = json.load(f)
            except (OSError, ValueError) as e:
                die(f"can't read {path}: {e}")
            if not isinstance(data, dict):
                die(f"{path} should hold a JSON object")
            return data, path
    die(f"no scope.json or brand.json in {folder}")


def first(scope, *keys):
    for k in keys:
        if scope.get(k) not in (None, "", [], {}):
            return scope[k]
    return None


def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|") and not s.endswith("\\|"):
        s = s[:-1]
    return [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", s)]


def is_separator(cells):
    return all(re.fullmatch(r":?-+:?", c) for c in cells if c) and any(cells)


def load_prompt_rows(path):
    rows, header = [], None
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip().startswith("|"):
                if header and rows:
                    break
                header = None
                continue
            cells = split_row(line)
            if is_separator(cells):
                continue
            if header is None:
                lowered = [c.lower() for c in cells]
                if "id" in lowered and "prompt" in lowered:
                    header = lowered
                continue
            rows.append(dict(zip(header, cells)))
    return rows


def name_pattern(name):
    return re.compile(r"(?<![\w.-])" + re.escape(name) + r"(?![\w-])", re.I)


def build_payload(folder, args):
    scope, scope_path = load_scope(folder)
    notes = []

    name = str(first(scope, "brand", "name", "brandName") or "").strip()
    if isinstance(scope.get("brand"), dict):
        name = str(scope["brand"].get("name") or "").strip()
    if not name:
        die(f"{scope_path} has no brand name ('brand')")
    if len(name) > SHORT_MAX:
        die(f"brand name is longer than {SHORT_MAX} characters")

    raw_domains = text_list(first(scope, "domains")) + text_list(first(scope, "domain", "site", "url"))
    domains = short([h for h in (bare_host(d) for d in raw_domains) if h], "domain", notes, MAX_DOMAINS)
    if not domains:
        die(f"{scope_path} has no domain ('domain' or 'domains'); Notra needs at least one")

    aliases = [a for a in text_list(scope.get("aliases")) if a.lower() != name.lower()]
    aliases = short(aliases, "alias", notes, MAX_ALIASES)

    description = str(first(scope, "description") or "").strip()
    if not description:
        sells, buyers = str(scope.get("sells") or "").strip(), str(scope.get("buyers") or "").strip()
        if sells:
            description = f"{name}: {sells}." + (f" Built for {buyers}." if buyers else "")
    if len(description) > DESCRIPTION_MAX:
        notes.append(f"description cut to {DESCRIPTION_MAX} characters")
        description = description[:DESCRIPTION_MAX].rstrip()
    if not description:
        notes.append("no 'description' (or 'sells') in the scope: Notra will ask for one on the review page")

    brand = {"name": name, "aliases": aliases, "domains": domains}
    if description:
        brand["description"] = description

    raw_comp = scope.get("competitors") or []
    entries = []
    if isinstance(raw_comp, dict):
        for cname, val in raw_comp.items():
            val = val if isinstance(val, dict) else {"domain": val}
            entries.append(dict(val, name=cname))
    elif isinstance(raw_comp, list):
        for val in raw_comp:
            entries.append(val if isinstance(val, dict) else {"name": str(val)})
    competitors, seen = [], set()
    own = set(domains)
    own_names = [name] + aliases
    for e in entries:
        cname = str(e.get("name") or "").strip()
        if not cname or len(cname) > SHORT_MAX:
            notes.append(f"competitor {cname[:40] or e!r} has no usable name; left out")
            continue
        if cname.lower() in seen:
            continue
        dom = bare_host(e.get("domain") or (text_list(e.get("domains")) or [""])[0])
        if dom and (dom in own or any(dom.endswith("." + o) for o in own)):
            notes.append(f"competitor {cname} has the brand's own domain {dom}; left out")
            continue
        if dom and is_subdomain(dom):
            notes.append(f"{cname}'s domain {dom} looks like part of a bigger site; every citation of that "
                         f"site may count for {cname}. Check it on the review page.")
        seen.add(cname.lower())
        c_aliases = [a for a in text_list(e.get("aliases")) if a.lower() != cname.lower()]
        c_aliases = short(c_aliases, f"alias of {cname}", notes, MAX_COMPETITOR_ALIASES)
        row = {"name": cname}
        if dom and len(dom) <= SHORT_MAX:
            row["domain"] = dom
        row["aliases"] = c_aliases
        competitors.append(row)
    if len(competitors) > MAX_COMPETITORS:
        notes.append(f"{len(competitors)} competitors; only the first {MAX_COMPETITORS} are sent")
        competitors = competitors[:MAX_COMPETITORS]

    collisions = []
    for e in first(scope, "not_confused_with", "collisions", "nameCollisions", "name_collisions") or []:
        e = e if isinstance(e, dict) else {"name": str(e)}
        cname = str(e.get("name") or "").strip()
        if not cname or len(cname) > SHORT_MAX:
            notes.append(f"name collision {e!r} has no usable name; left out")
            continue
        dom = bare_host(e.get("domain"))
        terms = short(text_list(e.get("terms")), f"term for {cname}", notes, MAX_COLLISION_TERMS)
        row = {"name": cname}
        if dom:
            row["domain"] = dom
        row["terms"] = terms
        if not dom:
            notes.append(f"name collision {cname} has no domain; Notra saves it only after the domain is "
                         "filled in on the review page")
        collisions.append(row)
    if len(collisions) > MAX_COLLISIONS:
        notes.append(f"{len(collisions)} name collisions; only the first {MAX_COLLISIONS} are sent")
        collisions = collisions[:MAX_COLLISIONS]

    markets = short(text_list(first(scope, "markets", "market", "country", "countries")), "market", notes,
                    MAX_MARKETS)
    unknown = [m for m in markets if m.lower() not in KNOWN_MARKETS]
    if unknown:
        notes.append(f"market(s) {', '.join(unknown)} aren't ones Notra maps to a language; pick the "
                     "language on the review page")
    languages = text_list(args.languages) if args.languages else text_list(first(scope, "languages", "language"))
    languages = short(languages, "language", notes, MAX_LANGUAGES)
    engines = text_list(args.engines) if args.engines else text_list(first(scope, "engines"))
    engines = short([e.lower() for e in engines], "engine", notes, MAX_ENGINES)

    prompts_path = os.path.join(folder, "prompts.md")
    if not os.path.exists(prompts_path):
        die(f"no prompts.md in {folder}")
    name_res = [name_pattern(n) for n in dedupe(own_names) if n]
    prompts, seen_text, seen_ref = [], set(), set()
    too_short, too_long, dupes, branded = [], [], 0, 0
    for row in load_prompt_rows(prompts_path):
        text = re.sub(r"\s+", " ", row.get("prompt", "")).strip()
        ref = row.get("id", "").strip()
        if not text:
            continue
        if len(text) < PROMPT_MIN:
            too_short.append(ref or text)
            continue
        if len(text) > PROMPT_MAX:
            too_long.append(ref or text[:30])
            continue
        if text.lower() in seen_text:
            dupes += 1
            continue
        seen_text.add(text.lower())
        ptype = row.get("type", "").strip().lower()
        if not ptype and ref.lower().startswith("b"):
            ptype = "branded"
        if ptype and ptype not in PROMPT_TYPES:
            notes.append(f"{ref or text[:30]}: type '{ptype}' isn't one Notra knows; sent as 'other'")
            ptype = "other"
        words = row.get("words", "").strip().lower()
        if words and words not in WORDS:
            notes.append(f"{ref or text[:30]}: words '{words}' should be category or buyer; left out")
            words = ""
        item = {}
        if ref:
            if len(ref) > REF_MAX or ref.lower() in seen_ref:
                notes.append(f"prompt id '{ref[:40]}' is a duplicate or too long; sent without an id, so its "
                             "Notra id can't be written back")
            else:
                seen_ref.add(ref.lower())
                item["ref"] = ref
        item["text"] = text
        if ptype:
            item["type"] = ptype
        if words:
            item["words"] = words
        item["enabled"] = True
        prompts.append(item)
        if ptype in BRANDED_TYPES or any(r.search(text) for r in name_res):
            branded += 1
    if too_short:
        notes.append(f"left out {len(too_short)} prompt(s) under {PROMPT_MIN} characters: {', '.join(too_short)}")
    if too_long:
        notes.append(f"left out {len(too_long)} prompt(s) over {PROMPT_MAX} characters: {', '.join(too_long)}")
    if dupes:
        notes.append(f"left out {dupes} duplicate prompt(s)")
    if len(prompts) > MAX_PROMPTS:
        notes.append(f"{len(prompts)} prompts; Notra takes {MAX_PROMPTS} per hand-off, so the rest are left out")
        prompts = prompts[:MAX_PROMPTS]
    if not prompts:
        die(f"no usable prompts in {prompts_path} (a table with id and prompt columns)")

    handoff = {"brand": brand, "competitors": competitors, "nameCollisions": collisions, "prompts": prompts,
               "markets": markets, "languages": languages, "engines": engines,
               "cadence": args.cadence or "weekly"}
    if args.plan_tier or args.plan_interval:
        if not args.plan_tier:
            die("--plan-interval needs --plan-tier")
        handoff["plan"] = {"tier": args.plan_tier, "interval": args.plan_interval or "month"}
    handoff["startScan"] = not args.no_scan

    agent_name = (args.agent_name or DEFAULT_AGENT_NAME).strip()[:AGENT_NAME_MAX]
    body = {"agentName": agent_name, "source": "shortlist", "handoff": handoff}
    existing_project = first(scope, "notra_project_id", "notraProjectId")
    if existing_project:
        notes.append(f"the scope already names Notra project {existing_project}; pick it on the review page to "
                      "add to it instead of creating a new one")
    summary = {"branded": branded, "scope_file": os.path.basename(scope_path)}
    return body, notes, summary


def print_summary(body, notes, summary):
    h = body["handoff"]
    b = h["brand"]
    out = sys.stderr
    print(f"What the hand-off sends to Notra (from {summary['scope_file']} and prompts.md):", file=out)
    print(f"  Brand: {b['name']}" + (f" (also: {', '.join(b['aliases'])})" if b["aliases"] else ""), file=out)
    print(f"  Domains: {', '.join(b['domains'])}", file=out)
    if b.get("description"):
        print(f"  Description: {b['description'][:160]}{'...' if len(b['description']) > 160 else ''}", file=out)
    comps = ", ".join(c["name"] + (f" ({c['domain']})" if c.get("domain") else "") for c in h["competitors"])
    print(f"  Competitors ({len(h['competitors'])}): {comps or 'none'}", file=out)
    cols = ", ".join(c["name"] for c in h["nameCollisions"])
    print(f"  Name collisions ({len(h['nameCollisions'])}): {cols or 'none'}", file=out)
    print(f"  Prompts: {len(h['prompts'])}, of which {summary['branded']} name the brand "
          "(tracked, but left out of visibility rates)", file=out)
    print(f"  Markets: {', '.join(h['markets']) or 'none'} · Languages: {', '.join(h['languages']) or 'from markets'}"
          f" · Engines: {', '.join(h['engines']) or 'Notra defaults'}", file=out)
    print(f"  Scans: {h['cadence'].replace('_', ' ')} · First scan on approval: {'yes' if h['startScan'] else 'no'}"
          + (f" · Plan preselected: {h['plan']['tier']} per {h['plan']['interval']}" if h.get("plan") else ""),
          file=out)
    print("  Everything can still be changed on the review page before anything is created.", file=out)
    for n in notes:
        note(n)


def file_mode(path):
    if os.path.exists(path):
        return os.stat(path).st_mode & 0o777
    umask = os.umask(0)
    os.umask(umask)
    return 0o666 & ~umask


def write_text(path, text, mode=None):
    directory = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(prefix=".tmp-", dir=directory)
    try:
        os.fchmod(fd, mode if mode is not None else file_mode(path))
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def write_json(path, data, mode=None):
    write_text(path, json.dumps(data, indent=2, ensure_ascii=False) + "\n", mode)


def build_options_given(args):
    return any([args.plan_tier, args.plan_interval, args.cadence, args.engines, args.languages, args.no_scan,
                args.agent_name])


def cmd_build(args):
    folder = check_folder(args.folder)
    body, notes, summary = build_payload(folder, args)
    path = os.path.join(folder, HANDOFF_FILE)
    write_json(path, body)
    print_summary(body, notes, summary)
    print(path)
    return EXIT_OK


def load_or_build(folder, args):
    path = os.path.join(folder, HANDOFF_FILE)
    fresh = os.path.exists(path) and not args.rebuild and not build_options_given(args)
    if fresh:
        mtime = os.path.getmtime(path)
        fresh = all(not os.path.exists(os.path.join(folder, n)) or os.path.getmtime(os.path.join(folder, n)) <= mtime
                    for n in INPUT_FILES)
    if fresh:
        try:
            with open(path, encoding="utf-8") as f:
                body = json.load(f)
        except (OSError, ValueError) as e:
            die(f"can't read {path}: {e}")
        if not isinstance(body, dict) or not isinstance(body.get("handoff"), dict):
            die(f"{path} isn't a hand-off request; delete it or run build again")
        body.pop("claimUrl", None)
        note(f"sending {path} as built (run build again or pass --rebuild after changing the audit)")
        return body
    body, notes, summary = build_payload(folder, args)
    write_json(path, body)
    print_summary(body, notes, summary)
    return body


def http(method, url, body=None, headers=None, form=False, retry=True):
    data = None
    hdrs = {"User-Agent": USER_AGENT, "Accept": "application/json"}
    if body is not None:
        if form:
            data = urllib.parse.urlencode(body).encode()
            hdrs["Content-Type"] = "application/x-www-form-urlencoded"
        else:
            data = body if isinstance(body, bytes) else json.dumps(body).encode()
            hdrs["Content-Type"] = "application/json"
    hdrs.update(headers or {})
    req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            raw = resp.read()
            return resp.status, parse_json(raw)
    except urllib.error.HTTPError as e:
        payload = parse_json(e.read())
        if retry and (e.code == 429 or e.code >= 500):
            wait = retry_after(e.headers.get("Retry-After"), payload, 2 if e.code >= 500 else 10)
            note(f"{urllib.parse.urlparse(url).path} answered {e.code}; retrying once in {wait}s")
            time.sleep(wait)
            return http(method, url, body, headers, form, retry=False)
        raise ApiError(e.code, payload, url)
    except (urllib.error.URLError, OSError) as e:
        die(f"can't reach {urllib.parse.urlparse(url).netloc}: {getattr(e, 'reason', e)}", EXIT_API)


def parse_json(raw):
    try:
        return json.loads(raw.decode("utf-8")) if raw else {}
    except ValueError:
        return {}


def retry_after(header, payload, default):
    for v in (header, payload.get("retry_after") if isinstance(payload, dict) else None):
        try:
            return max(1, min(int(float(v)), 300))
        except (TypeError, ValueError):
            continue
    return default


def identity_path():
    base = os.environ.get("XDG_CONFIG_HOME", "")
    if not base or not os.path.isabs(base):
        base = os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(base, "notra", "agent-identity.json")


def load_identities():
    path = identity_path()
    if not os.path.exists(path):
        return {"version": 1, "identities": {}}
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError) as e:
        die(f"can't read {path}: {e}. Run `forget --yes --local-only` to start over.")
    if not isinstance(data, dict) or not isinstance(data.get("identities"), dict):
        die(f"{path} isn't in the expected format. Run `forget --yes --local-only` to start over.")
    return data


def save_identity(issuer, entry, folder=None):
    path = identity_path()
    directory = os.path.dirname(path)
    if folder and os.path.commonpath([os.path.realpath(directory), os.path.realpath(folder)]) == os.path.realpath(folder):
        die(f"the identity file {path} would land inside the audit folder; set XDG_CONFIG_HOME elsewhere")
    if not os.path.isdir(directory):
        os.makedirs(directory, mode=0o700, exist_ok=True)
        os.chmod(directory, 0o700)
    data = load_identities()
    if entry is None:
        data["identities"].pop(issuer, None)
    else:
        entry["updatedAt"] = now_iso()
        data["identities"][issuer] = entry
    write_json(path, data, mode=0o600)


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def dig(obj, *path):
    for p in path:
        if not isinstance(obj, dict):
            return None
        obj = obj.get(p)
    return obj


def assertion_of(entry):
    return dig(entry, "response", "identity", "assertion")


def refresh_token_of(entry):
    rt = dig(entry, "response", "identity", "refresh_token")
    return rt.get("value") if isinstance(rt, dict) else rt


def claim_token_of(entry):
    return dig(entry, "response", "claim", "token") or entry.get("claimToken")


def jwt_exp(token):
    try:
        part = token.split(".")[1]
        claims = json.loads(base64.urlsafe_b64decode(part + "=" * (-len(part) % 4)))
        return int(claims.get("exp"))
    except (AttributeError, IndexError, ValueError, TypeError):
        return None


def iso_ts(value):
    if not isinstance(value, str) or not value:
        return None
    try:
        return datetime.strptime(value[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc).timestamp()
    except ValueError:
        return None


class Identity:
    def __init__(self, issuer, resource, folder, login_hint=None):
        self.issuer, self.resource, self.folder = issuer.rstrip("/"), resource, folder
        self.login_hint = (login_hint or "").strip() or None
        self.entry = load_identities()["identities"].get(self.issuer)
        self._token, self._token_at = None, 0.0

    @property
    def claimed(self):
        return bool(self.entry and self.entry.get("claimed"))

    def save(self):
        save_identity(self.issuer, self.entry, self.folder)

    def register(self):
        try:
            _, reg = http("POST", f"{self.issuer}/agent/identity", {"type": "anonymous"})
        except ApiError as e:
            die(f"agent registration failed: {e}", EXIT_API)
        if not dig(reg, "identity", "assertion"):
            die("agent registration returned no identity", EXIT_API)
        hint = (self.entry or {}).get("loginHint")
        self.entry = {"account": "anonymous", "claimed": False, "createdAt": now_iso(), "response": reg}
        if hint:
            self.entry["loginHint"] = hint
        self.save()
        note(f"registered a new Notra agent identity (stored in {identity_path()})")

    def refresh(self):
        rt = refresh_token_of(self.entry)
        if not rt:
            return False
        try:
            _, reg = http("POST", f"{self.issuer}/agent/identity", {"type": "refresh", "refresh_token": rt})
        except ApiError as e:
            if e.status < 500:
                return False
            raise
        if not dig(reg, "identity", "assertion"):
            return False
        if not reg.get("claim") and isinstance(self.entry["response"].get("claim"), dict) and not self.claimed:
            reg["claim"] = self.entry["response"]["claim"]
        self.entry["response"] = reg
        self.save()
        return True

    def ensure(self):
        if not self.entry or not assertion_of(self.entry):
            self.register()
        return self

    def exchange(self):
        form = {"grant_type": JWT_BEARER, "assertion": assertion_of(self.entry)}
        if self.resource:
            form["resource"] = self.resource
        _, cred = http("POST", f"{self.issuer}/oauth2/token", form, form=True)
        token = cred.get("access_token")
        if not token:
            raise ApiError(500, {"error": "no access_token in token response"}, self.issuer)
        return token

    def access_token(self, allow_register=True):
        if self._token and time.time() - self._token_at < 240:
            return self._token
        self.ensure()
        exp = iso_ts(dig(self.entry, "response", "identity", "expires_at")) or jwt_exp(assertion_of(self.entry))
        if exp and exp - time.time() < 300:
            self.refresh()
        try:
            token = self.exchange()
        except ApiError as e:
            if e.code != "invalid_grant":
                die(f"token exchange failed: {e}", EXIT_API)
            if self.refresh():
                token = self.exchange()
            elif allow_register:
                was_claimed = self.claimed
                self.register()
                if was_claimed:
                    note("the stored identity had expired; a new one was registered and needs approving again")
                token = self.exchange()
            else:
                die("the stored Notra agent identity has expired; start the hand-off again", EXIT_API)
        self._token, self._token_at = token, time.time()
        return token

    def claim_body(self, token):
        hint = self.login_hint or self.entry.get("loginHint")
        if not hint:
            die("pass --email with the person's email: Notra needs it to send them to the right sign-in.",
                EXIT_USAGE)
        self.entry["loginHint"] = hint
        return {"type": "service_auth", "claim_token": token, "login_hint": hint}

    def claim_url(self):
        for attempt in range(2):
            token = claim_token_of(self.entry)
            claim_exp = iso_ts(dig(self.entry, "response", "claim", "expires_at"))
            if not token or (claim_exp and claim_exp < time.time() + 600):
                self.register()
                self._token = None
                token = claim_token_of(self.entry)
            att, error = None, None
            try:
                _, att = http("POST", f"{self.issuer}/agent/identity/claim", self.claim_body(token))
                self.save()
            except ApiError as e:
                error = e
            if att is not None:
                uri = dig(att, "attempt", "verification_uri")
                if not uri:
                    die("the claim attempt returned no verification_uri", EXIT_API)
                self.entry["attemptExpiresAt"] = dig(att, "attempt", "expires_at")
                self.save()
                return uri
            code = error.code if error else ""
            if code in ("invalid_claim_token", "claim_expired", "claim_revoked", "already_claimed") and attempt == 0:
                note(f"the stored identity can't be claimed ({code}); registering a new one")
                self.register()
                self._token = None
                continue
            if code == "too_many_attempts":
                die("an earlier approval link for this identity is still open. Finish that hand-off "
                    "(status, code) or wait a few minutes for the link to expire.", EXIT_API)
            if code == "invalid_login_hint":
                die("Notra didn't accept that email (--email); check it and try again.", EXIT_USAGE)
            die(f"couldn't create an approval link: {error}", EXIT_API)
        die("couldn't create an approval link", EXIT_API)

    def complete_claim(self, user_code):
        token = claim_token_of(self.entry)
        if not token:
            die("the stored identity has no claim token; start the hand-off again", EXIT_USAGE)
        _, ver = http("POST", f"{self.issuer}/agent/identity/claim/complete",
                      {"claim_token": token, "user_code": user_code})
        if not dig(ver, "identity", "assertion"):
            raise ApiError(500, {"error": "claim completed without an identity"}, self.issuer)
        self.entry = {"account": self.entry.get("account", "anonymous"), "claimed": True,
                      "createdAt": self.entry.get("createdAt", now_iso()), "claimedAt": now_iso(), "response": ver}
        self.save()
        self._token = None


def api_base(args):
    return (args.api_base or os.environ.get("NOTRA_API_BASE") or DEFAULT_API_BASE).rstrip("/")


def issuer_of(args):
    return (args.issuer or os.environ.get("NOTRA_OAUTH_ISSUER") or DEFAULT_ISSUER).rstrip("/")


def resource_of(args):
    value = args.resource if args.resource is not None else os.environ.get("NOTRA_API_RESOURCE")
    if value is None:
        return DEFAULT_RESOURCE
    return None if value.strip().lower() in ("", "none") else value.strip()


def api(ident, method, url, body=None, headers=None):
    hdrs = {"Authorization": f"Bearer {ident.access_token()}"}
    hdrs.update(headers or {})
    try:
        return http(method, url, body, hdrs)
    except ApiError as e:
        if e.status == 401:
            ident._token = None
            hdrs["Authorization"] = f"Bearer {ident.access_token()}"
            return http(method, url, body, hdrs)
        raise


def check_folder(folder):
    if not os.path.isdir(folder):
        die(f"{folder} isn't a folder (pass the audit's geo/ folder)")
    return folder


def load_state(folder, required=True):
    path = os.path.join(folder, STATE_FILE)
    if not os.path.exists(path):
        if required:
            die(f"no {STATE_FILE} in {folder}; run `start {folder}` first")
        return {}
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        die(f"can't read {path}: {e}")


def save_state(folder, state):
    state["updatedAt"] = now_iso()
    write_json(os.path.join(folder, STATE_FILE), state)


def merge_status(state, res):
    for key in ("handoffId", "status", "stage", "reviewUrl", "expiresAt"):
        if res.get(key) is not None:
            state[key] = res[key]
    org, project = res.get("organization"), res.get("project")
    if isinstance(org, dict):
        state["organization"] = {k: org.get(k) for k in ("id", "slug", "name")}
    if isinstance(project, dict):
        state["project"] = {k: project.get(k) for k in ("id", "name", "url")}
    scan = res.get("scan")
    if isinstance(scan, dict) and scan.get("id"):
        state["scanId"] = scan["id"]


def print_handoff_info(res):
    s, est = res.get("summary") or {}, res.get("estimate") or {}
    if s:
        print(f"Setup: {s.get('prompts', '?')} prompts ({s.get('brandedPrompts', 0)} branded, tracked but not in "
              f"visibility rates), {s.get('competitors', 0)} competitors, {s.get('nameCollisions', 0)} name "
              f"collisions; engines: {', '.join(s.get('engines') or []) or 'defaults'}; languages: "
              f"{', '.join(s.get('languages') or []) or 'default'}; scans every {s.get('scanIntervalHours', '?')} h")
    if est:
        line = f"Estimate: about {est.get('answersPerScan', '?')} AI answers per scan, {est.get('answersPerMonth', '?')} per month"
        if est.get("recommendedPlan"):
            line += f"; suggested plan: {est['recommendedPlan']}"
        print(line)
    warnings = res.get("warnings") or []
    if warnings:
        print("Notes from Notra:")
        for w in warnings:
            if isinstance(w, dict):
                where = f" ({w['path']})" if w.get("path") else ""
                print(f"  - {w.get('message', w.get('code', ''))}{where}")


def cmd_start(args):
    folder = check_folder(args.folder)
    state = load_state(folder, required=False)
    if (state.get("status") == "pending" and not args.new and state.get("handoffId")
            and state.get("expiresAt", "") > now_iso()):
        print(f"A hand-off is already open: {state.get('reviewUrl')} (expires {state.get('expiresAt')}).")
        print(f"Check it with `status {folder}`, or pass --new to send another.")
        return EXIT_OK
    body = load_or_build(folder, args)
    base = api_base(args)
    ident = Identity(issuer_of(args), resource_of(args), folder, args.email).ensure()
    ident.access_token()
    claim_sent = not ident.claimed
    if claim_sent:
        body = dict(body, claimUrl=ident.claim_url())
    canonical = json.dumps(body, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    key = hashlib.sha256(canonical).hexdigest()
    try:
        status, res = api(ident, "POST", f"{base}/v1/geo/handoffs", canonical, {"Idempotency-Key": key})
    except ApiError as e:
        if e.status == 400:
            die(f"Notra rejected the hand-off: {e}\nFix the audit files (or {HANDOFF_FILE}) and run build again.",
                EXIT_USAGE)
        if e.status == 409:
            die(f"Notra says a hand-off can't be opened right now: {e}", EXIT_API)
        die(f"sending the hand-off failed: {e}", EXIT_API)
    if not res.get("handoffId"):
        die("Notra answered without a handoffId", EXIT_API)
    state = {"handoffId": res["handoffId"], "apiBase": base, "issuer": ident.issuer, "claimSent": claim_sent,
             "createdAt": now_iso(), "writtenBack": False}
    merge_status(state, res)
    save_state(folder, state)
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return EXIT_OK
    if status == 200:
        print("This hand-off was already open; same link as before.")
    print(f"Review link: {res.get('reviewUrl')}")
    print(f"Expires: {res.get('expiresAt')}")
    print()
    print("Tell the person: open the link, check the setup and approve it. You can change the prompts, "
          "competitors, name collisions, engines and languages there first. If your workspace has no plan "
          "yet, you pick one on that page; there is no free trial.", end=" ")
    if claim_sent:
        print("After you approve, Notra shows you a code: tell it to me.")
    else:
        print("I'll see the approval here.")
    print()
    print_handoff_info(res)
    if res.get("humanMessage"):
        print(f"Notra: {res['humanMessage']}")
    print()
    if claim_sent:
        print(f"Next: when the person reads you the code, run `notra_handoff.py code {folder} <CODE>`. "
              "Never guess or make up a code.")
    else:
        print(f"Next: `notra_handoff.py status {folder} --wait`")
    return EXIT_OK


def fetch_status(ident, state):
    base = state.get("apiBase") or DEFAULT_API_BASE
    try:
        _, res = api(ident, "GET", f"{base}/v1/geo/handoffs/{urllib.parse.quote(state['handoffId'], safe='')}")
    except ApiError as e:
        if e.status == 404:
            die("Notra doesn't know this hand-off any more (expired and cleaned up); start a new one with --new",
                EXIT_CLOSED)
        die(f"checking the hand-off failed: {e}", EXIT_API)
    return res


def renew_claim(ident, state, res, force=False):
    if ident.claimed or res.get("status") not in ("pending", "approved"):
        return False
    stage = res.get("stage")
    if stage == "awaiting_code" and res.get("codeReady"):
        return False
    if stage not in ("awaiting_review", "awaiting_payment", "awaiting_code"):
        return False
    expires = iso_ts(ident.entry.get("attemptExpiresAt") if ident.entry else None)
    if not force and expires and expires > time.time() + 5:
        return False
    base = state.get("apiBase") or DEFAULT_API_BASE
    try:
        uri = ident.claim_url()
        api(ident, "POST", f"{base}/v1/geo/handoffs/{urllib.parse.quote(state['handoffId'], safe='')}/claim",
            {"claimUrl": uri})
    except ApiError as e:
        note(f"couldn't renew the approval link yet ({e}); trying again shortly")
        return False
    note("sent Notra a fresh approval link for " + str(ident.entry.get("loginHint") or "the person"))
    return True


def ident_for_state(args, state, folder):
    issuer = state.get("issuer") or issuer_of(args)
    return Identity(issuer, resource_of(args), folder)


def report_status(res, folder):
    stage, status = res.get("stage"), res.get("status")
    print(f"Status: {status} · stage: {stage}")
    print(res.get("humanMessage") or STAGE_MESSAGES.get(stage, ""))
    if status == "pending" and stage == "awaiting_review" and res.get("reviewUrl"):
        print(f"Review link: {res['reviewUrl']} (expires {res.get('expiresAt')})")


def closed(res):
    if res.get("status") in ("denied", "expired"):
        print("The person denied the hand-off." if res["status"] == "denied"
              else "The hand-off expired before it was approved. Start a new one with `start --new`.")
        return True
    return False


def cmd_status(args):
    folder = check_folder(args.folder)
    state = load_state(folder)
    ident = ident_for_state(args, state, folder)
    force_renew = False
    if args.email and ident.entry and args.email.strip().lower() != str(ident.entry.get("loginHint", "")).lower():
        ident.login_hint = args.email.strip()
        force_renew = True
    deadline = time.time() + args.timeout * 60
    last = None
    while True:
        res = fetch_status(ident, state)
        merge_status(state, res)
        save_state(folder, state)
        if force_renew and renew_claim(ident, state, res, force=True):
            force_renew = False
            continue
        force_renew = False
        key = (res.get("status"), res.get("stage"), res.get("humanMessage"))
        if key != last and not args.json:
            report_status(res, folder)
            last = key
        if closed(res):
            return EXIT_CLOSED
        if args.wait and renew_claim(ident, state, res):
            continue
        waiting = (res.get("status") in ("pending", "approved")
                   and (res.get("stage") in ("awaiting_review", "awaiting_payment", "applying")
                        or (res.get("stage") == "awaiting_code" and not res.get("codeReady"))))
        if not args.wait or not waiting:
            break
        if time.time() > deadline:
            print(f"Still {res.get('stage')} after {args.timeout} minutes; run status again later.")
            return EXIT_OK
        time.sleep(max(2, int(res.get("intervalSeconds") or 5)))
    if args.json:
        print(json.dumps(res, indent=2, ensure_ascii=False))
    if res.get("stage") == "awaiting_code" and res.get("codeReady"):
        print(f"Ask the person for the code Notra is showing them, then run `notra_handoff.py code {folder} <CODE>`.")
    elif res.get("stage") == "awaiting_code":
        print("Notra is waiting for a current approval link. If the person signs in to Notra with a different email "
              f"than {ident.entry.get('loginHint') if ident.entry else 'the one you sent'}, ask for it and run "
              f"`notra_handoff.py status {folder} --wait --email <their email>`.")
    if res.get("status") == "approved" and res.get("applied"):
        finish(folder, state, res)
    return EXIT_OK


def cmd_code(args):
    folder = check_folder(args.folder)
    state = load_state(folder)
    ident = ident_for_state(args, state, folder)
    user_code = args.code.strip()
    if not user_code:
        die("pass the code the person read from the Notra page")
    if ident.claimed:
        note("this identity is already approved; no code needed")
    else:
        if not ident.entry:
            die("no stored identity to complete; start the hand-off again", EXIT_USAGE)
        try:
            ident.complete_claim(user_code)
        except ApiError as e:
            c = e.code
            if c == "claim_not_confirmed":
                die("the person hasn't finished on the Notra page yet. Wait for them, then run code again.", EXIT_API)
            if c == "invalid_user_code":
                die("that code is wrong. Ask the person to read it again (don't guess).", EXIT_USAGE)
            if c == "user_code_expired":
                uri = ident.claim_url()
                base = state.get("apiBase") or DEFAULT_API_BASE
                try:
                    api(ident, "POST", f"{base}/v1/geo/handoffs/{urllib.parse.quote(state['handoffId'], safe='')}/claim",
                        {"claimUrl": uri})
                except ApiError as e2:
                    die(f"the code expired and a new link couldn't be attached: {e2}", EXIT_API)
                die("that code expired. A new one is ready: ask the person to reload the review page "
                    f"({state.get('reviewUrl')}) and read you the new code.", EXIT_API)
            if c == "claim_denied":
                die("the person denied the approval in Notra.", EXIT_CLOSED)
            if c in ("organization_selection_required", "stale_organization_selection"):
                die("the person needs to pick the workspace again on the Notra page, then read you the code.", EXIT_API)
            if c in ("claim_expired", "already_claimed", "invalid_claim_token"):
                die(f"this approval can't be completed any more ({c}); start a new hand-off with `start --new`.",
                    EXIT_CLOSED)
            die(f"completing the approval failed: {e}", EXIT_API)
        print("Code accepted. This agent identity is now linked to the person's Notra account.")
    deadline = time.time() + 120
    while True:
        res = fetch_status(ident, state)
        merge_status(state, res)
        save_state(folder, state)
        if closed(res):
            return EXIT_CLOSED
        if res.get("status") == "approved" and res.get("applied") and res.get("stage") == "complete":
            break
        if time.time() > deadline:
            report_status(res, folder)
            print(f"Not finished yet; run `notra_handoff.py status {folder} --wait`.")
            return EXIT_OK
        time.sleep(max(2, int(res.get("intervalSeconds") or 5)))
    report_status(res, folder)
    finish(folder, state, res)
    return EXIT_OK


def cmd_finish(args):
    folder = check_folder(args.folder)
    state = load_state(folder)
    ident = ident_for_state(args, state, folder)
    res = fetch_status(ident, state)
    merge_status(state, res)
    save_state(folder, state)
    if closed(res):
        return EXIT_CLOSED
    if not (res.get("status") == "approved" and res.get("applied")):
        report_status(res, folder)
        print("Nothing to write back yet.")
        return EXIT_OK
    finish(folder, state, res)
    return EXIT_OK


def finish(folder, state, res):
    project, org = res.get("project") or {}, res.get("organization") or {}
    applied, mcp = res.get("applied") or {}, res.get("mcp") or {}
    print()
    if project:
        print(f"Notra project: {project.get('name')} ({project.get('id')})")
        if project.get("url"):
            print(f"Open it: {project['url']}")
    if org:
        print(f"Workspace: {org.get('name')} ({org.get('slug')})")
    print(f"Added: {applied.get('prompts', 0)} prompts, {applied.get('competitors', 0)} competitors, "
          f"{applied.get('nameCollisions', 0)} name collisions")
    scan = res.get("scan") or {}
    if scan.get("error"):
        print(f"First scan didn't start: {scan['error']}")
    elif scan.get("id"):
        print(f"First scan started ({scan['id']}). `notra_handoff.py wait-scan {folder}` tells you when it's done.")

    ids = {str(p.get("ref")): str(p.get("id")) for p in applied.get("promptIds") or []
           if isinstance(p, dict) and p.get("ref") and p.get("id")}
    write_scope(folder, project.get("id"), org)
    if ids:
        n = write_prompt_ids(os.path.join(folder, "prompts.md"), ids)
        print(f"Wrote {n} Notra prompt ids into prompts.md (notra_id column)")
    state["writtenBack"] = True
    save_state(folder, state)

    clients = mcp.get("clients") or []
    print()
    print("Connect Notra's MCP server, then continue in Notra mode (references/notra.md):")
    if clients:
        for c in clients:
            print(f"  {c.get('name')}: {c.get('instructions')}")
            if c.get("command"):
                print(f"    {c['command']}")
    elif org.get("slug"):
        print(f"  Claude Code: claude mcp add --transport http notra https://mcp.usenotra.com/mcp/{org['slug']}")
        print("  Other clients: add the same URL as a remote MCP server; sign-in happens in the browser.")
    if mcp.get("url") and not clients:
        print(f"  Server URL: {mcp['url']}")


def write_scope(folder, project_id, org):
    path = os.path.join(folder, "scope.json")
    if not project_id:
        return
    if not os.path.exists(path):
        print(f"No scope.json to update; the Notra project id is {project_id}"
              + (f" in workspace {org.get('slug')}" if org.get("slug") else ""))
        return
    try:
        with open(path, encoding="utf-8") as f:
            scope = json.load(f)
    except (OSError, ValueError) as e:
        note(f"couldn't update {path} ({e}); the Notra project id is {project_id}")
        return
    if not isinstance(scope, dict):
        return
    scope["notra_project_id"] = project_id
    if org.get("slug"):
        scope["notra_workspace"] = org["slug"]
    write_json(path, scope)
    print(f"Saved the project id in {path}")


def write_prompt_ids(path, ids):
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    out, header, col, id_col, filled = [], None, None, None, 0
    for line in lines:
        if not line.strip().startswith("|"):
            header = None
            out.append(line)
            continue
        cells = split_row(line)
        lead = line[:len(line) - len(line.lstrip())]
        if header is None:
            lowered = [c.lower() for c in cells]
            if "id" in lowered and "prompt" in lowered:
                header, id_col = lowered, lowered.index("id")
                if "notra_id" in lowered:
                    col = lowered.index("notra_id")
                else:
                    col = len(cells)
                    cells.append("notra_id")
                out.append(join_row(lead, cells))
            else:
                header = []
                out.append(line)
            continue
        if not header:
            out.append(line)
            continue
        if is_separator(cells):
            while len(cells) <= col:
                cells.append("---")
            out.append(join_row(lead, cells))
            continue
        while len(cells) <= col:
            cells.append("")
        ref = cells[id_col] if id_col < len(cells) else ""
        if ref in ids:
            cells[col] = ids[ref]
            filled += 1
        out.append(join_row(lead, cells))
    write_text(path, "\n".join(out))
    return filled


def join_row(lead, cells):
    return lead + "| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |"


def cmd_wait_scan(args):
    folder = check_folder(args.folder)
    state = load_state(folder, required=False)
    project_id = args.project or dig(state, "project", "id")
    if not project_id:
        scope_path = os.path.join(folder, "scope.json")
        if os.path.exists(scope_path):
            with open(scope_path, encoding="utf-8") as f:
                project_id = (json.load(f) or {}).get("notra_project_id")
    if not project_id:
        die("no Notra project id yet; finish the hand-off first or pass --project")
    base = state.get("apiBase") or api_base(args)
    ident = Identity(state.get("issuer") or issuer_of(args), resource_of(args), folder)
    if not ident.entry:
        die("no stored Notra agent identity; run the hand-off first", EXIT_USAGE)
    headers = {}
    org_id = dig(state, "organization", "id")
    if org_id:
        headers["X-Notra-Organization-Id"] = org_id
    url = f"{base}/v1/projects/{urllib.parse.quote(str(project_id), safe='')}/geo/scans?limit=1"
    deadline = time.time() + args.timeout * 60
    last = None
    while True:
        try:
            _, res = api(ident, "GET", url, headers=headers)
        except ApiError as e:
            die(f"checking scans failed: {e}", EXIT_API)
        scan = latest_scan(res)
        if scan is None:
            line = "No scan yet."
        else:
            summary = scan.get("summary") or scan.get("progress") or {}
            done_n, planned = summary.get("completedChecks"), summary.get("plannedChecks")
            line = f"Scan {scan.get('id', '')}: {scan.get('status', 'unknown')}"
            if done_n is not None:
                line += f", {done_n}" + (f" of {planned}" if planned else "") + " answers"
        if line != last:
            print(line, flush=True)
            last = line
        status = str((scan or {}).get("status") or "").lower()
        if scan is not None and (status in ("completed", "complete", "succeeded", "done") or
                                 (scan.get("finishedAt") and status != "failed")):
            print("The first scan has finished; Notra has data to read.")
            return EXIT_OK
        if status == "failed":
            print(f"The scan failed: {scan.get('errorMessage') or scan.get('errorCode') or 'no reason given'}")
            return EXIT_API
        if time.time() > deadline:
            print(f"Not finished after {args.timeout} minutes; check later with list_geo_scans or run this again.")
            return EXIT_OK
        time.sleep(args.interval)


def latest_scan(res):
    rows = res
    if isinstance(res, dict):
        rows = None
        for k in ("scans", "items", "data", "results"):
            if isinstance(res.get(k), list):
                rows = res[k]
                break
        if rows is None and res.get("status"):
            return res
    if isinstance(rows, list) and rows and isinstance(rows[0], dict):
        return rows[0]
    return None


def cmd_forget(args):
    issuer = issuer_of(args)
    entry = load_identities()["identities"].get(issuer)
    if not entry:
        print(f"No stored identity for {issuer}.")
        return EXIT_OK
    if not args.yes:
        print(f"This revokes and deletes the Notra agent identity for {issuer} in {identity_path()}. "
              "Any hand-off it opened can no longer be checked from here. Run again with --yes.")
        return EXIT_USAGE
    if not args.local_only:
        rt = refresh_token_of(entry)
        form = ({"token_type_hint": "refresh_token", "token": rt} if rt else
                {"token_type_hint": "identity_assertion", "token": assertion_of(entry) or ""})
        try:
            http("POST", f"{issuer}/oauth2/revoke", form, form=True)
        except ApiError as e:
            die(f"revoking failed ({e}); nothing deleted. Retry, or pass --local-only to delete the file anyway.",
                EXIT_API)
    save_identity(issuer, None)
    remaining = load_identities()["identities"]
    if not remaining:
        os.remove(identity_path())
    print("Forgot the Notra agent identity." + (" It was revoked first." if not args.local_only else ""))
    return EXIT_OK


COMMANDS = ("build", "start", "status", "code", "finish", "wait-scan", "forget")


def main():
    conn = argparse.ArgumentParser(add_help=False)
    conn.add_argument("--api-base", help=f"Notra API (default $NOTRA_API_BASE or {DEFAULT_API_BASE})")
    conn.add_argument("--issuer", help=f"agent identity issuer (default $NOTRA_OAUTH_ISSUER or {DEFAULT_ISSUER})")
    conn.add_argument("--resource", help=f"token audience (default $NOTRA_API_RESOURCE or {DEFAULT_RESOURCE}); 'none' sends no resource")

    shape = argparse.ArgumentParser(add_help=False)
    g = shape.add_argument_group("what to send (all can be changed on the review page)")
    g.add_argument("--plan-tier", choices=TIERS, help="plan to preselect when the workspace has none; omit unless "
                   "the person picked one")
    g.add_argument("--plan-interval", choices=INTERVALS, help="billing interval for --plan-tier (default month)")
    g.add_argument("--cadence", choices=CADENCES, help="how often Notra scans (default weekly)")
    g.add_argument("--engines", help="comma-separated, e.g. chatgpt,perplexity,google_ai_overview (default: the "
                   "scope's engines, else Notra's defaults)")
    g.add_argument("--languages", help="comma-separated names or codes, up to 4 (default: the scope's languages, "
                   "else from markets)")
    g.add_argument("--no-scan", action="store_true", help="don't start the first scan on approval")
    g.add_argument("--agent-name", help=f"name shown on the review page (default '{DEFAULT_AGENT_NAME}')")

    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True, metavar="command")
    b = sub.add_parser("build", parents=[shape], help="write <folder>/notra-handoff.json and show it; sends nothing",
                       description="Build the hand-off request from scope.json (or brand.json) and prompts.md, write "
                       "it to <folder>/notra-handoff.json and print what it contains. Sends nothing.")
    b.add_argument("folder", help="the audit's geo/ folder")
    s = sub.add_parser("start", parents=[shape, conn], help="send the hand-off and print the review link",
                       description="Send the hand-off to Notra and print the link the person approves it on. Uses "
                       "<folder>/notra-handoff.json when it is newer than the audit files, else builds it first.")
    s.add_argument("folder", help="the audit's geo/ folder")
    s.add_argument("--rebuild", action="store_true", help="rebuild notra-handoff.json from the audit files first")
    s.add_argument("--new", action="store_true", help="send a new hand-off even if one is still open")
    s.add_argument("--email", help="the email the person signs in to Notra with (needed for a new approval link)")
    s.add_argument("--json", action="store_true", help="print Notra's response as JSON")
    st = sub.add_parser("status", parents=[conn], help="show where the hand-off is",
                        description="Show the hand-off's status and what to do next. Writes the Notra ids back once "
                        "it is complete.")
    st.add_argument("folder", help="the audit's geo/ folder")
    st.add_argument("--wait", action="store_true", help="poll until the person acts (approves, denies, or a code is "
                    "needed)")
    st.add_argument("--timeout", type=int, default=30, help="minutes to wait with --wait (default 30)")
    st.add_argument("--json", action="store_true", help="print Notra's response as JSON")
    st.add_argument("--email", help="the email the person signs in to Notra with, when it differs from the one "
                    "sent with start; sends a new approval link for it")
    c = sub.add_parser("code", parents=[conn], help="submit the code the person read from Notra",
                       description="Submit the code Notra showed the person after they approved. Only ever pass a "
                       "code the person gave you. Then writes the Notra ids back into the folder.")
    c.add_argument("folder", help="the audit's geo/ folder")
    c.add_argument("code", help="the code exactly as the person read it")
    f = sub.add_parser("finish", parents=[conn], help="write the Notra ids back once the hand-off is complete",
                       description="Fetch the hand-off and, when it is complete, write notra_project_id into "
                       "scope.json and a notra_id column into prompts.md, then print the MCP setup.")
    f.add_argument("folder", help="the audit's geo/ folder")
    w = sub.add_parser("wait-scan", parents=[conn], help="wait until the first scan has finished",
                       description="Poll the project's latest scan until it finishes, so you know Notra has data.")
    w.add_argument("folder", help="the audit's geo/ folder")
    w.add_argument("--project", help="Notra project id (default: from the hand-off or scope.json)")
    w.add_argument("--timeout", type=int, default=45, help="minutes to wait (default 45)")
    w.add_argument("--interval", type=int, default=30, help="seconds between checks (default 30)")
    fo = sub.add_parser("forget", parents=[conn], help="revoke and delete the stored agent identity",
                        description=f"Revoke the stored Notra agent identity and delete it from {identity_path()}.")
    fo.add_argument("--yes", action="store_true", help="confirm")
    fo.add_argument("--local-only", action="store_true", help="delete the file without revoking first")

    argv = sys.argv[1:]
    if argv and argv[0] not in COMMANDS and not argv[0].startswith("-"):
        argv = ["start"] + argv
    args = ap.parse_args(argv)
    handlers = {"build": cmd_build, "start": cmd_start, "status": cmd_status, "code": cmd_code,
                "finish": cmd_finish, "wait-scan": cmd_wait_scan, "forget": cmd_forget}
    try:
        sys.exit(handlers[args.cmd](args))
    except ApiError as e:
        die(str(e), EXIT_API)
    except KeyboardInterrupt:
        sys.exit(130)


if __name__ == "__main__":
    main()
