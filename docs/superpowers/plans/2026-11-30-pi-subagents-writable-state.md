Status: implemented 2026-11-30

# pi-subagents-writable-state

## Goal

pi-subagents works inside the box: the state it writes under `~/.pi/agent`
joins the machine-local writable closure Pi already uses for `sessions/`.
Today `missions/` and `pi-subagents/` are mounted read-only as unclaimed
root entries, and `profiles/` and `agent-memory/` fall on the per-run tmpfs
and vanish when the box exits.

## Questions & Decisions

- Which paths are pi-subagents state? → `missions`, `pi-subagents`,
  `profiles`, `agent-memory`: every directory under the agent root that
  pi-subagents creates or writes (missions store; version marker and herdr
  run journal; `/subagents-load-profile` output; user-scoped agent memory).
- `chains/`? → Not state. pi-subagents only discovers user chains there;
  authoring them is config, so it stays on the read-only side.
- `agent-plugin-data/`? → Skipped. It is Pi-core plugin data (the
  `PLUGIN_DATA` placeholder), not pi-subagents state.
- `settings.json` and `extensions/subagent/config.json` writes? → Unchanged.
  Read-only; `--allow-pi-config` stays the explicit boundary.
- Worktree location (`worktree: true`)? → No devbox default. pi-subagents
  uses a `worktrees/` folder beside the repo, outside the writable target.
  Setting `PI_SUBAGENTS_WORKTREE_DIR` from devbox would override a
  configured `worktreeProvider` (an error for explicit `worktrunk`) and nest
  checkouts inside the repo; document the launch-time knob instead.
- `--locked`? → Same as every state subdir: ephemeral, nothing persisted.

## Tasks

### Slice 1 — policy and contract tests

- [x] `bin/test/devbox-pi-state-test`: in the local-root scenario, assert
      `missions` is bound writable and never read-only as an unclaimed entry,
      and that an absent host leaf (`profiles`) is created and bound; in the
      machine-local scenario, assert `missions` sources from the state root
      paths: bin/test/devbox-pi-state-test
- [x] `bin/devbox`: add the four names to `PI_AGENT_STATE_SUBDIRS` with a
      one-line why
      check: `bash -n`, shellcheck, shfmt clean; pi-state suite green
      paths: bin/devbox
- [x] `bin/test/devbox-live-test` E.3: add the four names to the in-box
      writable-state probe
      check: live suite green on the host
      paths: bin/test/devbox-live-test

### Slice 2 — docs

- [x] README "Filesystem boundary": one sentence for pi-subagents state
- [x] CHANGELOG `[Unreleased]`: entry
- [x] `bin/devbox-agent-context.md`: one bullet — worktrees default outside
      the target; pass `PI_SUBAGENTS_WORKTREE_DIR` inside the target or
      `--add-rw` before asking for `worktree: true`
      paths: README.md, CHANGELOG.md, bin/devbox-agent-context.md

## Verification

- [x] `just check` exit 0; pi-state, parser, static suites green; live suite
      green on the host
      — receipts: pi-state 24/24 (red first on `missions`, green after the
      array edit), static 155/155, parser 198/198, agent-context 12/12,
      `just check` exit 0 twice (after code, after docs); live suite exit 0,
      81 PASS, E.3 green including the four new leaves
- [x] In-box probe: writes to `missions/`, `pi-subagents/`, `profiles/`,
      `agent-memory/` succeed and persist on the host after the box exits
      — receipt: four `write ok` in-box, four `persisted` on host afterwards
- [x] Hands-on validation
      — receipt: Human validated on 2026-11-30 (VALID); commit requested, push
      by Human
