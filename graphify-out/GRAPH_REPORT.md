# Graph Report - devbox  (2026-12-28)

## Corpus Check
- 60 files · ~62,738 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 19 file(s) not represented in the graph (top: (none) 7, .bats 5, .gz 4)

## Summary
- 629 nodes · 1050 edges · 52 communities (24 shown, 28 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS · INFERRED: 1 edges (avg confidence: 0.5)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d684dc0e`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Slices
- Execute
- devbox
- Plan
- Plan
- Plan
- pi-subagents-writable-state
- [Unreleased]
- Execute
- Execute
- <!-- slug -->
- Devbox agent context
- Investigate
- Brainstorm
- Investigate
- Brainstorm
- Investigate
- Brainstorm
- Debt ledger
- context.md
- devbox `pi` launch: repair the bench census, then remove the top three fork storms
- pi-cache-optimizer-writable-state
- Three pre-existing gate failures: userns probe race, parser TMPDIR, B.9 node shim
- bench-census.py
- install.sh
- manifest.json
- Read-only mounts for pi extension config dirs (ponytail, pi-openappa)

## God Nodes (most connected - your core abstractions)
1. `install.sh script` - 3 edges
2. `fork_name()` - 3 edges
3. `error()` - 2 edges
4. `usage()` - 2 edges
5. `main()` - 2 edges
6. `PROGRAM_NAME` - 1 edges
7. `REMOTE_TARBALL_URL` - 1 edges
8. `Fork census over a `bash -x` trace of a shell script. usage: bench-census.py…` - 1 edges
9. `External command a traced line forks, or None when it runs in-process.` - 1 edges
10. `chunks` - 1 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Import Cycles
- None detected.

## Communities (52 total, 28 thin omitted)

### Community 0 - "Slices"
Cohesion: 0.13
Nodes (14): Estimate, History, Plan, Skills, Slice 0 — bench kit, Slice 1 — pi-parity fixture: green baseline, Slice 2 — host-tool binds: retire the mkdir storm, Slice 3 — Pi state prep + discovery cache batching (+6 more)

### Community 1 - "Execute"
Cohesion: 0.17
Nodes (11): Execute, Slice 0 — bench kit, Slice 1 — pi-parity fixture: green baseline, Slice 2 — host-tool binds: retire the mkdir storm, Slice 3 — Pi state prep + discovery cache batching, Slice 4 — OpenCode preflight: evaluate-and-reject (recorded), Slice 4 — OpenCode preflight: inline the cache hit (CLOSED rejected), Slice 4b — bench per-phase fork attribution (Slice 5 instrument) (+3 more)

### Community 2 - "devbox"
Cohesion: 0.17
Nodes (11): devbox, Development, Filesystem boundary, Install, License, Performance, Requirements, Security scope (+3 more)

### Community 3 - "Plan"
Cohesion: 0.18
Nodes (10): Estimate, History, Plan, Skills, Slice 1 — a worktree target names its gitdir chain at startup, Slice 2 — git fully works in a linked-worktree box by default, Slice 3 — the worktree contract is on the README page, Slices (+2 more)

### Community 4 - "Plan"
Cohesion: 0.18
Nodes (10): Estimate, History, Plan, Skills, Slice 1 — installer remote mode + logo + contract tests, Slice 2 — README face, Slice 3 — showcase tape, Slices (+2 more)

### Community 5 - "Plan"
Cohesion: 0.22
Nodes (8): Goal, Plan, Questions & Decisions, Slice 1 — remove the global mount from the launcher, Slice 2 — align tests and verify, Slice 3 — the walk never mounts the global XDG OpenSpec root, Tasks, Verification

### Community 6 - "pi-subagents-writable-state"
Cohesion: 0.25
Nodes (7): Goal, pi-subagents-writable-state, Questions & Decisions, Slice 1 — policy and contract tests, Slice 2 — docs, Tasks, Verification

### Community 7 - "[Unreleased]"
Cohesion: 0.25
Nodes (7): [0.2.0] - 2026-10-30, Added, Added, Changed, Changelog, Fixed, [Unreleased]

### Community 8 - "Execute"
Cohesion: 0.33
Nodes (5): Execute, Slice 1 — a worktree target names its gitdir chain at startup, Slice 2 — git fully works in a linked-worktree box by default, Slice 3 — the worktree contract is on the README page, Verification receipts — in-box assembly smoke · 2026-11-16T16:19:22Z

### Community 9 - "Execute"
Cohesion: 0.33
Nodes (5): Execute, Slice 1 — installer remote mode + logo + contract tests, Slice 2 — README face, Slice 3 — showcase tape, Verification

### Community 10 - "<!-- slug -->"
Cohesion: 0.33
Nodes (5): Goal, Questions & Decisions, <!-- slug -->, Tasks, Verification

### Community 11 - "Devbox agent context"
Cohesion: 0.40
Nodes (4): Devbox agent context, Filesystem and tools, Git policy, Runtime discovery

### Community 12 - "Investigate"
Cohesion: 0.40
Nodes (4): Alternatives, Findings, Investigate, Verification instruments

### Community 13 - "Brainstorm"
Cohesion: 0.50
Nodes (3): Brainstorm, Pain, Questions

### Community 14 - "Investigate"
Cohesion: 0.50
Nodes (3): Findings, Investigate, Test surface

### Community 15 - "Brainstorm"
Cohesion: 0.50
Nodes (3): Brainstorm, Pain, Questions

### Community 16 - "Investigate"
Cohesion: 0.50
Nodes (3): Findings, Investigate, Test surface

### Community 17 - "Brainstorm"
Cohesion: 0.50
Nodes (3): Brainstorm, Pain, Questions

### Community 18 - "Debt ledger"
Cohesion: 0.50
Nodes (3): Debt ledger, pi-parity-fixture-store-drift — 2026-11-01 (scaffold-devbox-repo-tooling), vhs-render-in-sandbox — 2026-11-01 (scaffold-devbox-repo-tooling)

### Community 20 - "devbox `pi` launch: repair the bench census, then remove the top three fork storms"
Cohesion: 0.18
Nodes (10): Decisions, devbox `pi` launch: repair the bench census, then remove the top three fork storms, Evidence (read-only scout, 2026-12-03, HEAD 39fafce), Gate — host baseline (Human runs), Goal, Host after phase A — 2026-12-03, HEAD 39fafce + working tree (`bin/devbox` +35/−12, census repaired), Host baseline (before phase A) — 2026-12-03, HEAD 39fafce, idle enough (σ 14 ms), Phase A — remove fork storms 1–3 (`bin/devbox`) (+2 more)

### Community 27 - "pi-cache-optimizer-writable-state"
Cohesion: 0.11
Nodes (17): Evidence (read-only scouts, 2026-12-27, HEAD `b4448b6`), Global Constraints, pi-cache-optimizer-writable-state, Questions & Decisions, Review Focus, Slice 1 — policy and contract tests (red → green), Slice 2 — live probe (edit in-box, run on the host), Slice 3 — docs (+9 more)

### Community 37 - "Three pre-existing gate failures: userns probe race, parser TMPDIR, B.9 node shim"
Cohesion: 0.25
Nodes (7): Goal, Questions & Decisions, Slice 1 — `bin/devbox` userns probe, Slice 2 — `bin/test/devbox-parser-test` TMPDIR passthrough, Slice 3 — `bin/test/devbox-live-test` B.9, Three pre-existing gate failures: userns probe race, parser TMPDIR, B.9 node shim, Verification

### Community 41 - "install.sh"
Cohesion: 0.47
Nodes (5): error(), PROGRAM_NAME, REMOTE_TARBALL_URL, install.sh script, usage()

### Community 51 - "Read-only mounts for pi extension config dirs (ponytail, pi-openappa)"
Cohesion: 0.20
Nodes (9): Follow-ups (not in this plan), Goal, Questions & Decisions, Read-only mounts for pi extension config dirs (ponytail, pi-openappa), Review Focus, Slice 1 — loop + parser test (RED → GREEN), Slice 2 — CHANGELOG, Validation follow-up (2026-12-27, test-only) (+1 more)

## Knowledge Gaps
- **2 isolated node(s):** `PROGRAM_NAME`, `REMOTE_TARBALL_URL`
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 321 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **28 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **What connects `PROGRAM_NAME`, `REMOTE_TARBALL_URL` to the rest of the system?**
  _2 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Slices` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._
- **Should `devbox` be split into smaller, more focused modules?**
  _Cohesion score 0.050451612903225806 - nodes in this community are weakly interconnected._
- **Should `devbox-parser-test` be split into smaller, more focused modules?**
  _Cohesion score 0.037037037037037035 - nodes in this community are weakly interconnected._
- **Should `devbox-live-extended-test` be split into smaller, more focused modules?**
  _Cohesion score 0.1038961038961039 - nodes in this community are weakly interconnected._
- **Should `devbox-opencode-preflight-test` be split into smaller, more focused modules?**
  _Cohesion score 0.12105263157894737 - nodes in this community are weakly interconnected._
- **Should `pi-cache-optimizer-writable-state` be split into smaller, more focused modules?**
  _Cohesion score 0.10526315789473684 - nodes in this community are weakly interconnected._