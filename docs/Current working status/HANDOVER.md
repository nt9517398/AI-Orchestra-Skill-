# Handover Letter — 2026-11-29

## To the next agent

You are taking over an Orchestra workspace with a **real local baseline, a completed F1 live identity check, and the F1 repairs applied**. Your job is not to redesign it. **T01 (baseline), T02 (F1 identity check), T03 (F1 registry repair), and T08 (D16) are done**. **T04 (compatibility matrix) is prepared but Blocked: the `claude` CLI is not installed or on PATH**, so no worker gate can pass and no model can be swarm-eligible. Do not run a swarm or install the package as production until the phase gates in `PLAN.md` pass.

The only active source is `current/`. The root-level legacy server and skill that previously made this folder ambiguous have been archived. Older plans are retained for evidence, not instructions.

## 1. Project purpose and current product

Orchestra is a local MCP/skill system in which Claude conducts external models rather than merely answering alone. Its deliberately reduced v21-min surface has three core uses:

- **Ask:** validated JSON briefs become XML envelopes; replies are checked against output contracts. Parallel, adversarial, and workflow paths remain available.
- **Decide:** `typesafe/jev-latest` and `perplexity/pplx-decider-latest` answer typed closed questions with probabilities. They do not generate prose or establish truth.
- **Swarm:** `swarm_plan` allocates 60–70% fleet agents where a whole number permits, otherwise 80–90%, then the nearest share. Fleet agents are headless Claude Code processes in separate git worktrees; Claude reviews every diff.

Memory tools, live fleet checks, asynchronous jobs, result recovery, provenance tags, and save-on-return behavior are retained. Routing, dynamic fleet management, outcome statistics, and automatic seat/promotion logic were removed.

## 2. Changes completed in this takeover

### Fleet expansion

Eleven candidates were added from two owner-supplied screenshots: LiquidAI LFM3 1.7B, Particle 1, Recursive Flint, four NVIDIA Nemotron variants, Google Gemma 4 26B A4B, IBM Granite 4.2 8B, RadixArk DaisyRose 27B, and Ricursive Ripple 65B Preview. Exact ids and intended trial uses are in `current/orchestra/references/fleet-card.md`.

The registry now has **22 generators + 2 deciders**. All eleven additions are in `_UNVETTED`; none may verify facts or keep memory. Every addition uses live output-ceiling resolution with a 64,000 fallback. The eight `:free` entries have a `free_only` response guard against same-name paid-tier substitution. Recursive/Flint and Ricursive/Ripple are separate; Gemma/GOOGLE-OW and Gemini/GOOGLE-CLOSED are separate; all four Nemotron models share NVIDIA-OW.

The candidates were added to `docs/diagnostics/agent_compat.py`, but this only requests future testing. No candidate has a compatibility verdict. None was added to `BASH_MODELS`, and screenshot multimodal labels did not add image/media transport.

### Workspace reorganization

| Previous location | Current location |
|---|---|
| `AI-Orchestra-Skill-v21-min-fleet-expansion/` | `current/` |
| Six root `*SKILL.md` pattern files | `patterns/` |
| Root v14 `orchestra_mcp_server.py` | `archive/legacy-sources/orchestra_mcp_server_v14.py` |
| Root 2026-10-10 `orchestra.skill` | `archive/packages/orchestra-v20-2026-10-10.skill` |
| `Orchestra-files/`, `orchestra-root-versions/` | `archive/legacy-sources/` |
| Old source zips | `archive/packages/` |
| Active pre-expansion historical plan/findings | `current/docs/history/` |
| Pre-v16 `dispatch_log.jsonl` | `archive/logs/dispatch_log.pre-v16.jsonl` |

`archive/manifests/pre-reorganization.sha256` and `pre-reorganization-files.txt` record all 49 files before the move. `reorganization-map.tsv` verifies 41 byte-identical files and 8 intentionally updated files; nothing was intentionally deleted. The active server will create a fresh runtime `dispatch_log.jsonl` beside itself when used. `current/scripts/build_release.py` provides reproducible `--skill-only` and full-release builds with exclusion checks and SHA-256 manifests.

## 3. Evidence and its limits

**Observed (2026-11-29, owner machine, real environment):** `current/.venv` created with
Python 3.14.5; `requirements.txt` installed from the network (mcp 1.30.0,
python-dotenv 1.2.4, requests 2.34.2; exact freeze in
`current/docs/local-validation-2026-11-29.md`). Offline suite **152/152 passed without
stubs** (150 original + 2 D16 regression tests). Real MCP import succeeds and lists
**16 tools**. Skill rebuilt `--skill-only` after the D16 change; suite rerun green.
Earlier offline evidence: 150/150 with test-only stubs; seven-file skill CRC-valid.

**Qualification:** the stub qualification is retired for the offline suite. MCP was
verified by import and `list_tools()`, not by a running transport or Claude Desktop.

