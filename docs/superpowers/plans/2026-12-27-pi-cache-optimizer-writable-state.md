Status: implemented 2026-12-27

# pi-cache-optimizer-writable-state

> **For agentic workers:** execute via `worker` subagents per the Deep Lane in
> `AGENTS.md`; `reviewer` on `git diff` before hand-off. Steps use `- [ ]`.

**Goal:** the stats `pi-cache-optimizer` writes under the Pi agent root joins
the machine-local writable closure Pi already uses for `sessions/`, so stats
accumulate across sandbox runs instead of failing with `EROFS` on every
persist and falling back to in-memory.

**Architecture:** one entry in `PI_AGENT_STATE_SUBDIRS`. The seven existing
consumer loops (symlink trigger, leaf validation, `mkdir -p` of missing leaves,
writable bind, `claimed_entries`, `--locked` ephemeral `--dir`, machine-local
sourcing) pick it up with no other code.

**Spec:** this document (`Questions & Decisions`), per project convention.

## Global Constraints

- ponytail full: minimal diff, no new option, flag, or abstraction.
- No new dependencies. 4-space indent; `just lint` and `just fmt-check` clean.
- `pi-cache-optimizer-config.json` stays unclaimed (read-only if present):
  config, same boundary as `settings.json` / `--allow-pi-config`.
- No commit step: Human validates hands-on, then requests the commit.

## Review Focus

- Symlinked leaf would flip the whole closure to the machine-local root
  (`bin/devbox:912-918`). Verified a real dir on this host:
  `ls -ld ~/.pi/agent/pi-cache-optimizer-stats.d` → `drwxr-xr-x`. No new test;
  the `LINK` block covers the mechanism generically.
- `--locked` must keep the new leaf ephemeral (`--dir`, no host bind). Covered
  generically by `devbox-pi-state-test:220-222`, `devbox-parser-test:707`.
- Fresh leaves are created under `umask 077` (0700). The extension runs as the
  same uid; matches every other state leaf.

## Evidence (read-only scouts, 2026-12-27, HEAD `b4448b6`)

- Package `pi-cache-optimizer@2.10.14`: all paths derive from
  `join(getAgentDir(), "pi-cache-optimizer-stats.d")`
  (`src/paths.ts:4-5`, `src/stats-store.ts:14-22`); `shards/`, `maintenance/`,
  `archive/` live inside it. No package knob relocates it; only pi-core's
  `--agent-dir` moves the whole agent root.
- `console.warn` fires on every persist retry (`index.ts:1387`); only the UI
  toast is once per launch.
- Host dir exists (`shards/` ×4, `maintenance/`) and is mounted read-only as
  an unclaimed entry today (`/proc/self/mountinfo` `:241`).
- No test pins `PI_AGENT_STATE_SUBDIRS` length or contents.

## Questions & Decisions

- More than one path? → No. Every write target of the package sits under the
  one directory. The array is the extension point for future extensions.
- Default writable vs document `--add-rw`? → Default. Human asked for it; the
  `console.warn` repeats per retry.
- Generic "`*.d` is writable" rule? → Rejected: widens the boundary, no
  precedent.
- agent-context bullet / `--help`? → No change. Writable-by-default needs no
  agent action; `--help` already drifted from README before this.
- New `--locked` test? → No. Generic coverage exists (see Review Focus).

## Tasks

### Slice 1 — policy and contract tests (red → green)

- [x] `bin/test/devbox-pi-state-test`: add the name to the fixture at `:125`
      so it mirrors the host (dir exists → today read-only as unclaimed), then
      add two assertions after `:141` and one after `:246`:
      paths: bin/test/devbox-pi-state-test

      ```bash
      assert_sequence 'pi-cache-optimizer stats are writable' \
          --bind "${LOCAL_AGENT}/pi-cache-optimizer-stats.d" \
          "${LOCAL_AGENT}/pi-cache-optimizer-stats.d"
      assert_sequence_absent 'pi-cache-optimizer stats are never mounted read-only as an unclaimed entry' \
          --ro-bind "${LOCAL_AGENT}/pi-cache-optimizer-stats.d" \
          "${LOCAL_AGENT}/pi-cache-optimizer-stats.d"
      assert_sequence 'whole-agent pi-cache-optimizer stats use machine-local state' \
          --bind "${LINK_STATE}/pi-cache-optimizer-stats.d" \
          "${LINK_AGENT_REAL}/pi-cache-optimizer-stats.d"
      ```

      check: `bin/test/devbox-pi-state-test` → FAIL on
      `pi-cache-optimizer stats are writable` (red: `--bind` absent,
      `--ro-bind` present)
