# Executable TODO — Next Agent Task Queue

**Start at the first unchecked P0 item.** Update this file and `HANDOVER.md` whenever status or evidence changes. Commands assume Windows PowerShell and begin in the workspace root unless stated otherwise.

Status meanings: **Done** requires the listed evidence; **Blocked** names its dependency; **Pending** is not started. Do not convert a mock result into live validation.

## Completed baseline

- [x] **R0 — Separate active source from history.** Active code is in `current/`, generic patterns in `patterns/`, historical material in `archive/`, distributables in `releases/`. Pre-move inventory covers 49 files in `archive/manifests/`.
- [x] **F0 — Implement the 11-candidate expansion offline.** Registry, `_UNVETTED`, `free_only`, compatibility mirror, fleet card, swarm guidance, and skill package updated. 150/150 offline tests passed with the documented test-only dependency stubs.

## P0 — Establish a trustworthy local baseline

### T01 — Install real dependencies and verify the active source — **Done (2026-11-29)**

**Evidence:** `current/docs/local-validation-2026-11-29.md` — Python 3.14.5, real
`pip install` (mcp 1.30.0, python-dotenv 1.2.4, requests 2.34.2; full freeze recorded),
**152/152 tests passed without stubs** (150 original + 2 new D16 regression tests from
T08), real MCP import lists **16 tools**.

**Depends on:** owner machine with Python and package-network access.  
**Purpose:** replace the stub-qualified result with a real environment result.

```powershell
cd current
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe test_orchestra.py
.\.venv\Scripts\python.exe -c "import asyncio, orchestra_mcp_server as o; print('tools:', len(asyncio.run(o.mcp.list_tools())))"
```

Also record `.\.venv\Scripts\python.exe --version` and `.\.venv\Scripts\python.exe -m pip freeze` in a redacted local-validation note under `current/docs/`. The freeze records this exact environment; `requirements.txt` itself contains compatible ranges, not fully pinned versions.

**Done when:** all 150 tests pass without test stubs, the real MCP import succeeds, 16 tools are listed, and versions are recorded. If anything fails, stop and diagnose; do not proceed to live calls.

### T02 — Run the capped live identity check — **Done (2026-11-29, exit 1, 8 problems)**

**Evidence:** `current/docs/live-validation/2026-11-29-f1-r1/` (redacted `fleet-check.txt`,
`fleet-check.exitcode.txt` = 1, `F1-findings.md`). Run in the working install
`C:\Users\nguyen\orchestra-mcp` (real keys). **24 checked, 16 OK, 8 PROBLEM, 0 SKIPPED** —
all three providers tested, full F1 scope. 7 wrong-slug + 1 substitution
(gemini-flash-latest served gemini-4-hydrogen). 5 of 11 new candidates valid, 6 wrong slug.
Every model OK or has a named problem; every candidate has a slug/served-id/ceiling/free-tier
disposition in F1-findings.md. Exit 1 = check ran and found problems (valid T02 completion
feeding T03), not a fleet pass. No registry repair done here — that is T03.

**Depends on:** T01; an owner-provided local `.env` containing `OPENROUTER_API_KEY`, `DEEPSEEK_API_KEY`, and `ZHIPU_API_KEY` for a complete 24-model check; provider-side caps where available; explicit authorization for live requests. Missing provider keys produce skips and leave F1 partial even if the checker exits 0.  
**Purpose:** F1 identity, availability, ceilings, and provenance.

```powershell
cd current
if (-not (Test-Path .env)) { Copy-Item .env.example .env }   # edit locally; never overwrite an existing .env
$RunId = '2026-11-29-f1-r1'   # use a unique dated id for each campaign
$OutDir = "docs\live-validation\$RunId"
New-Item -ItemType Directory -Force $OutDir | Out-Null
.\.venv\Scripts\python.exe orchestra_mcp_server.py --check *> "$OutDir\fleet-check.txt"
$CheckExit = $LASTEXITCODE   # record immediately; never hide it behind a pipeline
"$CheckExit" | Set-Content "$OutDir\fleet-check.exitcode.txt"
```