**Observed (2026-11-29, F1 live identity check):** run in the working install
`C:\Users\nguyen\orchestra-mcp` (real keys, synced source). `--check` exit 1:
**24 checked, 16 OK, 8 PROBLEM, 0 SKIPPED** — all three providers tested (full F1 scope).
7 wrong-slug + 1 substitution; 5 of 11 new candidates valid, 6 wrong slug. Redacted report,
exit code, and per-candidate dispositions in
`current/docs/live-validation/2026-11-29-f1-r1/`. Registry repair followed in T03 (below).

**Observed (2026-11-29, T03 registry repair):** the 8 F1 problems were repaired from live
OpenRouter evidence — 7 wrong slugs corrected and the gemini `served_as` widened from
`("-flash",)` to `("-flash","hydrogen")` so the observed `gemini-4-hydrogen` build is
accepted while other families are still rejected. `free_only` preserved on every `:free`
entry; no model deleted; no provenance weakened. Changed together: server registry
(`_MODELS`/`_EXPANSION_CANDIDATES`/`_UNVETTED`), `docs/diagnostics/agent_compat.py`,
`orchestra/references/fleet-card.md`, `test_orchestra.py`; skill rebuilt `--skill-only`;
offline suite **152/152**. Synced to the working install `C:\Users\nguyen\orchestra-mcp`
(4 files; `.env` SHA-256 prefix `48b2a3d3c91552fd` unchanged). Live re-check of the 8
repaired models: **7 OK**; `google/gemma-4-26b-a4b-it:free` hit a transient upstream HTTP
429 (Google free-pool rate limit — *not* a slug error, which was the pre-repair HTTP 400)
on back-to-back retries. Its output-ceiling check did run (T03-r1 `fleet-check.txt`: budget
32,768, declared 32,768); its test reply and served model id are not yet confirmed live.
`google/gemini-flash-latest` now serves `gemini-4-hydrogen` without `[SUBSTITUTED]`. Evidence in `current/docs/live-validation/2026-11-29-t03-r1/`.

**Observed (2026-11-29, T04 preparation only):** `claude` is absent from PATH and no
installation was found in the usual npm/local locations; `node` and `npm` are present.
`OPENROUTER_API_KEY` is present in the working install's `.env` (value never printed or
logged). No compatibility call was spent: with no CLI, `claude_code_worker` would fail for
every model and `swarm_eligible.json` would be empty. The stale pre-repair slug in the T04
example command was corrected to `liquid/lfm-3-1.7b:free`. An owner screenshot independently
confirms the Gemma slug `google/gemma-4-26b-a4b-it:free` with a Google AI Studio free provider
(262K context, listed 100% uptime); it does not clear the earlier transient 429.

**Observed (2026-11-30, offline bug fixes):** each failure was reproduced by a new test
before its fix. (1) Swarm and compatibility-worker environments aborted Node on Windows and
did not isolate the home folder: `orchestra_swarm.base_env` now serves both. (2) Fleet diffs
with non-ASCII text were garbled or lost: output is read as UTF-8 and each agent writes an
exact-bytes `<id>.patch`. (3) Replies that errored or stopped mid-stream were tagged OK: they
are now `[ERROR]` or `[TRUNCATED]` with the partial text kept. (4) An unreadable memory bank
was overwritten: it is now reported and left untouched. Offline suite **157/157** with no keys
(Python 3.14.5, mcp 1.30.0). Skill rebuilt `--skill-only`; code synced to the working
install. No live calls; no real `claude` worker run (T04 still blocked). The rebuilt skill
still has to be uploaded to the Claude app, and the running server restarted. Release
`2026-11-29-r1` predates these changes.

**Observed (2026-11-30, offline safety fixes):** same method. (1) The test suite sent the
`.env` key online: it now blanks the keys, and the live drift test needs
`ORCHESTRA_LIVE_TESTS=1`. (2) **Behaviour change:** without `swarm_eligible.json`,
`swarm_plan` offered every OpenRouter model; it now refuses any plan that needs a fleet agent,
so Swarm stays unusable until T04 produces the file beside the running server. (3) Context
marked `sensitive` reached `:free` models: refused, including through workflow outputs.
(4) A fleet task passed on the command line could run commands through a `.cmd` shim or lose
every line after the first: the task now goes to `claude -p` on stdin (verified with a fake
shim only; not yet with the real CLI, which T04 will exercise). (5) The workflow ceiling
counted only finished calls, accepted unchecked task ids and any caller-chosen value: started
calls count, one plan per task runs at a time, and only `ORCHESTRA_MAX_DISPATCHES` raises it.
The ceiling covers workflows only. Offline suite **165/165**. Skill rebuilt and code synced.

