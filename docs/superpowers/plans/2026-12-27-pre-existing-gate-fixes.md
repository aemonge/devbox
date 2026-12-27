Status: implemented 2026-12-27

# Three pre-existing gate failures: userns probe race, parser TMPDIR, B.9 node shim

Each failed at BASE on the 2026-12-27 host passes and predates the two
writable-state plans. Three one-liners, three separate concerns, one commit.

## Goal

`just check`, `bin/test/devbox-parser-test` and live B.9 go green on any host
— including inside Devbox, where the first two were red at BASE.

## Questions & Decisions

- **SC2337 is a bug, not pedantry.** Under `set -o pipefail`, `grep -q` exits
  at the first match, `bwrap --help` can take SIGPIPE on its remaining output,
  the pipeline status becomes 141, the `if` goes false, and a wrong
  `BWRAP_DISABLE_USERNS_SUPPORTED=0` is written to the discovery cache. Process
  substitution takes `bwrap`'s status out of the condition.
- **Parser pin, not assertion rewrite.** `run_devbox_process` uses `env -i`
  (`:203`) so the child never sees the test shell's `TMPDIR`; the jiti
  assertion (`:571`) reads the test shell's `${TMPDIR:-/tmp}`. Passing
  `TMPDIR` through the `env -i` list makes both sides agree whether or not
  the outer shell sets it. Rewriting the assertion to a literal `/tmp` would
  bake in "the child has no TMPDIR".
- **B.9 pins the system Node.** `prepare_command_binary` resolves a bare `node`
  with `command -v` on the host PATH; on a host with pnpm's native launcher
  first on PATH, the shim is mounted, cannot find its Node under the harness's
  throwaway `HOME`, and falls into pnpm's own CLI parser (`unexpected argument
  '-e'`). `-x /usr/bin/node` follows the harness convention (`-x /bin/bash`).
  Devbox's resolution is by design (non-system binaries exact-mounted
  read-only) and stays untouched.
- **No CHANGELOG entry.** Test-harness and lint-only fixes; the userns probe
  is a latent race never observed to mis-fire on this host.

## Slice 1 — `bin/devbox` userns probe

`paths:` `bin/devbox`

- `:3505` `if bwrap --help 2>/dev/null | grep -q -- "--disable-userns"; then`
  → `if grep -q -- "--disable-userns" < <(bwrap --help 2>/dev/null); then`
- `check:` both forms agree on this host:
  `bwrap --help 2>/dev/null | grep -q -- "--disable-userns" && echo pipe=yes || echo pipe=no`
  and `grep -q -- "--disable-userns" < <(bwrap --help 2>/dev/null) && echo subst=yes || echo subst=no`
  print the same word; `shellcheck bin/devbox` → no findings.

## Slice 2 — `bin/test/devbox-parser-test` TMPDIR passthrough

`paths:` `bin/test/devbox-parser-test`

- Baseline (before): `env -u TMPDIR bin/test/devbox-parser-test` → exit 0,
  note the PASS count (198 on 2026-12-27).
- In `run_devbox_process`, after `TERM=xterm-256color LANG=C.UTF-8 \` (`:207`),
  add `        TMPDIR="${TMPDIR:-/tmp}" \`.
- `check:` plain `bin/test/devbox-parser-test` in-box → exit 0, same PASS
  count as the baseline; `rg -n TMPDIR bin/test/devbox-parser-test` shows no
  other assertion that assumed the child had no `TMPDIR`.

## Slice 3 — `bin/test/devbox-live-test` B.9

`paths:` `bin/test/devbox-live-test` (edit in-box; runs on the host)

- `:482` `-x node -e` → `-x /usr/bin/node -e`.
- `check:` `bash -n bin/test/devbox-live-test` → exit 0; `test -x /usr/bin/node`
  on this host → true.

## Verification

In-box (worker `953311ec` + main re-run, 2026-12-27, HEAD `c1eca10` + tree) —
`just check` green in-box for the first time:

- [x] `just check` → exit 0 (lint + fmt-check + bats 34 ok); `shellcheck bin/devbox`
      silent — SC2337 cleared
- [x] `bin/test/devbox-parser-test` plain → exit 0, 198 PASS (= the `env -u TMPDIR`
      baseline; jiti assertion now at `:572`)
- [x] `bin/test/devbox-static-test` exit 0; `bin/test/devbox-pi-state-test` exit 0
- [x] `bash -n` on all three files; Slice 1's two probe forms → `yes`/`yes`;
      `test -x /usr/bin/node` → v22.24.0
- [x] Other fake-bwrap suites on the discovery-cache path (reviewer's
      cannot-verify item): `devbox-cache-test` 6, `devbox-opencode-preflight-test`
      10, `devbox-skills-symlink-test` 19 — all exit 0
- [x] Reviewer run `0d9caa2a` (timed out after completing its review): spec ✅,
      quality Approved, 0 Critical, 0 Important, 3 Minor — B.9 pin has no
      presence guard (SKIP precedent at `:490`); the userns probe outcome is
      unasserted in the parser suite (fake bwrap advertises the flag); one
      worker-report wording inaccuracy. First two offered as optional
      hardening, not built.

Host (Human, one pass, 2026-12-27 — "All passing"):

- [x] `just check` → exit 0 (first green host `lint`)
- [x] `bin/test/devbox-parser-test` → exit 0
- [x] `bin/test/devbox-live-test`: B.9 PASS; zero failures
- [x] Commit `fix: userns probe race, parser TMPDIR coupling, B.9 node shim`
      (this commit), then `graphify update .` as its own chore (covers
      `c1eca10` too)