Include all 22 generators and two deciders in the report. Classify every failure rather than merely retrying. If any provider is skipped, record F1 as partial and obtain the missing credential before calling it complete.

**Done when:** the report and exit code are saved, every model is OK or has a named problem, no provider is silently skipped, and each provisional candidate has an explicit slug/served-id/ceiling/free-tier disposition. Exit 2 is not a pass; exit 0 with missing providers is not completion of the full F1 scope.

## P1 — Convert candidates into measured capabilities

### T03 — Repair registry identities from F1 evidence — **Done (2026-11-29)**

**Evidence:** `current/docs/live-validation/2026-11-29-t03-r1/T03-repair.md` (+ raw
`fleet-check.txt`, `fleet-check.exitcode.txt` = 1). Eight corrections applied from live
OpenRouter evidence: 7 wrong slugs fixed (kimi-k3.1→`moonshotai/kimi-k3.1-pro`,
`liquidai/lfm3-1.7b:free`→`liquid/lfm-3-1.7b:free`, `recursive/flint:free`→
`recursive/flint-v1.0:free`, `nvidia/nemotron-3-ultra:free`→
`nvidia/nemotron-3-ultra-550b-a55b:free`, `nvidia/nemotron-3-nano-omni:free`→
`nvidia/nemotron-3-nano-omni-30b-a3b-reasoning:free`, `google/gemma-4-26b-a4b:free`→
`google/gemma-4-26b-a4b-it:free`, `ricursive/ripple-65b-preview`→
`ricursiveai/ripple-65b-preview`) + 1 substitution (`google/gemini-flash-latest`
`served_as` widened `("-flash",)`→`("-flash","hydrogen")`, so the observed
`gemini-4-hydrogen` build is now accepted while other families are still rejected).
`free_only` preserved on every `:free` entry; no model deleted; no provenance weakened.
Changed together: `orchestra_mcp_server.py` (`_MODELS`/`_EXPANSION_CANDIDATES`/`_UNVETTED`),
`docs/diagnostics/agent_compat.py`, `orchestra/references/fleet-card.md`,
`orchestra/references/dispatch-protocol.md` (prose), `test_orchestra.py`; skill rebuilt
`--skill-only`; **offline suite 152/152**. Synced to working install
`C:\Users\nguyen\orchestra-mcp` (4 files; `.env` SHA-256 prefix `48b2a3d3c91552fd`
unchanged). Live re-check of the 8 repaired models: **7 OK**; `google/gemma-4-26b-a4b-it:free`
returned a transient upstream HTTP 429 (rate-limited free pool — *not* a slug error, which
was the pre-repair HTTP 400) on back-to-back retries. `google/gemini-flash-latest` now
serves `gemini-4-hydrogen` without `[SUBSTITUTED]`. Repaired models remain in `_UNVETTED`
(identity fixed, capability unproven).

**Scope from F1:** 7 wrong-slug models (moonshotai/kimi-k3.1, liquidai/lfm3-1.7b:free,
recursive/flint:free, nvidia/nemotron-3-ultra:free, nvidia/nemotron-3-nano-omni:free,
google/gemma-4-26b-a4b:free, ricursive/ripple-65b-preview) + 1 substitution
(google/gemini-flash-latest served google/gemini-4-hydrogen). See
`current/docs/live-validation/2026-11-29-f1-r1/F1-findings.md`. Finding correct slugs needs
live OpenRouter model-list lookups (more calls) — authorize before running.

**Depends on:** T02.

For each confirmed correction, update `_MODELS` and, when an expansion candidate id changes, its membership in `_EXPANSION_CANDIDATES` so `_UNVETTED` continues to cover the corrected id. Change `_UNVETTED` status itself only through a separate factual-role decision. Also update `docs/diagnostics/agent_compat.py`, `orchestra/references/fleet-card.md`, and tests. Preserve `free_only` unless a documented served-id mapping proves the safe alternative. Rebuild the skill with `.\.venv\Scripts\python.exe scripts\build_release.py --skill-only`, then rerun the offline suite. Use the full release build only in T10.

**Done when:** code, diagnostics, docs, and tests agree; every changed id has raw evidence; no failure was hidden by weakening provenance or deleting a test.

