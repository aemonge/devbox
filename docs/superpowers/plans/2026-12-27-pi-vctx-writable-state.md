Status: implemented 2026-12-27

# pi-vctx writable state under the Pi agent root

Template: [2026-12-27-pi-cache-optimizer-writable-state](2026-12-27-pi-cache-optimizer-writable-state.md)
— same extension point, same recipe; this plan records only what differs.
Both plans land in one commit at the Human's request.

## Goal

Make `~/.pi/agent/vctx` writable inside Devbox by default so pi-vctx's
context projection commits. Today the directory is either read-only as an
unclaimed host entry (pi-vctx@0.7.2 `commit`s before `apply`, so EROFS skips
`apply` and pi runs on the unprojected context every turn) or a plain dir on
the per-run tmpfs (refs die with the box). One entry in `PI_AGENT_STATE_SUBDIRS`
covers both modes.

## Questions & Decisions

- **More paths?** No. pi-vctx writes only under `vctx/<session>/{refs/,metrics.jsonl}`;
  nothing at the agent root, nothing in tmpdir/XDG; no relocation knob
  (`VCTX_*` tune only). `pi-vcc-config.json` is config → stays unclaimed.
- **Entry name:** `vctx` — no `-`/`.`, no escaping (precedents `pi-subagents`,
  `mcp-cache.json`).
- **Why-comment:** two lines — the failure mode (throw before apply) is not
  visible from the name.
- **`--locked`:** inherits ephemeral via the generic loop; no new test.
- **Commit:** both plans in one commit after the Human's host pass.

## Slice 1 — array entry + tests (RED → GREEN)

`paths:` `bin/devbox`, `bin/test/devbox-pi-state-test`

1. Test first (`bin/test/devbox-pi-state-test`):
   - `:125` fixture: add `"${LOCAL_AGENT}/vctx"` right after
     `"${LOCAL_AGENT}/pi-cache-optimizer-stats.d"`.
   - After the cache-optimizer `assert_sequence_absent` (`:144-147`):
     ```bash
     assert_sequence 'pi-vctx ref store is writable' --bind "${LOCAL_AGENT}/vctx" "${LOCAL_AGENT}/vctx"
     assert_sequence_absent 'pi-vctx ref store is never mounted read-only as an unclaimed entry' \
         --ro-bind "${LOCAL_AGENT}/vctx" "${LOCAL_AGENT}/vctx"
     ```
   - After the machine-local cache-optimizer assertion (`:253-255`):
     ```bash
     assert_sequence 'whole-agent pi-vctx ref store uses machine-local state' \
         --bind "${LINK_STATE}/vctx" "${LINK_AGENT_REAL}/vctx"
     ```
   - `check:` `bin/test/devbox-pi-state-test` → exit 1 on
     `pi-vctx ref store is writable` (RED).
2. `bin/devbox`, after the `pi-cache-optimizer-stats.d` entry (`:3180`),
   before `)`:
   ```bash
       # pi-vctx writes its per-session ref store under the agent root; read-only,
       # its context projection throws before it applies.
       vctx
   ```
   - `check:` `bin/test/devbox-pi-state-test` → exit 0 (GREEN);
     `bin/test/devbox-static-test` → exit 0.

## Slice 2 — live probe

`paths:` `bin/test/devbox-live-test` (edit in-box; the suite runs on the host)

- E.3 `for d in …` list (`:627`): append ` vctx` after `pi-cache-optimizer-stats.d`.
- Persistence condition (`:633`): that line keeps its `-f` test and now ends in
  ` &&`; add the sibling `[[ -f "${test_home}/.pi/agent/vctx/devbox-validation" ]]; then`
  at the 12-space indent (same rewrap the cache-optimizer entry used).
- `check:` `bash -n bin/test/devbox-live-test` → exit 0.

## Slice 3 — docs

- `README.md`, after the line `(\`pi-cache-optimizer-stats.d/\`) share that writable closure.`
  (`:103`): `pi-vctx ref stores under the Pi agent root (\`vctx/\`) share that`
  / `writable closure.` (≤80 cols, same parenthesised-path style).
- `CHANGELOG.md` `[Unreleased]` › `### Changed`, after the pi-cache-optimizer
  entry (`:34-36`):
  ```
  - Pi integration: the pi-vctx ref store under the agent root (`vctx/`) joins
    the machine-local writable closure instead of mounting read-only or
    falling on the per-run tmpfs.
  ```
- `check:` `just fmt-check` → exit 0.

## Verification

In-box receipts (2026-12-27, worker run `a17a827c` + main re-run, HEAD
`b4448b6` + working tree):

- [x] `bin/test/devbox-pi-state-test`: RED exit 1 on
      `pi-vctx ref store is writable` before the `bin/devbox` edit, GREEN
      exit 0 (30 PASS) after; re-run by main: exit 0
- [x] `bin/test/devbox-static-test` exit 0; `bash -n bin/test/devbox-live-test`
      exit 0
- [x] `just fmt-check` exit 0; `just test` 34 ok
- [x] `just lint`: zero new findings — the one SC2337 (pre-existing, now at
      `bin/devbox:3505`) is the only one
- [x] `env -u TMPDIR bin/test/devbox-parser-test` → exit 0 (re-run by main)
- [x] `ls -ld ~/.pi/agent/vctx` → `drwx------` — a real directory, so the
      writable closure stays on the agent root (review Minor 2 closed)
- [x] Reviewer run `ebc3fcb1`: spec ✅, quality Approved, 0 Critical,
      0 Important, 2 Minor (both coverage/evidence notes, no diff change)

Host receipts (Human, one pass, covering both plans, 2026-12-27):

- [x] `bin/test/devbox-parser-test` exit 0 — "devbox parser and mount-plan
      tests passed"
- [x] `bin/test/devbox-live-test`: E.3 PASS — the condition's 13th conjunct
      `vctx/devbox-validation` was written in-box and persisted on the host
      (also proves the absent-leaf mkdir path for `vctx`). One unrelated
      failure B.9 — pre-existing pnpm `node` shim (see template plan)
- [x] `just check`: red at `lint` only on the pre-existing SC2337 (`:3505`);
      `fmt-check` and `test` were not reached under it — both green in-box
- [ ] Hands-on: relaunch `devbox pi`; `test -w ~/.pi/agent/vctx` true; no
      `EROFS … /vctx/` extension error in the session log (this box predates
      the change and is in the tmpfs mode; the next launch is the one to check)
- [ ] One commit for both plans, then `graphify update .` as its own chore

Pre-existing gaps noted, not fixed here (follow-ups): the machine-local
`--bind` assertion is emitted whether or not the absent leaf was created, so
only E.3 proves that path (same for every entry); SC2337; the parser
`TMPDIR` pin; B.9's `-x node` shim.
