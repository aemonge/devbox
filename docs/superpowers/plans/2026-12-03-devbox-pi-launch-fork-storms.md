# devbox `pi` launch: repair the bench census, then remove the top three fork storms

Status: implemented 2026-12-03

## Goal

Make `devbox pi` launch faster, data-driven: the bench must count forks honestly
(function bodies included) before anything in `bin/devbox` changes, then the three
largest per-launch fork storms are removed with a byte-identical bwrap argv.

## Evidence (read-only scout, 2026-12-03, HEAD 39fafce)

- `scripts/bench` census regex `^\+T ([0-9.]+) (.*)` only matches top-level
  xtrace lines; function bodies trace as `++T`. Since `${LINENO}: ` was added to
  PS4, `content.startswith(token)` can never match either. On a real `devbox pi`
  dry-run it reports 0 forks; a corrected trace shows 164 forks (38 top-level,
  126 in function bodies) + ~1,850 bash function calls.
- Warm-launch fork storms (argv-identical fixes exist for all):
  1. `bin/devbox:1052` `$(basename)` per `~/.pi/agent/*` entry (58 here).
  2. `bin/devbox:779` unconditional `realpath` per existing Pi resource (33).
  3. 34 idempotent `mkdir -p`/`chmod` execs via `bind_runtime_dir*` (`:437`,
     `:447`, `:455`) and their callers (`:525-544`, `:976-985`, `:2193-2221`,
     `:2251-2252`, `:2285-2286`, `:2438-2457`, `:3631`, `:3638`, `:229-230`).
- Constraint carried from `openspec/changes/speed-up-devbox-startup/3-plan.md`:
  the assembled `BWRAP_CMD` argv must stay byte-identical for identical inputs.
- Recorded numbers are stale (six launcher commits after the 435.9 ms receipt)
  and the bench never exercised the `pi` command path.

## Decisions

- Order: phase B (instrument) → host baseline → phase A (fixes) → host after.
  No `bin/devbox` edit before a baseline exists.
- Phase A is scoped to fork storms 1–3 only. Function-call hoisting and the
  three `compgen -e` env passes are a possible second pass, only if the
  after-numbers still justify it.
- README Performance section is rewritten once, with the after-numbers.
- Phase A keeps every `chmod` (cache dir 0700, trust.json 0600, ramona/cockpit
  and state-dir modes): they are per-launch mode repair, i.e. security
  assertions, not waste. Phase A.3's earlier "chmod only when the directory
  was just created" wording is superseded by this decision (reviewer minor 3).