- [x] `bin/devbox`: add the entry after `agent-memory` (`:3178`), before the
      closing `)` (`:3179`), with its own why-comment (not pi-subagents state):
      paths: bin/devbox

      ```bash
          # pi-cache-optimizer writes its stats shards under the agent root.
          pi-cache-optimizer-stats.d
      ```

      check: `bin/test/devbox-pi-state-test` → exit 0, three new assertions
      green; `just lint` and `just fmt-check` clean
- [x] Regression guards unchanged: `bin/test/devbox-static-test`,
      `bin/test/devbox-parser-test` → exit 0

### Slice 2 — live probe (edit in-box, run on the host)

- [x] `bin/test/devbox-live-test` E.3: append `pi-cache-optimizer-stats.d` to
      the `for d in ... ; do` list at `:627` (after `agent-memory`); add
      `&& [[ -f "${test_home}/.pi/agent/pi-cache-optimizer-stats.d/devbox-validation" ]]`
      to the host-persistence condition at `:628-633`, matching its wrapping
      paths: bin/test/devbox-live-test
      check: `just lint` and `just fmt-check` clean in-box; live suite is
      Human-run (see Verification)

### Slice 3 — docs

- [x] README "Filesystem boundary": one sentence right after the one ending
      `` `worktree: true`. `` (`:99-101`), wrapped like its neighbours:
      `pi-cache-optimizer statistics under the Pi agent root
      (`pi-cache-optimizer-stats.d/`) share that writable closure.`
      paths: README.md
- [x] CHANGELOG `[Unreleased]` › `### Changed`: one entry after the pi-subagents
      one (`:30-33`), same `Pi integration:` prefix and grammar:
      `Pi integration: the pi-cache-optimizer stats directory under the agent
      root (`pi-cache-optimizer-stats.d/`) joins the machine-local writable
      closure instead of mounting read-only or falling on the per-run tmpfs.`
      paths: CHANGELOG.md

## Verification

In-box receipts (2026-12-27, worker run, HEAD `b4448b6` + working tree):

- [x] `bin/test/devbox-pi-state-test`: RED exit 1 on
      `pi-cache-optimizer stats are writable` before the `bin/devbox` edit,
      GREEN exit 0 (27 PASS) after
- [x] `bin/test/devbox-static-test`: exit 0 (155 PASS)
- [x] `just fmt-check` exit 0; `just test` 34 ok
- [x] `just lint`: zero new findings — the one SC2337 at `bin/devbox:3502`
      is identical at BASE on shellcheck 0.12.0 (pre-existing; follow-up)
- [x] `bin/test/devbox-parser-test`: in-box exit 1 from a pre-existing
      TMPDIR coupling (`:203` `env -i` vs `:571`), identical at BASE;
      `env -u TMPDIR` → 198 PASS (follow-up)

Host receipts (Human, one pass, 2026-12-27):

- [x] `bin/test/devbox-parser-test` exit 0 — "devbox parser and mount-plan
      tests passed"
- [x] `bin/test/devbox-live-test`: E.3 PASS (fifth file persisted); one
      unrelated failure B.9 — pre-existing: `-x node` at `:482` resolves on
      the host PATH to pnpm 12.31.0's ELF launcher, which rejects `-e`
      (introduced in `e483219`; the diff's only `bin/devbox` hunk is
      `@@ -3178,0 +3179,2 @@`; scout audit run 5033f599)
- [ ] `just check`: red at `lint` on the pre-existing SC2337 (`:3502`; host
      shellcheck agrees with in-box 0.12.0); `fmt-check` and `test` were
      not reached — close with `just fmt-check && just test`
- [ ] Hands-on: relaunch `devbox pi`; `test -w
      ~/.pi/agent/pi-cache-optimizer-stats.d/shards` true in-box; no
      `pi-cache-optimizer: failed to persist` line in the session log
- [ ] After the commit: `graphify update .` as its own chore (graph is
      stale for `bin/devbox`; precedent: `4f35442`)