**Observed (2026-11-30, offline small fixes):** same method. `call_model`'s description named
11 of 22 ids (now points to `list_fleet()`); `--check` crashed printing text outside the
console code page (now escaped); non-exact provenance rules accepted another lab's model
(the lab must now match; a same-lab variant such as a `-mini` of an unpinned non-exact entry
is still accepted); floating aliases stayed at the 64,000 fallback (the ceiling now comes from
the served build after the first call; `--check` still warns that it cannot compare aliases;
not observed live); a null `instruction`/`instructions` was sent as the text "None" (refused).
Offline suite **170/170**. Skill rebuilt and code synced.

**Rule change (2026-11-30, owner-approved after run1 results were read):** the compatibility
worker's turn limit went from **8 to 30**, now one constant (`orchestra_swarm.MAX_TURNS`)
shared with real fleet agents. Verdicts logged in `docs/agent-compat-logs/run1` before this
change, and the Gemma 4 / Nemotron 3.5 Lightning retest started at 22:32 local, used 8.
Granite 4.2 8B and Flint fixed the bug but hit that limit; they have not been retested, and
whether they finish within 30 is unknown. The worker time limit stays 300 s (fleet agents:
900 s). Keep the earlier rows. Eligibility takes the latest verdict per feature, so report
every attempt and do not retry until a pass. Offline suite **171/171**.

**Observed (2026-11-30, owner-authorized live retest under the 30-turn rule, Claude Code
2.1.332):** only the `claude_code_worker` gate was rerun, one attempt each, in
`C:\Users\nguyen\orchestra-mcp\docs\agent-compat-logs\run1`. Granite 4.2 8B **pass** (10
turns, 130 s; its first attempt failed at 8 turns). Recursive Flint **fail** again: median
fixed, but it never finished and hit 30 turns. The report and `swarm_eligible.json` were
rebuilt from all run1 logs: **7 eligible** (Granite, LFM 3 1.7B, Nemotron Nano Omni,
Nemotron Ultra, Nemotron Super VL, Particle 1, DaisyRose). T04 is **partial**: `claude` is
now installed and run1 covers the 11 expansion candidates only, not the other OpenRouter
models. Earlier "T04 Blocked: CLI absent" statements are superseded.

**Owner decision (2026-11-30): Gemma 4 moves to the paid route.**
`google/gemma-4-26b-a4b-it:free` is removed and `google/gemma-4-26b-a4b-it` replaces it
(GOOGLE-OW, unpinned, unvetted, `exact_served`, no `free_only`; still 22 generators and 11
candidates, now 7 of them `:free`). Evidence: in both run1 compatibility attempts every
logged API request (14 of 14) and both worker runs ended in HTTP 429, after the T03 re-check
also got 429; the model's own behaviour was never tested. The paid id has not had a live
call from this change. A side session reported that OpenRouter lists 15 hosts for it, some
without tool support (not checked here). Old logs, reports and evidence files are unchanged
and still name the `:free` id.

**Observed (2026-12-01, owner-requested live run, 30 turns, one attempt each):** the 8 other
OpenRouter models passed both gates (logs in run1): Muse Ember, Muse Spark, Kimi K3.1 Pro,
Qwen4 Max, Hy4, Gemini Flash (served gemini-4-hydrogen), GPT Terra (gpt-6.1-terra), Grok
(grok-4.7). All 19 harness models now have a verdict; report and `swarm_eligible.json`
rebuilt: **15 eligible**. Failing: Flint, Nemotron 3.5 Lightning, Ripple, paid Gemma 4; they
stay available for Ask. Cost: $0.07 billed for the API tests, about $0.20 with the estimated
worker runs. Limits: (a) the worker and swarm agents send no host pin, and the worker's host
is not recorded, so the Muse and Kimi worker passes are not evidence for their pinned hosts;
(b) `f_pin` compares `wafer/us` with `Wafer` literally, so Kimi's pin check fails and its
later API checks ran unpinned (tool_loop on Wafer and InferenceNet); (c) all four
`BASH_MODELS` are now eligible, so a plan with `bash` and `public_or_test_repo` can get a
shell-enabled agent. T09 isolation is still open.

**Host lock (owner-approved, 2026-12-01; resolves limits (a) and (b) above).** The owner's
OpenRouter log screenshots show where the unlocked agent runs went: Kimi on Fireworks, Muse
Spark on Google Vertex, Muse Ember on Meta, paid Gemma 4 on Darkbloom (one call, then it
stopped: the run1 fail). Now `orchestra_swarm.host_lock` puts the registry pin into
`CLAUDE_CODE_EXTRA_BODY` for swarm agents and the compatibility worker, Gemma 4 is pinned to
Google, `f_pin` accepts `Wafer` for `wafer/us`, and the harness keeps a pinned model locked in
every feature (it used to drop the lock after one rejected pin request; that test expectation
was changed on purpose). Offline suite **174/174**. Real Claude Code 2.1.332 sends the lock
(loopback server); a worker locked to a non-existent host failed with no tokens used.
Live retest, one attempt each: Muse Ember, Muse Spark and Kimi passed both gates locked.
Gemma 4: worker passed locked to Google; its pin request got HTTP 429, so that run's
`tool_loop` pass came from Darkbloom and is not evidence. After the harness fix one locked
`tool_loop` was run, served by Google: pass. **16 eligible.** Google rate-limits Gemma at
times (429), and with no fallback that is a visible failure. `--check` passed for all four
on the text route. The logs do not name the worker's host; the OpenRouter dashboard does.

