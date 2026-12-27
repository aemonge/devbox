<p align="center">
  <img src="logo.png" alt="devbox logo" width="180">
</p>

# devbox

Mount-isolated developer box using [Bubblewrap](https://github.com/containers/bubblewrap).
One development environment for interactive shells, [Pi](https://github.com/badlogic/pi-mono), OpenCode, and tools.

`devbox` builds a hard-bounded sandbox around a single project: the target is
writable, system paths and the rest of your home stay read-only or absent,
critical infrastructure (`.github`, lockfiles, `.turbo`, `.cargo`) is protected
even inside a writable target, and every agent runtime inside the box shares
one developer state closure — Pi state, OpenCode state, host toolchains, AWS,
clipboard, terminal sockets — under one explicit policy.

## Requirements

- Linux with user namespaces (checked at startup; Bubblewrap cannot run without them)
- `bash`
- [`bwrap`](https://github.com/containers/bubblewrap) (Bubblewrap) in `PATH`
- `git` (wrapped by the in-box policy wrapper at runtime)

## Install

No clone required — a Linux host with `bwrap`, `git`, and `curl` or `wget`:

```sh
curl -fsSL https://raw.githubusercontent.com/aemonge/devbox/main/install.sh | bash
```

The one-liner fetches the main tarball, installs `bin/*` into `~/.local`,
saves the logo to `~/.local/share/devbox/`, and verifies with
`devbox --version`.

From a clone instead (host terminal, not inside an existing devbox):

```sh
git clone <this-repo> ~/usr/devbox   # or your preferred location
cd ~/usr/devbox
./install.sh                  # copy mode: bin/* -> ~/.local/bin
./install.sh --symlink        # or symlink mode: points at the repository
```

Both modes check dependencies, install into `~/.local` (override with
`--prefix DIR`), and verify with `devbox --version`. `~/.local/bin` must be
on your `PATH`.

Prefer doing it by hand? The symlink workflow is what `--symlink` does:

```sh
ln -sfn ~/usr/devbox/bin/devbox ~/.local/bin/devbox
devbox --version
```

## Usage

```
devbox [COMMAND [ARG...]] [-- [TARGET] [DEVBOX_OPTIONS...]]
```

Arguments before the first `--` run inside the box; with no command you get an
interactive Zsh login shell. Arguments after `--` select the target (default:
`$PWD`) and configure the box.

```sh
devbox                              # zsh in $PWD
devbox -- ~/src/project             # zsh in the selected target
devbox pi "fix this" -- ~/src/app   # Pi in the shared developer box
devbox opencode -- ~/src/app -w     # OpenCode with browser developer mode
devbox aws sts get-caller-identity  # AWS CLI with default AWS integration
devbox -- --doctor                  # comprehensive diagnostics, no launch
devbox -- --validate                # validation suite, no launch
```

Key options (see `devbox -- --help` for the full list):

| Option | Meaning |
| --- | --- |
| `--ro` / `--rw` | Mount target read-only / read-write (default) |
| `--add PATH` / `--add-rw PATH` | Extra path read-only / read-write |
| `--no-network` | Unshare the network namespace |
| `--no-aws`, `--no-clipboard`, `--no-host-tools` | Hide AWS, clipboard, host toolchains |
| `--locked` | Read-only, offline, credential-free hardened preset |
| `-s, --ssh-agent` | Forward `SSH_AUTH_SOCK` (opt-in) |
| `-w, --web-developer` | GUI mode + Chromium DevTools |
| `--allow-infra`, `--allow-pi-config` | Relax a specific protection explicitly |

## Filesystem boundary

The target is writable by default. `.git` stays writable while `.github`,
`.turbo`, `.cargo`, and common lockfiles are read-only unless `--allow-infra`
is used. System paths and host paths outside explicit mounts remain read-only
or absent. Pi credentials and development state, OpenCode development state,
host-tool caches, AWS, clipboard, SSH, terminal, and optional GUI integrations
share one developer box; other Pi configuration stays read-only unless
`--allow-pi-config` is explicit. pi-subagents state under the Pi agent root
(`missions/`, `pi-subagents/`, `profiles/`, `agent-memory/`) shares that
writable closure. Its worktrees default to a `worktrees/` folder beside the
project, outside the writable target: pass `PI_SUBAGENTS_WORKTREE_DIR` pointing
inside the target, or `--add-rw` it, before requesting `worktree: true`.
pi-cache-optimizer statistics under the Pi agent root
(`pi-cache-optimizer-stats.d/`) share that writable closure.
pi-vctx ref stores under the Pi agent root (`vctx/`) share that
writable closure.

A linked worktree target mounts its git metadata transparently: the `.git`
gitfile points at the worktree gitdir, and its `commondir` names the main
repository's `.git`. Devbox resolves the chain at startup and mounts both
paths with the same policy the target's own `.git` receives — writable by
default, read-only under `--ro` and `--locked`.

## Security scope

Defaults favor development convenience: network, AWS credentials, and
clipboard are available when detected, and anything in the box can use them.
SSH agent forwarding is opt-in. Harden a run with `--no-network`, `--no-aws`,
`--no-clipboard`, `--no-host-tools`, `--ro`, or the `--locked` preset
(read-only, offline, credential-free).

Inside the box, `git` is transparently backed by the `devbox-git` policy
wrapper: normal local work passes, while network Git operations, history
rewriting, destructive cleanup, and configuration escapes are denied with an
explanation. The wrapper's denials are authoritative — do not bypass them.
Linked-worktree targets additionally mount their outside gitdir chain
(worktree gitdir + main `.git`) with the target's own `.git` policy, so
in-box commits write to the main repository's object store by default;
`--locked` seals the chain.

## What's in the box

| Script | Role |
| --- | --- |
| `bin/devbox` | Sandbox launcher: target resolution, bind policy, integrations, `bwrap` assembly |
| `bin/devbox-git` | Policy-enforcing git wrapper used inside the box |
| `bin/devbox-pi-guard` | Pi entry guard: agent-context injection, safe passthrough |
| `bin/devbox-opencode-guard` | OpenCode entry guard |
| `bin/devbox-opencode-integrity` | Structural OpenCode plugin preflight |
| `bin/devbox-pi-title.ts` | Pi title extension |
| `bin/devbox-agent-context.md` | Read-only agent guidance mounted into every box |

## Performance

Startup measures ~375ms wall on the reference host (622ms → 436ms → 667ms →
375ms; the 667ms was a fork-storm regression the depth-blind census hid):
~17ms cache, ~18ms bwrap capability, ~6ms namespace probe, ~22ms tool
discovery, ~100ms host-tool binds, ~119ms runtime/GUI/SSH/project binds,
~71ms argv build, ~20ms bwrap exec. The remaining cost is the editor-runtime
prune (a `stat`+`awk` pair per live or stale `run.*.*.*` dir), ~1,100 bash
function calls in per-mount loops, and three `compgen -e` environment
passes; a warm `devbox pi` launch still makes 53 external forks. Measure
with `just bench` (hyperfine, phase trace, depth-complete fork census with
a `devbox pi` section, hot-line report).

## Showcase

Install and first launch, recorded with VHS (`just record` renders
host-side):

![devbox install showcase](tapes/out/install.gif)

## Development

The repository gates itself with [`just`](https://github.com/casey/just):

```sh
just lint        # shellcheck across bin/ + install.sh
just fmt         # shfmt in-place
just fmt-check   # shfmt diff-check (CI gate)
just test        # bats: syntax + smoke + guard contracts
just check       # lint + fmt-check + test — the one command before a commit
just install     # ./install.sh --prefix ~/.local (PREFIX=DIR to override)
just verify      # --version through the installed path
just record      # render VHS demos to tapes/out/ (host-side: needs ttyd, ffmpeg, Chrome)
just bench       # hyperfine timings + phase trace + fork census (full timings host-side)
```

Scope is Linux-only by design: Bubblewrap is the backend, and there is no
macOS path. Platform work is specified under `openspec/` — the spec-driven
change flow (brainstorm → investigate → plan → execute) that governs how this
repo changes.

## License

[MIT](LICENSE)
