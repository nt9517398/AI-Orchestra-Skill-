#!/usr/bin/env python3
"""orchestra_swarm.py — run Claude Code agents whose model is a fleet model (stdlib only).

A subagent started from Claude Code always uses the session's own Claude model. A fleet agent is
therefore a separate headless `claude -p` process whose API calls go to OpenRouter's
Anthropic-compatible endpoint. This file does three things:

  fleet_count(n)  how many of n agents are fleet agents (60-70%, else 80-90%, else nearest)
  plan(...)       who is a fleet agent, which model drives it, which task it gets
  run             start the fleet agents, each in its own git worktree, and keep every result

Each fleet agent gets: a worktree of HEAD (tracked files only, so an untracked .env is never
there), a scrubbed environment (PATH, an empty home and its one OpenRouter credential; on
Windows also a few system variables), a tool list, a turn cap and a time limit. Its changes come
back as a diff that Claude reviews, and as <id>.patch (exact bytes) to apply. Spend is NOT capped here (Claude Code has no spend flag): set an OpenRouter key limit.

TOOLS ARE PER AGENT. Every fleet agent has file tools. Bash is OFF unless the plan turns it on
for that agent, and then only for the four models in BASH_MODELS, only as the test-runner rule
BASH_RULE (never bare Bash), and only when the caller said the repo is public or a test project.
This is a permission rule, NOT isolation: see swarm.md. A Bash agent can still write and read
outside its worktree, so "never touches the real checkout" holds for file-only agents only.
Bash is also refused while agentmemory runs on this PC (AGENTMEMORY_PORTS).

    python orchestra_swarm.py run --plan results/<id>/plan.json --repo . --out results/<id>
"""
import argparse
import errno
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
from pathlib import Path

BANDS = ((0.60, 0.70), (0.80, 0.90))     # the owner's rule: 60-70%, and 80-90% when that is out of reach
TARGET = 0.65
FILE_TOOLS = ("Read", "Edit", "Write", "Glob", "Grep")     # every fleet agent; no Bash
# The only models that may be given Bash, kept in one place. Any other model gets file tools only,
# even if a plan asks for Bash (the launcher re-checks, so editing plan.json does not widen it).
# The owner's main fleet workforce (2026-12-08): eligible ones are the first automatic picks,
# in this order; the class spread fills the rest. A task that names a model still wins.
PREFERRED = ("radixark/daisyrose-27b", "ibm-granite/granite-4.2-8b")
BASH_MODELS = frozenset({"meta/muse-spark-1.3", "x-ai/grok-latest", "openai/gpt-terra-latest",
                         "qwen/qwen4-max"})
# The one shell permission: the test runner. Checked against Claude Code 2.1.332 with a stub model
# (bashprobe, 2026-11-25): this rule runs `python -m pytest ...`, and `env`, `curl`, `python -c`
# are denied in headless mode. It is never bare "Bash"; the assert makes a bad edit fail on import.
BASH_RULE = "Bash(python -m pytest:*)"
assert BASH_RULE.startswith("Bash(") and BASH_RULE.endswith(")") and len(BASH_RULE) > 10
BASH_GUARD = ("Bash is on for this plan. The public/test-repo flag is the ONLY guard on what the "
              "shell can reach: a permission rule is not isolation. A Bash agent can still read and "
              "write outside its worktree (verified offline), and a test run executes arbitrary "
              "code. With bubblewrap and socat installed the key is hidden from the shell and "
              "outside network is refused; without them every shell command fails closed. Full "
              "Bash stays blocked until container isolation exists.")
DEFAULT_BASE = "https://openrouter.ai/api"
# agentmemory's web, stream, viewer and engine ports. The engine port asks for no password, so
# any program on this PC can probably read and change every stored note: a Bash agent, which
# runs arbitrary code, must not start while agentmemory is up.
# ponytail: the default ports only; an agentmemory moved to other ports is not seen.
AGENTMEMORY_PORTS = (3111, 3112, 3113, 49134)
MAX_TURNS = 30      # per agent; the compatibility worker uses the same, so the gate matches the swarm