**Owner decisions (2026-12-01, after the host-lock retest).** (1) Gemma 4 is removed from the
whole fleet, text and swarm; this supersedes every earlier Gemma entry here. The registry has
**21 generators** and 10 expansion candidates; the GOOGLE-OW class is gone. Its logs stay as
evidence, the report marks it "no (removed)", and eligibility now ignores ids that left the
registry: **15 eligible**. (2) Both Muse models choose their own tool calls: the harness skips
`forced_tool` for them and forces nothing in `streaming`. Neither is a gate. The server and
the swarm launcher never forced a tool call, so runtime is unchanged, and the Meta host lock
stays. Older Muse `forced_tool` fails in run1 are left as logged. Offline suite **175/175**;
no live call was made for this change.

**Not observed:** Ask quality (T05), a real swarm diff (T06), Windows shell-scrub behavior, or Claude Desktop installation (T07).

## 4. Immediate next action

**T01, T02, T03, and T08 are done.** Next is **T04**, **Blocked** until the `claude` CLI is
installed or an existing path is supplied. Verify with `claude --version`, then run the
corrected T04 command in `TODO.md`: load `OPENROUTER_API_KEY` from the working install's
`.env` into the process environment without printing it, start with one candidate, and use
one campaign log directory for all batches. `agent_compat.py --worker` needs the CLI for
the `claude_code_worker` gate. T03 fixed identity but not capability: every repaired
candidate is still `_UNVETTED`, so Swarm eligibility must come from generated
`agent_compat.py` logs, never hand-written. No live compatibility calls were made in this
handover; `2026-11-29-f2-r1` is still an unused run id.

The T03 follow-up to re-check `google/gemma-4-26b-a4b-it:free` is closed by the owner
decision of 2026-11-30 (section 3): that id left the registry. Its paid replacement still
needs a first live check (served id, ceiling, both compatibility gates). Do not "fix" a failed live check by deleting the model or
weakening provenance without recording the evidence and decision.

**Working-install git state:** `C:\Users\nguyen\orchestra-mcp` is a git repository on
`master` with no remote. The four T03 files there are byte-identical to `current/`. Its
working tree also holds unrelated pending changes (deleted archives/docs, modified
`.env.example`/`.gitignore`/`requirements.txt`, untracked `SETUP.md`, `fleet_extra.json`,
`orchestra_swarm.py`, `docs/diagnostics/`, `docs/live-validation/`), so a blanket
`git add -A` would mix work. `.env` is ignored (`.gitignore:4`) and its SHA-256 prefix is
still `48b2a3d3c91552fd`. No commit was made; commit only the intended files if asked.

## 5. Known risks and open defects

- **F1 identity risk:** screenshot-derived slugs may be wrong; free providers may omit or normalize `:free` in served ids. A `[SUBSTITUTED]` result must be investigated, not bypassed.
- **Security:** scoped Bash is a permission rule, not containment. Offline probes showed reads/writes outside worktrees remain possible. Full Bash stays blocked until container isolation and hostile-agent tests pass.
- **D16: closed (2026-11-29, T08).** `_validate_workflow` refuses same-class
  critic/verifier access, including continuation plans; regression tests and docs
  updated. See `current/docs/local-validation-2026-11-29.md`.
- **Factual coverage:** only `glm-5.3` and `deepseek-v4-pro` are not barred from factual roles, and neither is a sole source for high-stakes truth. Use deterministic evidence or fetched sources.
- **No local git history in the active workspace:** this workspace is not a git repository (the separate working install is; see section 4). Historical hashes such as `7a95b10` are external references, not locally executable rollback points.
- **Archive naming:** `AI-Orchestra-Skill--mainVer20.5.zip` actually contains the pre-expansion v21-min snapshot, not the full historical v20.5 server. Use it only as the local pre-expansion rollback artifact.

## 6. Handover maintenance

When you finish a task, update its checkbox and evidence in `TODO.md`, revise section 3 here with measured results, and note any changed phase gate in `PLAN.md`. Do not mark live validation complete from mocks. Do not mark a model swarm-eligible without generated `swarm_eligible.json` and traceable raw logs. Preserve failed and negative results; they are release evidence too.
