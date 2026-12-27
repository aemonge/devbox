Status: implemented 2026-12-27

# Read-only mounts for pi extension config dirs (ponytail, pi-openappa)

Template: `bind_appa_config()` (`bin/devbox:2415-2423`) — same semantics per
dir, one loop instead of one function per tool. Human picked the loop.

## Goal

Inside the box `~/.config` is an empty tmpfs dir; only per-entry binds land, so
pi extensions that keep config under `~/.config/<name>/` run on defaults in
every in-box session. Audit of the 26 configured extensions (two scouts, the
packages' actual entry points): exactly two read a `~/.config/<name>` dir the
box does not mount — ponytail (`config.json`) and pi-openappa (`settings.json`
plus an `off` marker). Everything else lives under `~/.pi/agent/` (already
mounted), in the project tree, in env, or has no file config.

## Questions & Decisions

- **Loop vs clones:** loop — 8 lines vs 18, same semantics per name.
- **Per-name semantics mirror appa:** XDG-aware source
  (`${XDG_CONFIG_HOME:-${HOST_HOME}/.config}/<name>`), `-d` skip when absent on
  the host (a name whose dir appears later mounts itself — that is the "future"
  clause), symlink-follow (`bind_symlink_targets_in_dir` forks `realpath` only
  per symlink found: zero forks for a plain dir), one `info` line.
- **Names in the loop:** `ponytail pi-openappa`. Deliberately not in it:
  - `~/.config/mcp` (pi-subagents): read only for `mcp:` selectors on a
    non-Pi MCP host; hardcoded path; MCP configs routinely carry API keys in
    `env`, so it would need `--locked` gating. Revisit when hit.
  - `~/.pi-lens`: writable tool-install root, not XDG; config alone would
    point in-box LSPs at tool paths that are not there.
  - `~/.config/{gcloud,google-chrome,chromium}` (pi-web-access): ADC
    credentials and cookie jars — not mounted on the agent's own authority.
- **Why-comment:** two lines above the function, so nobody "helpfully" adds
  `mcp` later.
- **`--locked`:** appa-style config mounts are not gated by `LOCKED_MODE`,
  same as `~/.config/appa`. Reviewer I1: a host `/appa off` therefore starts
  in-box sessions ungated under `--locked` too (before this plan the dir was
  absent → always gated). Human accepted it 2026-12-27 — pinning
  `APPA_GATE=1` under `--locked` was offered and declined ("adds complexity
  to usage"); recorded in the CHANGELOG bullet. No new test.
- **Known consequence:** the host's `off` marker now governs in-box sessions.
  In-box `/appa off` / `/appa on` write that marker → EROFS (uncaught in the
  extension handler); toggle on the host. `/ponytail default <mode>` same
  (already caught → toast). Plain `/ponytail lite|full|ultra` use the session
  store and are unaffected.
- **`info` wording:** exactly as approved —
  `"Config integration: mounted ${name} configuration read-only"`.
- **README:** skipped — its boundary section stays abstract; CHANGELOG is the
  record.
- **Commit:** one commit for this plan after the Human's host pass, then
  `graphify update .` as its own chore.

## Review Focus

- Absent host dir → no bind, no error (tested: tail "skipped safely" block).
- Never writable → no `--bind` on either destination (tested).
- `XDG_CONFIG_HOME` honored → covered by the fixture env (`run_devbox_process`
  sets `XDG_CONFIG_HOME="${TEST_HOME}/.config"`, so the ro-bind source in argv
  proves the XDG branch); no custom-root test (same code path as appa).

## Slice 1 — loop + parser test (RED → GREEN)

`paths:` `bin/devbox`, `bin/test/devbox-parser-test`

1. Test first (`bin/test/devbox-parser-test`):
   - Fixture `mkdir -p` list (`:78-94`): after the
     `"${TEST_HOME}/.config/nvim/scripts" \` line (`:82`) add
     `"${TEST_HOME}/.config/ponytail" "${TEST_HOME}/.config/pi-openappa" \`.
   - After `printf '{}\n' >"${TEST_HOME}/.config/nvim/lazy-lock.json"` (`:114`):
     ```bash
     printf '{"defaultMode":"lite"}\n' >"${TEST_HOME}/.config/ponytail/config.json"
     printf '{}\n' >"${TEST_HOME}/.config/pi-openappa/settings.json"
     ```
   - In the `run_devbox pi -- "${TEST_PROJECT}" -q` block that owns
     `host Neovim configuration is mounted read-only` (`:588`), right after
     `the host Neovim configuration directory stays read-only` (`:595`):
     ```bash
     assert_sequence_contains 'ponytail configuration is mounted read-only' \
         --ro-bind "${TEST_HOME}/.config/ponytail" "${TEST_HOME}/.config/ponytail"
     assert_sequence_absent 'ponytail configuration is never writable' \
         --bind "${TEST_HOME}/.config/ponytail" "${TEST_HOME}/.config/ponytail"
     assert_sequence_contains 'pi-openappa configuration is mounted read-only' \
         --ro-bind "${TEST_HOME}/.config/pi-openappa" "${TEST_HOME}/.config/pi-openappa"
     assert_sequence_absent 'pi-openappa configuration is never writable' \
         --bind "${TEST_HOME}/.config/pi-openappa" "${TEST_HOME}/.config/pi-openappa"
     ```
   - Tail "skipped safely" block (last `run_devbox` before the failure
     assertions): add `rm -rf -- "${TEST_HOME}/.config/ponytail" \
     "${TEST_HOME}/.config/pi-openappa"` beside the schemas `rm -rf`, and after
     `missing user schemas are skipped safely`:
     ```bash
     assert_bind_destination_absent 'missing ponytail configuration is skipped safely' \
         "${TEST_HOME}/.config/ponytail"
     assert_bind_destination_absent 'missing pi-openappa configuration is skipped safely' \
         "${TEST_HOME}/.config/pi-openappa"
     ```
   - `check:` `bin/test/devbox-parser-test` → exit 1 on
     `ponytail configuration is mounted read-only` (RED).
2. `bin/devbox`, right after `bind_appa_config()`'s closing brace (`:2423`):
   ```bash
   # Plain read-only ~/.config/<name> dirs for pi extensions that keep config
   # there. Credential-bearing dirs (gcloud, browser cookies, mcp.json) stay
   # out on purpose.
   bind_extension_config_dirs() {
       local name host_dir
       for name in ponytail pi-openappa; do
           host_dir="${XDG_CONFIG_HOME:-${HOST_HOME}/.config}/${name}"
           [[ -d "${host_dir}" ]] || continue
           opt_ro_bind_dir "${host_dir}" "${SANDBOX_CONFIG_DIR}/${name}"
           bind_symlink_targets_in_dir --ro-bind "${host_dir}"
           info "Config integration: mounted ${name} configuration read-only"
       done
   }
   ```
   - Main sequence: `bind_extension_config_dirs` on its own line right after
     `bind_appa_config` (`:3681`).
   - `check:` `bin/test/devbox-parser-test` → exit 0 (GREEN);
     `bin/test/devbox-static-test` → exit 0.

## Slice 2 — CHANGELOG

- `CHANGELOG.md` `[Unreleased]` › `### Added`, as the first bullet (`:11`):
  ```
  - Pi integration: `~/.config/ponytail` and `~/.config/pi-openappa` mount
    read-only through one loop (`bind_extension_config_dirs`), so ponytail and
    the appa gate see the host's config inside the box.
  ```
- `check:` `just fmt-check` → exit 0.

## Verification

In-box receipts (worker, then main re-run):

- [x] `bin/test/devbox-parser-test`: RED exit 1 on
      `ponytail configuration is mounted read-only` before the `bin/devbox`
      edit; GREEN exit 0 after; main re-run exit 0
      — worker: RED exit 1 on exactly that assertion (84 PASS, then
      `FAIL: ponytail configuration is mounted read-only (missing sequence:
      --ro-bind …/.config/ponytail …/.config/ponytail)`); GREEN exit 0,
      204 PASS / 0 FAIL. Main re-run exit 0 (204, then 205 after the M2
      control).
- [x] `bin/test/devbox-static-test` exit 0
      — worker: exit 0, 155 PASS / 0 FAIL.
- [x] `just lint`: zero findings (the `HEAD` baseline is zero too)
      — worker: exit 0, zero findings under ShellCheck 0.12.0 (the `HEAD`
      baseline is also zero, so that SC2337 is not reproducible here).
- [x] `just fmt-check` exit 0; `just test` green
      — worker: `fmt-check` exit 0 with no diff (no `shfmt -w` needed);
      `just test` exit 0, 34 ok / 0 not ok.
- [x] `env -u TMPDIR bin/test/devbox-parser-test` exit 0
      — worker: exit 0, 204 PASS / 0 FAIL.
- [x] Reviewer: 0 Critical, 1 Important (I1) — accepted by Human, documented
      — reviewer (2026-12-27): 0 Critical, **1 Important** (I1 above) →
      Human accepted, documented in CHANGELOG. Minor M2 (tail block had no
      positive control) → one `assert_sequence_contains` added; M1 and M3 →
      follow-ups below.
- [x] M2 control: `skipped-dir runs still mount the nvim configuration` PASS,
      parser test 205 PASS / 0 FAIL (second worker run; main re-run exit 0)

Host receipts (Human, one pass):

- [x] Relaunch `devbox pi`; `cat ~/.config/ponytail/config.json` in-box shows
      the host file; `ls ~/.config/pi-openappa` in-box (when the dir exists on
      the host)
      — Human 2026-12-27: `devbox cat` printed the host `config.json`;
      `devbox ls ~/.config/pi-openappa` listed the (empty) host dir with no
      error.
- [ ] `devbox pi -v` prints the two `Config integration: mounted …` lines
      — not run; the mount is proven by the cat/ls pass above.
- [x] One commit, then `graphify update .` as its own chore
      — `devbox --validate`: all green except the `devbox-pi-parity-test`
      host probe, which fails on the host's own
      `~/.pi/agent/extensions/hide-thinking-label.ts` (RPC-unsafe extension,
      outside this repo).

## Validation follow-up (2026-12-27, test-only)

The host `--validate` run reached the `devbox-pi-parity-test` registry
comparison for the first time and failed on *order* only (identical command
sets). `pi-lazy-packages` loads `settings.json` → `lazyPackages`
sequentially, fastest-first by the *previous* launch's timings
(`~/.pi/agent/cache/pi-lazy-packages/timings.json`, rewritten every
launch; `load.ts:25-36,64`), so command registration order drifts between
launches and between host and box (three in-box runs, three orders). Fix: `summarize_rpc` sorts
`commands`, pinned by a two-fixture self-check (`RPC command parity is
independent of lazy-package registration order`).

- [x] RED at the new `fail`, GREEN after the sort; `just lint`, `just
      fmt-check`, `bin/test/devbox-static-test` exit 0 (worker and main)
- [x] Host re-run of `./bin/devbox -- --validate` fully green (Human, 2026-12-27)

## Follow-ups (not in this plan)

- M1: `bind_symlink_targets_in_dir` (`bin/devbox:2350`) calls `realpath`
  unguarded — a dangling symlink inside any bound config dir aborts the
  launch with a bare realpath error. Pre-existing for appa/opencode/nvim;
  `bind_skills_home_symlink_targets` shows the guarded pattern. Bounded fix +
  one parser case with a dangling link in `.config/ponytail`.
- M3: `bind_appa_config` has no fixture or assertion in either suite; the
  custom-XDG, symlinked-dir and empty-dir paths are exercised for neither appa
  nor the new loop.