def fleet_count(n: int) -> int:
    """Fleet agents among n. A single agent is not a swarm (0: Claude decides). Otherwise the
    count whose share falls in 60-70%; if no whole number does, in 80-90%; if neither, the
    share nearest 65%. At least one agent is always a Claude agent."""
    if n < 2:
        return 0
    for lo, hi in BANDS:
        mid = (lo + hi) / 2
        ok = [f for f in range(1, n) if lo - 1e-9 <= f / n <= hi + 1e-9]
        if ok:
            return min(ok, key=lambda f: (round(abs(f / n - mid), 9), -f))
    return min(range(1, n), key=lambda f: (round(abs(f / n - TARGET), 9), -f))


def band_of(n: int, f: int) -> str:
    share = f / n if n else 0
    for lo, hi in BANDS:
        if lo - 1e-9 <= share <= hi + 1e-9:
            return f"{int(lo * 100)}-{int(hi * 100)}%"
    return "outside both bands (no whole number fits)"


def _spread(models: list, k: int) -> list:
    """k models, round-robin across correlation classes so one lab's blind spot does not
    repeat across the swarm. `models`: dicts with id, klass."""
    by_class = {}
    for m in models:
        by_class.setdefault(m["klass"], []).append(m)
    queues = [list(v) for _, v in sorted(by_class.items())]
    out, i = [], 0
    while len(out) < k and any(queues):
        q = queues[i % len(queues)]
        if q:
            out.append(q.pop(0))
        i += 1
    return out


def agentmemory_ports_in_use() -> list:
    """The AGENTMEMORY_PORTS that are not free on this PC. Taking the port and giving it straight
    back is instant and also notices a program too busy to answer. Any other reason it cannot be
    taken counts as in use; only "this PC has no such address" (no IPv6) does not."""
    def free(port, family, addr):
        try:
            with socket.socket(family, socket.SOCK_STREAM) as s:
                s.setsockopt(socket.SOL_SOCKET, getattr(socket, "SO_EXCLUSIVEADDRUSE",
                                                        socket.SO_REUSEADDR), 1)
                if family == socket.AF_INET6:
                    s.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 1)
                s.bind((addr, port))
            return True
        except OSError as e:
            return e.errno in (errno.EADDRNOTAVAIL, errno.EAFNOSUPPORT,
                               getattr(errno, "WSAEADDRNOTAVAIL", None),
                               getattr(errno, "WSAEAFNOSUPPORT", None))
    places = ((socket.AF_INET, "127.0.0.1"), (socket.AF_INET, "0.0.0.0"),
              (socket.AF_INET6, "::1"), (socket.AF_INET6, "::"))
    return [p for p in AGENTMEMORY_PORTS if not all(free(p, f, a) for f, a in places)]


def resolve_tools(agent: dict, public_or_test_repo: bool) -> dict:
    """What this fleet agent may use. Bash only when the agent asks, the caller vouched for the
    repo, the model is in BASH_MODELS and agentmemory is not running (looked up now: a plan made
    earlier proves nothing); otherwise file tools only, with the reason. Nothing in `agent` except
    `model` and `bash` is trusted: a `tools` list in a plan file is ignored."""
    # No allow rule for the file tools: a bare "Read"/"Write" rule approves ANY path, outside the
    # worktree too (docs/diagnostics/file_probe.py). acceptEdits alone keeps them to the worktree.
    tools, allowed, note = list(FILE_TOOLS), [], ""
    if agent.get("bash"):
        if public_or_test_repo is not True:
            note = "Bash refused: the plan does not say the repo is public or a test project"
        elif agent.get("model") not in BASH_MODELS:
            note = f"Bash refused: {agent.get('model')} is not in BASH_MODELS; file tools only"
        elif ports := agentmemory_ports_in_use():
            note = f"Bash refused: agentmemory may be running (port {', '.join(map(str, ports))})"
        else:
            tools.append("Bash")
            allowed.append(BASH_RULE)
    return {"tools": tools, "allowed": allowed, "bash": "Bash" in tools, "bash_note": note}


