# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Neovim integration: a host `/tmp/pi-host` directory (the host Neovim
  terminal mirror) mounts read-only when present, so an in-box session can
  read the terminal log the host Neovim writes there.
- Pi integration: `~/.config/ponytail` and `~/.config/pi-openappa` mount
  read-only through one loop (`bind_extension_config_dirs`), so ponytail and
  the appa gate see the host's config inside the box. A host `/appa off` now
  applies inside the box too (including `--locked`); re-enable on the host.
- `just bench`: `devbox pi` fork census and phase trace; `tests/bench.bats`
  covers the census parsing rules.
- No-clone install: `install.sh` fetches the main tarball automatically
  when piped (`curl ... | bash`) or with `--remote`; the logo persists to
  `PREFIX/share/devbox/` and renders best-effort via `chafa`/kitty `icat`.
- Repository scaffolding: README, LICENSE, CHANGELOG, editor/ignore rules.
- `just` gates: `lint` (shellcheck), `fmt`/`fmt-check` (shfmt), `test` (bats
  syntax + smoke suites), aggregate `check`.
- `install.sh` with dependency checks, prefix install, and self-verification.
- GitHub Actions CI running the lint/format/test gates on ubuntu-latest.
- VHS demo tapes wrapping real `devbox` invocations.

### Changed

- Startup: −44 % wall on the reference host (667 → 375 ms); Pi agent-root
  entry names come from parameter expansion, `realpath` runs only when a
  symlink is on the path, and idempotent `mkdir -p` calls sit behind an
  existence check.
- Pi integration: pi-subagents state under the agent root (`missions/`,
  `pi-subagents/`, `profiles/`, `agent-memory/`) joins the machine-local
  writable closure instead of mounting read-only or falling on the per-run
  tmpfs.
- Pi integration: the pi-cache-optimizer stats directory under the agent root
  (`pi-cache-optimizer-stats.d/`) joins the machine-local writable closure
  instead of mounting read-only or falling on the per-run tmpfs.
- Pi integration: the pi-vctx ref store under the agent root (`vctx/`) joins
  the machine-local writable closure instead of mounting read-only or
  falling on the per-run tmpfs.

### Fixed

- `just bench` fork census counted 0 forks on real runs (depth-blind trace
  regex) and attributed forks to the wrong phase.

## [0.2.0] - 2026-10-30

### Added

- `devbox` extracted into a standalone repository: mount-isolated developer
  box using Bubblewrap for interactive shells, Pi, OpenCode, and tools.
- Policy-enforcing in-box `git` wrapper (`devbox-git`) denying network
  operations, history rewriting, destructive cleanup, and configuration
  escapes.
- Pi integration: read-only resource closure, machine-local writable state,
  explicit `--allow-pi-config` boundary, command guard with agent-context
  injection.
- OpenCode integration: entry guard plus structural plugin-integrity preflight.
- Integrations: AWS, clipboard, SSH agent (opt-in), Neovim/tmux terminal
  sockets, optional GUI/web-developer mode, host development toolchains.
- `--locked` hardened preset and `--doctor` / `--validate` self-diagnostics.