- Reviewer verdicts (2026-12-03): phase B SHIP (one Important fixed: prefix
  assignments), phase A SHIP (no Critical/Important; walk termination proven by
  construction; argv byte-identical by the parent's independent dump).
  Optional follow-ups recorded, not scheduled: `bind_pi_agent_entry_target_only`
  could take the same gate (`--allow-pi-config` only, 21 calls); a zero-fork
  `|| -L "${PI_AGENT_DIR}"` in the gate would make the root check local
  instead of resting on `PI_AGENT_DIR_REAL` (TOCTOU hardening).

## Phase B — make the instrument honest (`scripts/bench`)

Target files: `scripts/bench`, new `scripts/bench-census.py`, new `tests/bench.bats`.

1. Extract the census heredoc into `scripts/bench-census.py` (takes the trace
   path as argv[1]); `scripts/bench` pipes nothing — it calls the script.
2. Census parsing rules:
   - Match every xtrace line at any depth: `^\++T <ts> <lineno>: <cmd>`.
   - Classify `<cmd>` by its first word after stripping the lineno prefix.
     First word in the bash builtin/keyword set → not a fork. First word that
     is an assignment (`NAME=...`): count once as a *subshell* iff the text
     contains `$(`; never count it as an external command (the inner command
     is traced at depth+1 and counted there). `exec X ...` counts as `X`.
     Everything else → external fork, keyed by the command name.
   - Drop the hand-maintained token list (`basename`, `dirname`, `awk`, `id`,
     `tty`, `head`, `tail` were missing).
   - Phase attribution via `trace_startup '<label>'` lines, as today.
   - Hot-lines report uses the same depth-tolerant regex.
3. Add a `devbox pi` section: the same forced-probe census and the
   `DEVBOX_TRACE_STARTUP=1` phase trace, invoked as
   `devbox pi --version -- "${TARGET}" -q` (the guard passes `--version`
   through; pi exits on its own). No hyperfine for this path — pi's own init
   would pollute the launcher wall time.
4. Logic-only TDD: `tests/bench.bats` feeds a synthetic trace with `+T`,
   `++T`, `+++T` lines, an assignment-with-`$(` line, a `[[ ]]` line, a
   `local` line, an `exec bwrap` line, and one `trace_startup` label, and
   asserts the external counts, the subshell count, and the per-phase split.

Verification: `just check` and, nested, `./scripts/bench` must now show a
non-zero fork count for the census sections.

## Gate — host baseline (Human runs)

```sh
cd ~/projects/devbox && just bench
```

Record wall (`exec true`), census totals, per-phase attribution, and the `pi`
phase trace in this file under "Receipts".

## Phase A — remove fork storms 1–3 (`bin/devbox`)

Target file: `bin/devbox` only (plus tests if a contract test needs updating).

1. `:1052` → `entry_name="${entry_path##*/}"` (glob results have no trailing
   slash, so identical to `basename --`).
2. `:779` → exec `realpath` only when a symlink exists on the path from
   `PI_AGENT_DIR_REAL` down to the entry (walk components with `[[ -L ]]`,
   no forks); otherwise bind `host_p` as-is because realpath is the identity.
3. Every idempotent `mkdir -p -- "$p"` at the listed sites → `[[ -d "$p" ]] || mkdir -p -- "$p"`;
   `chmod` only when the directory was just created. Provisioning semantics
   are unchanged (dirs are still created when absent — `831dbaf` stays honored).

Verification (worker, nested box is fine):
- argv dump before/after: copy `bin/devbox` to `/tmp`, replace the final
  `exec "${BWRAP_CMD[@]}"` with `printf '%s\n' "${BWRAP_CMD[@]}"`, run
  `devbox pi --version -- <repo> -q` and `devbox /bin/true -- <repo> -q` on
  both versions, `diff` must be empty.
- `just check`, plus the Pi suites under `bin/test/` that the test adapter runs.
- Fork census on the `pi` path drops by ≥100.

## Receipts

### Host baseline (before phase A) — 2026-12-03, HEAD 39fafce, idle enough (σ 14 ms)

`devbox /bin/true -- /tmp -q`, hyperfine 10 runs after warmup 3:

| Metric | Canonical receipt (2026-11-03, `3e098a1`) | **Host baseline today** | Δ |
|---|---|---|---|
| Full startup wall | 435.9 ± 4.8 ms | **666.9 ± 14.1 ms** (647.8–693.2) | **+231 ms (+53 %)** |
| Parse-only (`--version`) | 19.6 ± 0.9 | 21.1 ± 1.1 (140 runs) | +1.5 |
| External forks (`/bin/true` path) | unmeasured (census blind) | **169** (+138 subshells) | — |
| External forks (`devbox pi` path) | never benched | **171** (+139 subshells) | — |

Regression source: the six launcher commits after the close, chiefly `46f6fb1`
(unclaimed agent-root entry loop: `basename` ×58 + `realpath` ×18 per
launch) and `670624e`. The broken census hid it.

Phase trace, `devbox pi` (ms): cache 18 · capability 19 · namespace 6 · tool
discovery 23 · host-tool binds 101 · **runtime/GUI/SSH/project binds 417** ·
argv build 78 · (bwrap exec not traced). README's 181 ms for the 417 ms phase
is stale.

Census, `devbox pi` path, 171 forks, top rows: `basename` 58 · `realpath` 45 ·
`mkdir` 29 · `stat` 8 · `chmod` 7 · `awk` 6 · `dirname` 5 · `bwrap` 3 · `id` 2 ·
`readlink` 2 · `uname/grep/rm/mktemp/find` 1 each. Per-phase rows below are
re-attributed by hand (the census as run opened phases at their closing
label; fixed in the next worker pass):

| Phase (closing label) | Forks | Notes |
|---|---|---|
| defaults initialized | 2 | SCRIPT_DIR realpath + dirname |
| discovery cache initialized | 2 | cache dir mkdir + chmod |
| bwrap capability cache hit | 4 | bwrap ×2, uname, grep |
| bwrap namespace probe cache hit | 3 | realpath (pnpm candidates, `:1318`) |
| tool discovery completed | 3 | realpath |
| host development tool binds prepared | 27 | editor-runtime prune: `awk` ×6 + `stat` ×8 + `id` ×2 (`:1949-2048`, one pair per `run.*.*.*` dir; ~6 on this host), mkdir/chmod |
| runtime, GUI, SSH, and project tool binds prepared | **126** | **`basename` 58 (`:1052`), `realpath` 35 (`:779`), `mkdir` 26, `chmod` 4** — phase A's target |
| bwrap command built | 6 | realpath ×3, jq, readlink, dirname |
| (after) exec bwrap | 1 | |

Hot lines (traced, inflated): `chmod 0600 trust.json` `:985` 8.6 ms · jq
`:616` 6.3 ms · `awk '{ print $22 }' /proc/<pid>/stat` `:1949` ×6 at 4–6 ms
each · `find ~/.ssh -name '*.pub'` `:2462` 3.4 ms.

Expected after phase A: −58 basename, −~35 realpath, −~26 mkdir ⇒ ≥119
forks (≈ 120–170 ms at ~1–1.5 ms per fork on this host) ⇒ roughly 500–550 ms.
The remaining gap to 436 ms is the editor-runtime prune (scales with stale
`run.*` dirs), the three `compgen -e` env passes (78 ms argv build), and
per-mount function-call overhead — second-pass candidates, only if the
after-numbers justify them.

### Host after phase A — 2026-12-03, HEAD 39fafce + working tree (`bin/devbox` +35/−12, census repaired)

| Metric | Baseline (today, before) | **After phase A** | Δ |
|---|---|---|---|
| Full startup wall (`/bin/true -- /tmp -q`) | 666.9 ± 14.1 ms | **374.6 ± 15.7 ms** (351.7–393.4) | **−292 ms (−44 %)**; vs canonical 435.9: −61 ms |
| Parse-only (`--version`) | 21.1 ± 1.1 | 19.9 ± 1.9 | — |
| External forks, `/bin/true` path | 168 | **51** | −117 |
| External forks, `devbox pi` path | 170 | **53** | −117 |
| Subshells (approx.), `pi` path | 139 | 50 | −89 (the `$(…)` captures that wrapped the removed forks) |

Phase trace, `devbox pi` (ms): cache 17 · capability 18 · namespace 6 · tool
discovery 22 · host-tool binds 100 · runtime/GUI/SSH/project binds **119** (was
417) · argv build 71 ⇒ pre-exec 353 (was 662).

Census, `devbox pi`, 53 forks: `realpath` 12 · `stat` 9 · `chmod` 7 · `awk` 7 ·
`dirname` 5 · `bwrap` 3 · `id` 2 · `readlink` 2 · singles (`uname grep rm mktemp
find jq`). `basename` 0, `mkdir` 0. Per phase: host-tool binds 27 (the
editor-runtime prune alone is `stat` 9 + `awk` 7 + `id` 2 ≈ 18 forks, one pair
per `run.*.*.*` dir, ~7 on this host) · runtime binds 9 (4 chmod, 2 realpath,
dirname, readlink, find) · argv build 6 · discovery 10 · exec 1.

`bin/devbox -- --validate`: **all suites PASS** (live, live-extended, static,
agent-context, pi-state, pi-parity, pty, cache, git-identity, git-policy,
parser, opencode-integrity, opencode-preflight, skills-symlink).

Remaining structure (~375 ms): parse ~20 · discovery ~63 · host-tool binds ~100
(editor-runtime prune scales with `run.*` dirs) · integration tail ~119 (9
forks left — mostly bash function-call overhead in per-mount loops, ~1,100
calls; jq settings parse; `find ~/.ssh`) · argv build ~71 (three `compgen -e`
env passes) · bwrap exec ~20. Second-pass candidates by value: env passes
(−30–40 ms), function-call hoisting (−30–70 ms), editor-runtime prune
(−20–30 ms), jq pre-filter (−5–8 ms).