def plan(n_agents: int, tasks=None, models=None, public_or_test_repo: bool = False) -> dict:
    """The swarm plan. `tasks`: strings, or dicts {"task": str, "claude_only": bool, "bash": bool}.
    A task marked claude_only (judgment, repository-wide context, anything sensitive) goes to a
    Claude agent. `bash: true` asks for the test-runner shell; it is refused unless
    `public_or_test_repo` is true, and only models in BASH_MODELS get it. `models`: the eligible
    fleet models, dicts with id, wire, klass, max_out."""
    models = list(models or [])
    n = int(n_agents)
    items = []
    for t in (tasks or []):
        d = t if isinstance(t, dict) else {"task": t}
        items.append({"task": str(d.get("task", "")), "claude_only": bool(d.get("claude_only")),
                      "bash": bool(d.get("bash")) and not d.get("claude_only"),
                      "model": str(d.get("model") or "")})
    if items and len(items) != n:
        return {"error": f"{len(items)} tasks for {n} agents: give one task per agent"}
    if n < 1:
        return {"error": "n_agents must be at least 1"}
    by_id = {m["id"]: m for m in models}
    unknown = sorted({d["model"] for d in items if d["model"] and not d["claude_only"]} - set(by_id))
    if unknown:
        return {"error": f"not eligible to drive a fleet agent: {', '.join(unknown)} "
                         "(see swarm_eligible.json)"}
    asks = [f"a{i + 1}" for i, d in enumerate(items) if d["bash"]]
    if asks and public_or_test_repo is not True:
        return {"error": f"Bash was requested for {', '.join(asks)} but the caller did not say the "
                         "repo is public or a test project (public_or_test_repo). Refused: that "
                         "flag is the only guard on what the shell can reach."}
    ports = agentmemory_ports_in_use() if asks else []
    if ports:
        return {"error": f"Bash was requested for {', '.join(asks)} but agentmemory may be running "
                         f"(port {', '.join(map(str, ports))} is in use). A Bash agent could read "
                         "and change every stored note; a password does not close that. Stop "
                         "agentmemory first, or plan without Bash."}
    f = fleet_count(n)
    need_claude = [i for i, d in enumerate(items) if d["claude_only"]]
    if len(need_claude) > n - f:
        f = n - len(need_claude)              # judgment tasks win over the ratio
    if f and not models:
        return {"error": "no eligible fleet model: run the compatibility harness "
                         "(docs/diagnostics/agent_compat.py) and put the swarm_eligible.json it "
                         "writes next to orchestra_mcp_server.py"}
    if f and public_or_test_repo is not True:
        return {"error": "a fleet agent sends file contents to a model provider. Pass "
                         "public_or_test_repo=true only for a public or test project, or mark "
                         "every task claude_only."}
    fleet_slots = [i for i in range(n) if i not in need_claude][:f]
    # a :free model may train on what it is sent: it works only when a task names it
    auto = [m for m in models if not m["id"].endswith(":free")]
    unnamed = [i for i in fleet_slots if not (items and items[i]["model"])]
    if unnamed and not auto:
        return {"error": "only :free models are eligible: name one with \"model\" in each task if "
                         "the provider may train on this project"}
    first = [m for p in PREFERRED for m in auto if m["id"] == p]
    chosen = (first + _spread([m for m in auto if m not in first], len(unnamed)))[:max(1, len(unnamed))]
    bash_pool = [m for m in models if m["id"] in BASH_MODELS]
    agents, k, nb = [], 0, 0
    for i in range(n):
        a = {"id": f"a{i + 1}", "task": items[i]["task"] if items else ""}
        if i in fleet_slots:
            wants = bool(items and items[i]["bash"])
            named = items[i]["model"] if items else ""
            if named:
                m = by_id[named]
            elif wants and bash_pool:                 # a Bash agent goes to a model that may have it
                m, nb = bash_pool[nb % len(bash_pool)], nb + 1
            else:
                m, k = chosen[k % len(chosen)], k + 1
            a.update(driver="fleet", model=m["id"], wire=m["wire"], klass=m["klass"],
                     pin=m.get("pin"),
                     max_out=min(int(m.get("max_out") or 64000), 120000), bash=wants)
            res = resolve_tools(a, public_or_test_repo)
            a.update(tools=[*FILE_TOOLS, *([BASH_RULE] if res["bash"] else [])], bash=res["bash"])
            if res["bash_note"]:
                a["bash_note"] = res["bash_note"]
        else:
            a.update(driver="claude")
        agents.append(a)
    out = {"n": n, "fleet": f, "claude": n - f, "share": round(f / n, 2),
           "band": band_of(n, f) if f else "none", "public_or_test_repo": public_or_test_repo is True,
           "agents": agents}
    if any(a.get("bash") for a in agents):
        out["bash_guard"] = BASH_GUARD
    return out


