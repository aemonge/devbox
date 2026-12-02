# Graph Report - devbox  (2026-12-02)

## Corpus Check
- 46 files · ~93,559 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 14 file(s) not represented in the graph (top: (none) 7, .bats 4, .tape 3)

## Summary
- 139 nodes · 119 edges · 20 communities (19 shown, 1 thin omitted)
- Extraction: 100% EXTRACTED · 0% INFERRED · 0% AMBIGUOUS
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `20e224dc`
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
- Changelog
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

## God Nodes (most connected - your core abstractions)
1. `devbox` - 11 edges
2. `Execute` - 11 edges
3. `Slices` - 8 edges
4. `Plan` - 7 edges
5. `Plan` - 7 edges
6. `Plan` - 7 edges
7. `pi-subagents-writable-state` - 5 edges
8. `Plan` - 5 edges
9. `Execute` - 5 edges
10. `<!-- slug -->` - 5 edges

## Surprising Connections (you probably didn't know these)
- None detected - all connections are within the same source files.

## Communities (20 total, 1 thin omitted)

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

### Community 7 - "Changelog"
Cohesion: 0.29
Nodes (6): [0.2.0] - 2026-10-30, Added, Added, Changed, Changelog, [Unreleased]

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

## Knowledge Gaps
- **92 isolated node(s):** `Added`, `Changed`, `Added`, `Requirements`, `Install` (+87 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 112 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **1 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **What connects `Added`, `Changed`, `Added` to the rest of the system?**
  _92 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Slices` be split into smaller, more focused modules?**
  _Cohesion score 0.13333333333333333 - nodes in this community are weakly interconnected._