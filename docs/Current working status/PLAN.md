# Canonical Execution Plan — Orchestra v21-min Fleet Expansion

**Effective date:** 2026-11-29  
**Supersedes as an execution checklist:** `current/docs/history/UPGRADE-PLAN-v21.md`  
**Task-level sequencing and commands:** `TODO.md`

## Objective

Turn the offline v21-min fleet expansion into a trustworthy local installation without weakening provenance, verification, data boundaries, or cost controls. Expand only through measured gates; do not equate registration with adoption.

## Scope

In scope: local dependency/startup validation, live identity checks, model compatibility, bounded Ask evaluation, a file-only swarm pilot, local MCP/skill installation, release evidence, and later workflow/isolation hardening.

Out of scope for the current release: automatic routing, dynamic fleet management, replacing the decision bench, promoting candidates from screenshot claims, adding image/media transport, unrestricted Bash, or fleet work on private/sensitive repositories.

## Phase gates

| Phase | Purpose | Required work | Exit evidence | Status |
|---|---|---|---|---|
| R0 | Scientific workspace organization | Separate active source, patterns, releases, and archive; preserve manifest; create canonical docs | Four root documents; 49 original files mapped: 41 preserved byte-identical and 8 intentionally updated | **Done** |
| F0 | Offline candidate implementation | Register 11 candidates; unvetted restrictions; free-tier guard; diagnostics and skill docs; tests | 150/150 offline tests; seven-file CRC-valid skill | **Done with stub qualification** |
| P0 | Real local baseline | Install declared dependency ranges in `current/.venv`; rerun tests without stubs; import/start real MCP; freeze exact installed versions | Real 152/152 run (150 + 2 D16 tests), real MCP import with 16 tools, freeze recorded in `current/docs/local-validation-2026-11-29.md` | **Done (2026-11-29)** |
| F1 | Live identity and availability | Capped `fleet_check`; validate slugs, served ids, hosts, ceilings, free-tier behavior, errors, and rate limits | Redacted `fleet_check` report; registry corrections backed by responses; unresolved failures named | **Check + repairs done (2026-11-29): check exit 1 (24 checked / 16 OK / 8 PROBLEM / 0 skipped); T03 applied all 8 corrections from live evidence, re-check of the 8 = 7 OK (gemma transient upstream 429, not a slug error)** |
| F2 | Worker compatibility | Run `agent_compat.py` in controlled batches; generate report and eligibility from raw logs | Updated compatibility matrix; redacted JSONL; generated `swarm_eligible.json`; both gates per eligible model | **Blocked (2026-11-29): F1 closed, but `claude` CLI absent. T04 prepared; no compatibility calls spent; run id `2026-11-29-f2-r1` unused** |
| F3 | Controlled Ask evaluation | Freeze tasks before results: schema extraction, seeded-defect critique, hidden-test code, long-context work, fabrication probes | Fixed baseline; task artifacts; pass/fail, latency, errors, and negative results; no screenshot-derived promotion | F1 closed; T05 not started (may overlap F2) |
| F4 | Limited swarm pilot | One throwaway public/test repo; eligible models only; file tools only; recover and review diffs | Tests pass before applying diffs; served models checked; killed-run recovery demonstrated; no real-checkout writes | Blocked by F2 |
| M6 | Local installation and release | Register MCP server, upload current skill, fresh-session smoke tests, package canonical docs and current source | Real MCP tools visible; Ask/Decide/Swarm planning smoke tests; rollback artifact verified; release manifest | Blocked by F1–F4 |
| H1 | Post-release hardening | Enforce cross-class workflow verification; containerize Bash agents and run hostile escape tests | D16 regression tests; canary/read/write/network escape tests fail closed | D16 **Done (2026-11-29, T08)**; T09 isolation open; no Bash relaxation |

A phase marked blocked must not be represented as complete by running only its mocks. If a gate fails, record the failure and repair or narrow scope; do not silently skip it.

## F1 decision procedure

1. Confirm the key has a provider-side cap and `.env` is ignored.
2. Run the full `--check` once; preserve its redacted output and exit code.
3. For each failure, classify it as wrong slug, unsupported endpoint, host/pin mismatch, ceiling mismatch, free-tier provenance mismatch, rate limit, provider error, or transport defect.
4. Change registry entries only from observed evidence. Update the compatibility mirror, fleet card, and tests together.
5. Re-run offline tests after every registry/provenance change; rerun only the necessary live subset where possible.
6. If a free endpoint omits `:free` even when correctly served, document the raw served id and design an explicit verified mapping. Do not simply remove `free_only` globally.

F1 does not establish quality, factual trust, or swarm eligibility.

## F2/F3 evaluation design

Use small batches and a per-model request cap. Begin with one candidate to validate the harness, then expand. Preserve raw logs with secrets redacted. Eligibility requires both `tool_loop` and `claude_code_worker`; streaming, caching, thinking, and parallel tools are informational unless later promoted to gates.

Freeze F3 tasks and grading before reading answers. Include small and large models on their intended trial uses, not a generic chat contest. Deterministic tests outrank reviewer preference. Token usage totals from screenshots are excluded from scoring. No factual-role promotion occurs without a dedicated fabrication record and explicit owner approval.

## F4 swarm constraints

Use only ids present in the generated eligibility file. Keep `BASH_MODELS` unchanged for this expansion and give every new candidate file tools only. Start with two to three agents on a disposable repository. Claude runs the checks, reviews each diff, and applies only passing work. Test a killed run to confirm finished results survive.

## Hardening policy

T08 may close D16 independently in a focused offline change, but it must not be bundled silently with live registry corrections. T09 requires a disposable container with only a repo copy, scrubbed credentials, restricted network, and successful hostile-agent tests before any broader shell use. Windows and macOS behavior need separate evidence; Linux probe results do not transfer automatically.

## Release and rollback

The current release belongs in `releases/` and must include this root documentation plus `current/`. Build it from `current/` with `python scripts/build_release.py --release-tag <tag>` (or `.venv`'s Python). The stdlib-only builder rebuilds the skill, refuses overwrites, verifies CRC, writes an external `.sha256`, and embeds `RELEASE-MANIFEST.sha256`. Exclude `.env`, virtual environments, results, memory banks, caches, and credentials. Archive superseded releases rather than overwriting them.

Local rollback artifacts:

- `archive/packages/AI-Orchestra-Skill--mainVer20.5.zip` — pre-expansion v21-min snapshot despite its filename.
- `archive/packages/AI-Orchestra-Skill-v21-min-fleet-expansion-pre-reorg.zip` — expansion before workspace reorganization, if retained during release rebuild.
- Historical full-v20.5 commit `7a95b10` is referenced in old documents but is **not available in this non-git workspace**.

A rollback means restoring code and skill together, then rerunning the offline suite and a capped live check. Never roll back to archived v14/v15 sources by accident.