# ---------------------------------------------------------------------------------------------
# Running fleet agents
# ---------------------------------------------------------------------------------------------

def redact(text: str, key: str) -> str:
    s = str(text or "")
    if key and len(key) >= 8:
        s = s.replace(key, "[REDACTED]")
    return re.sub(r"(?i)(bearer\s+)[A-Za-z0-9._~+/=-]{8,}", r"\1[REDACTED]", s)


# Windows system variables a child process needs. They name folders and shells, never secrets.
WINDOWS_SYSTEM_ENV = ("SystemRoot", "SystemDrive", "ComSpec", "PATHEXT", "ProgramFiles",
                      "ProgramFiles(x86)", "CLAUDE_CODE_GIT_BASH_PATH")


def base_env(home: str) -> dict:
    """PATH and an empty home. On Windows also the system variables above (Node aborts at
    start without SystemRoot), and every per-user folder pointed at `home`, because Windows
    ignores HOME."""
    env = {"PATH": os.environ.get("PATH", ""), "HOME": home}
    if os.name == "nt":
        env.update({k: os.environ[k] for k in WINDOWS_SYSTEM_ENV if k in os.environ})
        env.update(dict.fromkeys(("USERPROFILE", "APPDATA", "LOCALAPPDATA", "TEMP", "TMP"), home))
    return env


def host_lock(pin) -> dict:
    """The variable that makes Claude Code add OpenRouter's host lock to every request body.
    Empty for an unpinned model. No fallback: a host that cannot serve is a visible failure."""
    if not pin:
        return {}
    return {"CLAUDE_CODE_EXTRA_BODY": json.dumps(
        {"provider": {"only": [pin], "allow_fallbacks": False}})}


def agent_env(key: str, base: str, wire: str, home: str, max_out=None, bash: bool = False,
              pin=None) -> dict:
    """Everything the agent may see: base_env() and its one credential. For a Bash
    agent, CLAUDE_CODE_SUBPROCESS_ENV_SCRUB=1 hides the credential from the shell; Claude Code
    needs bubblewrap and socat for it and otherwise fails every shell command (fails closed)."""
    env = {**base_env(home),
           "ANTHROPIC_BASE_URL": base, "ANTHROPIC_AUTH_TOKEN": key, "ANTHROPIC_API_KEY": "",
           "ANTHROPIC_MODEL": wire, "ANTHROPIC_SMALL_FAST_MODEL": wire,
           "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1", **host_lock(pin)}
    if max_out:
        env["CLAUDE_CODE_MAX_OUTPUT_TOKENS"] = str(max_out)
    if bash:
        env["CLAUDE_CODE_SUBPROCESS_ENV_SCRUB"] = "1"
    return env


def agent_command(claude: str, wire: str, max_turns: int, res: dict = None) -> list:
    """The task is NOT here: it goes to claude on stdin. As an argument it would pass through
    cmd.exe when claude is a .cmd file, which runs what follows `&` and cuts at a newline."""
    res = res or resolve_tools({}, False)
    return [claude, "-p", "--model", wire, "--tools", ",".join(res["tools"]),
            "--allowedTools", ",".join(res["allowed"]),
            "--permission-mode", "acceptEdits", "--max-turns", str(max_turns),
            "--strict-mcp-config", "--setting-sources", "", "--output-format", "json"]