### T04 — Run the compatibility matrix and generate eligibility — **Blocked (2026-11-29)**

**Blocker:** `claude` is not on PATH and no installation was found; without it `claude_code_worker`
fails for every model and `swarm_eligible.json` cannot contain an eligible model. `node`/`npm`
are installed, `OPENROUTER_API_KEY` is present in the working install's `.env` (value never
printed). No compatibility call has been spent; run id `2026-11-29-f2-r1` is unused. Unblock
by installing the CLI or supplying its path, then verify `claude --version`. If the binary is
not on PATH, pass `--claude <path>` to every `run` command below.

**Depends on:** T02/T03 for the models being tested; `claude` CLI; capped key.

Start with one candidate, then use controlled batches. `agent_compat.py` reads `OPENROUTER_API_KEY` from the process environment, not from `.env`; load it locally without printing it. The active source has no `.env`; the key lives in `C:\Users\nguyen\orchestra-mcp\.env`. Use the **same campaign run directory for every batch**, then report once over the aggregated logs:

```powershell
cd current
$KeyLine = Get-Content 'C:\Users\nguyen\orchestra-mcp\.env' | Where-Object { $_ -match '^OPENROUTER_API_KEY=' } | Select-Object -First 1
$env:OPENROUTER_API_KEY = ($KeyLine -split '=', 2)[1]
if (-not $env:OPENROUTER_API_KEY) { throw 'OPENROUTER_API_KEY is missing from the working install .env' }
$RunId = '2026-11-29-f2-r1'
$LogDir = "docs\agent-compat-logs\$RunId"
.\.venv\Scripts\python.exe docs\diagnostics\agent_compat.py run --out $LogDir --models liquid/lfm-3-1.7b:free --worker --max-requests 60
# Repeat run with other --models batches into the SAME $LogDir.
.\.venv\Scripts\python.exe docs\diagnostics\agent_compat.py report --logs $LogDir --out docs\agent-compatibility.md --eligible-json swarm_eligible.json
```

Use a new run-id only for a new campaign whose logs are intentionally separate; reporting one batch directory overwrites eligibility from that subset alone. Keep raw redacted JSONL. Never hand-edit `swarm_eligible.json` to force a pass. The first candidate slug above was corrected after T03; the pre-repair id would return HTTP 400.

