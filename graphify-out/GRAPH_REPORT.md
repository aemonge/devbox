# Graph Report - devbox  (2026-12-03)

## Corpus Check
- 49 files · ~96,116 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 18 file(s) not represented in the graph (top: (none) 7, .bats 5, .gz 3)

## Summary
- 151 nodes · 130 edges · 21 communities (20 shown, 1 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `39fafcec`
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

## God Nodes (most connected - your core abstractions)
1. `devbox` - 11 edges
2. `Execute` - 11 edges
3. `devbox `pi` launch: repair the bench census, then remove the top three fork storms` - 8 edges
4. `Slices` - 8 edges
5. `Plan` - 7 edges
6. `Plan` - 7 edges
7. `Plan` - 7 edges
8. `pi-subagents-writable-state` - 5 edges
9. `Plan` - 5 edges
10. `Execute` - 5 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Communities (21 total, 1 thin omitted)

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

## Knowledge Gaps
- **101 isolated node(s):** `Added`, `Changed`, `Fixed`, `Added`, `Requirements` (+96 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 122 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **What connects `Added`, `Changed`, `Fixed` to the rest of the system?**
  _101 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Slices` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._