# Child output is UTF-8. Left to itself, Python decodes it with the console code page on Windows.
UTF8 = {"encoding": "utf-8", "errors": "replace"}


def _git(repo, *args, runner=subprocess.run, binary=False):
    return runner(["git", "-C", str(repo), *args], capture_output=True, timeout=120,
                  **({} if binary else UTF8))


def run_tree(cmd, *, input=None, timeout=None, capture_output=True, **kw):
    """subprocess.run, except that a timeout ends everything the command started: claude.cmd
    starts claude.exe, and ending only the first left the second running and spending.
    ponytail: Windows only; elsewhere only the first process is ended."""
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          stderr=subprocess.PIPE, **kw) as p:
        try:
            out, err = p.communicate(input, timeout=timeout)
        except BaseException:
            if os.name == "nt":
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True)
            p.kill()
            raise
    return subprocess.CompletedProcess(cmd, p.returncode, out, err)


_JOB = None      # held open for as long as the launcher lives


def end_agents_with_launcher() -> bool:
    """Windows: put the launcher in a job that Windows empties when the launcher goes away,
    however it was stopped (Stop-Process leaves no chance to tidy up). Agents inherit the job.
    ponytail: Windows only; on macOS and Linux a force-stopped launcher still leaves its agents."""
    global _JOB
    if os.name != "nt":
        return False
    import ctypes
    from ctypes import wintypes

    class Basic(ctypes.Structure):
        _fields_ = [("PerProcessUserTimeLimit", ctypes.c_int64),
                    ("PerJobUserTimeLimit", ctypes.c_int64), ("LimitFlags", wintypes.DWORD),
                    ("MinimumWorkingSetSize", ctypes.c_size_t),
                    ("MaximumWorkingSetSize", ctypes.c_size_t),
                    ("ActiveProcessLimit", wintypes.DWORD), ("Affinity", ctypes.c_size_t),
                    ("PriorityClass", wintypes.DWORD), ("SchedulingClass", wintypes.DWORD)]

    class Extended(ctypes.Structure):
        _fields_ = [("Basic", Basic), ("IoInfo", ctypes.c_uint64 * 6),
                    ("ProcessMemoryLimit", ctypes.c_size_t), ("JobMemoryLimit", ctypes.c_size_t),
                    ("PeakProcessMemoryUsed", ctypes.c_size_t),
                    ("PeakJobMemoryUsed", ctypes.c_size_t)]

    k32 = ctypes.WinDLL("kernel32", use_last_error=True)
    k32.CreateJobObjectW.restype = wintypes.HANDLE
    k32.CreateJobObjectW.argtypes = (ctypes.c_void_p, wintypes.LPCWSTR)
    k32.SetInformationJobObject.argtypes = (wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p,
                                            wintypes.DWORD)
    k32.AssignProcessToJobObject.argtypes = (wintypes.HANDLE, wintypes.HANDLE)
    k32.GetCurrentProcess.restype = wintypes.HANDLE
    job, info = k32.CreateJobObjectW(None, None), Extended()
    info.Basic.LimitFlags = 0x2000                       # JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
    if not (job and k32.SetInformationJobObject(job, 9, ctypes.byref(info), ctypes.sizeof(info))
            and k32.AssignProcessToJobObject(job, k32.GetCurrentProcess())):
        sys.stderr.write(f"warning: stopping this launcher will not stop its agents "
                         f"(Windows error {ctypes.get_last_error()})\n")
        return False
    _JOB = job
    return True


def served_by(home: str, key: str) -> dict:
    """The models and hosts that actually answered. The agent's own output only echoes the
    requested id; Claude Code's session file keeps `model` and `provider` of every reply
    (OpenRouter sends both). A file-only agent cannot write there; a Bash agent could."""
    models, hosts = {}, {}
    for f in sorted(Path(home, ".claude", "projects").rglob("*.jsonl")):
        try:
            lines = f.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
        for line in lines:
            try:
                row = json.loads(line)
                msg = row["message"] if row.get("type") == "assistant" else {}
                for seen, field in ((models, "model"), (hosts, "provider")):
                    v = msg.get(field)
                    if isinstance(v, str) and v and not v.startswith("<"):   # <synthetic>: no reply
                        seen[redact(v, key)[:100]] = None
            except (ValueError, KeyError, TypeError, AttributeError, RecursionError):
                continue
    return {"models": list(models), "hosts": list(hosts)}