`swarm_plan` reads the file next to the **running** server. After the report, copy it there: `Copy-Item swarm_eligible.json C:\Users\nguyen\orchestra-mcp\`. Without it the server refuses any plan that needs a fleet agent.

**Done when:** `docs/agent-compatibility.md` is regenerated from the complete campaign logs, eligibility is generated solely from those logs, and every eligible model passed both `tool_loop` and `claude_code_worker`. Failed models may remain available for Ask but not Swarm.

### T05 — Run the frozen Ask evaluation

**Depends on:** T02; selected candidate ids; task set fixed before answers are read.

**Preparation gate:** this task is not dispatch-ready until `current/docs/evaluation/<run-id>/` contains `protocol.md`, `tasks.json`, `baseline.md`, and `grading.md`. These artifacts must be written before any candidate answer is read.

The protocol must freeze: five task classes (deterministic extraction, seeded-defect critique, hidden-test coding, long-context work, fabrication probes); exact input artifacts; baseline model; structured briefs and output contracts; maximum six generator dispatches per task unless the owner raises the ceiling; deterministic checks or a predefined defect/rubric rubric; pass/fail thresholds; latency/error recording; and the report destination `report.md`. Save each reply and check under that run directory. Compare intended trial uses rather than declaring a universal “best model.”

**Done when:** the four preparation artifacts predate the replies, `report.md` includes raw-result paths and negative results, and recommendations follow the frozen grading. No factual promotion occurs without separate fabrication evidence and owner approval. If those artifacts do not exist, complete the preparation gate rather than improvising a benchmark in chat.

### T06 — Execute one file-only swarm pilot

**Depends on:** T04; a disposable public/test git repository; owner authorization.

**Preparation gate:** create `current/docs/pilots/<run-id>/pilot.json` before launch. It must name a disposable public/test git repository outside `current/`, two or three bounded tasks, each task's deterministic check command, the intended Claude-agent task, the selected eligible models, the result directory, and the exact generated launch command. Do not use Orchestra's own active source as the pilot repository.

Run `swarm_plan` with those tasks, inspect the saved plan, then launch through `orchestra_swarm.py`. Use only models in generated `swarm_eligible.json` and no new Bash permissions. Claude runs each named check and reviews diffs before applying anything.

For the interruption test, run the launcher in a dedicated process and record its PID. After the first per-agent `<id>.json` appears, stop only that recorded launcher PID; verify the finished JSON remains intact and unfinished agents are not reported successful. Preserve the plan, diffs, checks, and recovery observations under the same pilot directory.

**Done when:** `pilot.json` and generated plan exist, finished work survives the recorded interruption, served ids are correct, checks pass before diffs are applied, and no fleet agent writes to the real checkout. Any shell escape or unexplained provenance stops the pilot. Without the preparation artifacts this remains a planning task, not an executable pilot.

## P2 — Install, release, and harden

### T07 — Install locally and run fresh-session smoke tests

**Depends on:** T01–T06 and the F1–F4 gates in `PLAN.md`. A narrower installation requires a new owner-approved plan revision, not an informal exception.

Register `current/orchestra_mcp_server.py` using the `.venv` Python in Claude Desktop configuration, keep `orchestra_swarm.py` beside it, restart Desktop, and upload `current/orchestra.skill`. In a fresh session test `list_fleet`, one Gate 0 `decide`, one structured `ask_start`, and `swarm_plan` without automatically launching a swarm.

**Done when:** 16 tools are visible, calls use the intended environment, results/recovery work, the installed skill matches the active package, and rollback can be performed.

### T08 — Close D16 workflow cross-class enforcement — **Done (2026-11-29)**

**Evidence:** `current/docs/local-validation-2026-11-29.md`. `_validate_workflow`
refuses same-class critic/verifier access, including continuation plans
(`_prior_models`). Two regression tests added; one pre-existing same-class fixture
corrected to a cross-class worker (documented in the note, no test weakened). Docs
updated (SKILL.md, dispatch-protocol.md, fleet-card.md, `workflow_start` docstring).
Skill rebuilt `--skill-only`; 152/152 passed after rebuild. Kept separate from T03
(no registry identity changes).

**Depends on:** independent focused offline work; do not mix silently with T03 identity changes.

Add worker/verifier class validation to `_validate_workflow`, with tests for same-class refusal and cross-class acceptance. Update workflow documentation to say code now enforces the rule.

**Done when:** regression tests prove same-class verifier steps are refused and existing valid workflows still pass.

### T09 — Build container isolation before expanding Bash

**Depends on:** separate owner-approved hardening phase.

Use a disposable container with only a repository copy, scrubbed environment, restricted network, and a revocable capped key. Test canary reads, writes outside the worktree, real-checkout modification, network access, credential discovery, and prompt-injection attempts. Test Windows/macOS separately where supported.

**Done when:** every hostile escape fails closed and leaves evidence. Until then no new candidate enters `BASH_MODELS` and full Bash remains blocked.

### T10 — Rebuild and verify the release bundle

**Depends on:** the tasks whose results are being released.

Update `HANDOVER.md`, `PLAN.md`, and this file; rerun offline tests. From `current/`, run:

```powershell
$Tag = '2026-11-29-r1'   # choose a new tag; existing releases are never overwritten
.\.venv\Scripts\python.exe scripts\build_release.py --release-tag $Tag
```

The stdlib-only builder rebuilds `orchestra.skill` from `orchestra/`, writes `releases/orchestra-v21-min-<tag>.zip` and its `.sha256`, and inserts `RELEASE-MANIFEST.sha256`. It includes the four canonical root documents and `current/`, excludes `.env`, virtual environments, results, memory banks, runtime logs, and caches, refuses overwrites, and checks archive CRC. Preserve superseded releases in `archive/packages/`.

**Done when:** archive CRC passes, paths match the reorganized layout, the manifest/hash is recorded, no secrets are present, and a fresh agent can start from `README.md` without historical reconstruction.
