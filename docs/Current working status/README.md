# Orchestra / Multi-Agent Orchestration

**Workspace status:** reorganized 2026-11-29. Active source is offline-complete and F1 live identity validation with T03 repairs is done; worker compatibility is blocked on the `claude` CLI, and local installation is not complete.

## Read in this order

1. `HANDOVER.md` — current state, changes, evidence, blockers, and the immediate next action.
2. `PLAN.md` — canonical execution plan and phase gates.
3. `TODO.md` — actionable task queue with commands and acceptance criteria.
4. `current/SETUP.md` — installation and Claude Desktop registration details.

Do not start from archived plans or infer current state from a zip filename.

## Purpose

Orchestra lets Claude conduct an external multi-model fleet for three jobs: **Ask** models through structured JSON briefs and output contracts, **Decide** closed questions through Jev + Perplexity Decider, and **Swarm** bounded file-level work across Claude and fleet-driven Claude Code agents. Deterministic checks outrank model agreement.

The active version is **v21-min plus the 2026-11-29 candidate-fleet expansion**. It contains 21 generators and two decision models (Gemma 4 was removed on 2026-12-01). Eleven generators are newly registered screenshot-derived candidates; F1 checked their identities live, but none has a capability or compatibility verdict and none is swarm-eligible.

## Folder contract

| Path | Authority | Contents |
|---|---|---|
| `current/` | **Active source of truth** | MCP server, swarm launcher, tests, diagnostics, skill source/package, setup, and historical technical documents |
| `patterns/` | Reusable reference only | Six generic multi-agent execution-pattern skill documents; not part of the running server |
| `releases/` | Distributable outputs | Current packaged workspace/release artifacts; do not edit by hand |
| `archive/` | Historical evidence only | Older source copies, packages, logs, and preservation manifests; never execute or use as current instructions |

Within `current/`, `orchestra_mcp_server.py` and `orchestra_swarm.py` must remain together. `orchestra/` is the editable skill source; `orchestra.skill` is its generated seven-file package.

## Current evidence

- Offline suite: **152/152 tests passed** on the owner machine with real installed
  dependencies (Python 3.14.5, mcp 1.30.0; no stubs). Real MCP import lists 16 tools.
  See `current/docs/local-validation-2026-11-29.md`.
- D16 closed: workflow validation enforces cross-class critic/verifier steps (T08).
- Skill package: seven files, CRC-valid, rebuilt after the D16 change and again after the T03 registry repair.
- F1 live identity check done (T02): `--check` exit 1, 24 checked / 16 OK / 8 PROBLEM / 0 skipped. T03 then repaired all 8 from live OpenRouter evidence (7 wrong slugs + the gemini-hydrogen substitution); re-check of the 8 = **7 OK**, `google/gemma-4-26b-a4b-it:free` a transient upstream 429 (rate limit, not a slug error). Evidence in `current/docs/live-validation/2026-11-29-t03-r1/`.
- Compatibility matrix (T04) is prepared but **Blocked**: `claude` CLI is absent, so the worker gate cannot pass; no compatibility calls were spent. Still not done: Ask benchmark (T05), a real swarm (T06), and Claude Desktop installation (T07).
- The workspace ships no keys; live checks ran in a separate owner working install holding a local `.env` (never committed, never in releases).

## Non-negotiable operating rules

- Edit only `current/` and the four canonical root documents. Never modify `archive/` to make a fix.
- Keep `.env`, results, memory banks, virtual environments, and credentials out of releases and git.
- All new candidates remain unvetted: no `verifier` or `memory_keeper` role.
- A screenshot, token total, benchmark claim, successful call, or majority vote is not verification.
- `swarm_eligible.json` must be generated from real compatibility logs; never hand-write eligibility.
- New candidates have file tools only. Bash remains restricted and is not isolation.
- Public/test repositories only for fleet agents. Claude reviews and applies every diff.
- Do not make live calls until the owner has configured a capped key and authorized the validation phase.

## Standard commands

Run from this workspace root on Windows:

```powershell
cd current
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe test_orchestra.py
```

The live check is deliberately separate because it makes provider requests:

```powershell
if (-not (Test-Path .env)) { Copy-Item .env.example .env }   # add keys locally; never overwrite an existing .env
.\.venv\Scripts\python.exe orchestra_mcp_server.py --check
```

Exit 0 means something was tested and no problem was found; exit 1 reports a problem; exit 2 means nothing was tested and is not a pass.

## Change-control protocol

For every meaningful state change: update `TODO.md` task status, record evidence in `HANDOVER.md`, change `PLAN.md` if phase scope or order changed, rerun relevant tests, and rebuild with `current/scripts/build_release.py`. Use `--skill-only` for the skill package or `--release-tag <tag>` for a full release. Keep raw validation logs under `current/docs/` with credentials redacted. Archive superseded releases instead of silently overwriting them.

This workspace is not a git repository. Historical commit hashes in old documents are external references, not checkouts available here.