def run_agent(agent: dict, repo, out_dir, *, claude="claude", base=DEFAULT_BASE, key="",
              timeout=900, max_turns=MAX_TURNS, runner=run_tree,
              public_or_test_repo: bool = False) -> dict:
    """One fleet agent in its own worktree. Never raises; always writes <out_dir>/<id>.json
    (atomically), so a swarm that is killed keeps every agent that finished."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    res = resolve_tools(agent, public_or_test_repo)          # derived here; the plan's list is ignored
    rec = {"id": agent["id"], "model": agent["model"], "wire": agent["wire"],
           "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "status": "failed", "diff": "",
           "tools": res["tools"], "bash": res["bash"], "pin": agent.get("pin"),
           **({"bash_note": res["bash_note"]} if res["bash_note"] else {})}
    t0 = time.time()
    wt = tempfile.mkdtemp(prefix="orchestra-wt-")
    home = tempfile.mkdtemp(prefix="orchestra-home-")
    added = False
    try:
        r = _git(repo, "worktree", "add", "--detach", wt, "HEAD")
        if r.returncode != 0:
            rec["note"] = "could not create a worktree: " + redact(r.stderr, key)[:300]
            return rec
        added = True
        try:
            p = runner(agent_command(claude, agent["wire"], max_turns, res), cwd=wt,
                       capture_output=True, **UTF8, timeout=timeout,
                       input=agent["task"],
                       env=agent_env(key, base, agent["wire"], home, agent.get("max_out"),
                                     res["bash"], agent.get("pin")))
            rec.update(exit=p.returncode, stdout=redact(p.stdout, key)[:5000],
                       stderr=redact(p.stderr, key)[:1000])
        except subprocess.TimeoutExpired:
            rec.update(exit=-1, status="timeout", note=f"no finish within {timeout}s")
        except Exception as e:     # a crash in one agent must not lose the others
            rec.update(exit=-1, note=f"could not run Claude Code: {type(e).__name__}: {e}")
        rec["served"] = served_by(home, key)
        _git(wt, "add", "-A")
        # The patch stays bytes: text mode rewrites CRLF, and decoding loses any byte that is
        # not UTF-8, so the patch would no longer apply. rec["diff"] is the copy for reading.
        raw = _git(wt, "diff", "--cached", "HEAD", binary=True).stdout
        patch = redact(raw.decode("utf-8", "surrogateescape"), key).encode("utf-8",
                                                                          "surrogateescape")
        rec["diff"] = patch.decode("utf-8", "replace")
        target = out_dir / f"{agent['id']}.patch"
        if patch:
            target.write_bytes(patch)
            rec["patch"] = str(target.resolve())
        else:
            target.unlink(missing_ok=True)      # never leave an earlier run's patch behind
        if rec["status"] != "timeout":
            if rec.get("exit") != 0:
                rec["status"] = "failed"
            else:
                rec["status"] = "changed" if rec["diff"].strip() else "no_change"
        return rec
    finally:
        rec["seconds"] = round(time.time() - t0, 1)
        if added:
            _git(repo, "worktree", "remove", "--force", wt)
        shutil.rmtree(wt, ignore_errors=True)
        shutil.rmtree(home, ignore_errors=True)
        final = out_dir / f"{agent['id']}.json"
        tmp = final.with_suffix(".tmp")
        tmp.write_text(json.dumps(rec, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, final)


def overlap_summary(records: list, repo, out_dir) -> dict:
    """Which files each patch touches, and which files more than one agent changed: those patches
    must be merged by hand. `git apply --numstat` only reads a patch."""
    files, owners = {}, {}
    for r in records:
        if r.get("patch"):
            out = _git(repo, "apply", "--numstat", r["patch"]).stdout
            files[r["id"]] = sorted(x.split("\t", 2)[2] for x in out.splitlines() if x.count("\t") >= 2)
    for agent, names in files.items():
        for name in names:
            owners.setdefault(name, []).append(agent)
    summary = {"files": files, "overlaps": {n: a for n, a in owners.items() if len(a) > 1}}
    Path(out_dir).mkdir(parents=True, exist_ok=True)
    (Path(out_dir) / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2),
                                                encoding="utf-8")
    return summary


def run_swarm(plan_obj: dict, repo, out_dir, *, claude="claude", base=DEFAULT_BASE, key="",
              timeout=900, max_turns=MAX_TURNS, parallel=4, runner=run_tree) -> list:
    """Run every fleet agent in the plan, `parallel` at a time. Returns the records."""
    fleet = [a for a in plan_obj.get("agents", []) if a.get("driver") == "fleet"]
    results, lock, sem = [], threading.Lock(), threading.Semaphore(max(1, parallel))

    def one(a):
        with sem:
            r = run_agent(a, repo, out_dir, claude=claude, base=base, key=key, timeout=timeout,
                          max_turns=max_turns, runner=runner,
                          public_or_test_repo=plan_obj.get("public_or_test_repo") is True)
        with lock:
            results.append(r)
    threads = [threading.Thread(target=one, args=(a,)) for a in fleet]
    for t in threads:
        t.start()
    for t in threads:
        t.join()
    records = sorted(results, key=lambda r: r["id"])
    overlap_summary(records, repo, out_dir)
    return records


def _key() -> str:
    """OPENROUTER_API_KEY from the environment, else from the .env next to this file."""
    k = os.environ.get("OPENROUTER_API_KEY", "")
    if k:
        return k
    try:
        for line in (Path(__file__).with_name(".env")).read_text(encoding="utf-8").splitlines():
            m = re.match(r"\s*OPENROUTER_API_KEY\s*=\s*['\"]?([^'\"\s#]+)", line)
            if m:
                return m.group(1)
    except OSError:
        pass
    return ""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Run the fleet agents of a swarm plan.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run")
    r.add_argument("--plan", required=True)
    r.add_argument("--repo", default=".")
    r.add_argument("--out", required=True)
    r.add_argument("--claude", default=shutil.which("claude") or "claude")
    r.add_argument("--base", default=DEFAULT_BASE)
    r.add_argument("--timeout", type=int, default=900)
    r.add_argument("--max-turns", type=int, default=MAX_TURNS)
    r.add_argument("--parallel", type=int, default=4)
    a = ap.parse_args(argv)
    key = _key()
    if not key:
        sys.stderr.write("OPENROUTER_API_KEY is not set; nothing was run.\n")
        return 2
    plan_obj = json.loads(Path(a.plan).read_text(encoding="utf-8"))
    if (any(x.get("driver") == "fleet" for x in plan_obj.get("agents", []))
            and plan_obj.get("public_or_test_repo") is not True):
        sys.stderr.write("the plan does not say the repo is public or a test project; "
                         "nothing was run.\n")
        return 2
    recs = run_swarm(plan_obj, a.repo, a.out, claude=a.claude, base=a.base, key=key,
                     timeout=a.timeout, max_turns=a.max_turns, parallel=a.parallel)
    for rec in recs:
        got = rec.get("served") or {}
        sys.stdout.write(f"{rec['id']} {rec['model']}: {rec['status']} "
                         f"({rec.get('seconds')}s, diff {len(rec['diff'])} chars) served "
                         f"{', '.join(got.get('models') or ['not seen'])} on "
                         f"{', '.join(got.get('hosts') or ['host not seen'])}\n")
    summary = json.loads((Path(a.out) / "summary.json").read_text(encoding="utf-8"))
    for name, agents in summary["overlaps"].items():
        sys.stdout.write(f"overlap: {name} changed by {', '.join(agents)}: merge by hand\n")
    return 0 if recs and all(r["status"] in ("changed", "no_change") for r in recs) else 1


if __name__ == "__main__":
    end_agents_with_launcher()
    raise SystemExit(main())
