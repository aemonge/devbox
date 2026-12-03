#!/usr/bin/env bats

# Logic-only tests for scripts/bench-census.py: a synthetic `bash -x` trace
# (PS4='+T ${EPOCHREALTIME} ${LINENO}: ') is written by hand, so no sandbox,
# namespaces, or devbox run is needed. The shapes mirror real bash: scalar
# assignments print expanded (`entry_name=x`) with the inner command on its
# own deeper line, and a function call prints exactly like an external command.

BATS_TEST_DIRNAME_ROOT="${BATS_TEST_DIRNAME}/.."
CENSUS="${BATS_TEST_DIRNAME_ROOT}/scripts/bench-census.py"

setup() {
    # Trace of this imaginary tail of a launcher:
    #   101: mkdir -p -- /x/dir
    #   102: trace_startup 'host development tool binds prepared'
    #   103: entry_name=$(basename -- "$(realpath -- /x)")
    #   104: [[ -d /x ]]
    #   105: local foo=bar
    #   106: exec bwrap --ro-bind a b
    #   107: FOO=1 /x/bin/helper a b   (one-line prefix-assignment shape)
    #   108: EXTRA_BINDS+=("${bind_flag}" "${sand_p}")
    #   109: DEVBOX_CACHE_BWRAP_VERSION='bubblewrap 0.13.1'   (quoted value with a space)
    # The 400ms gap after L103's realpath makes it the hottest line.
    cat >"${BATS_TEST_TMPDIR}/trace.txt" <<'EOF'
+T 1796292312.000001 101: mkdir -p -- /x/dir
+T 1796292312.000002 102: trace_startup 'host development tool binds prepared'
+++T 1796292312.000003 103: realpath -- /x
++T 1796292312.400003 103: basename -- /x
+T 1796292312.400004 103: entry_name=x
+T 1796292312.400005 104: [[ -d /x ]]
+T 1796292312.400006 105: local foo=bar
+T 1796292312.400007 106: exec bwrap --ro-bind a b
+T 1796292312.400008 107: FOO=1 /x/bin/helper a b
+T 1796292312.400009 108: EXTRA_BINDS+=("${bind_flag}" "${sand_p}")
+T 1796292312.400010 109: DEVBOX_CACHE_BWRAP_VERSION='bubblewrap 0.13.1'
devbox: a stderr line that is not a trace line
EOF
    # The traced script: trace_startup is its only function.
    cat >"${BATS_TEST_TMPDIR}/launcher.sh" <<'EOF'
#!/usr/bin/env bash
trace_startup() {
    :
}
mkdir -p -- /x/dir
entry_name=$(basename -- "$(realpath -- /x)")
exec bwrap --ro-bind a b
FOO=1 /x/bin/helper a b
DEVBOX_CACHE_BWRAP_VERSION='bubblewrap 0.13.1'
EOF
}

@test "census counts external forks at every trace depth and splits them by phase" {
    run python3 "${CENSUS}" "${BATS_TEST_TMPDIR}/trace.txt" "${BATS_TEST_TMPDIR}/launcher.sh"
    [ "$status" -eq 0 ]
    summary="${output%%hot lines*}"
    [[ "${summary}" == "trace lines: 11 (all depths), "* ]]
    [[ "${summary}" == *$'\nexternal forks: 5\n'* ]]
    for cmd in mkdir basename realpath bwrap /x/bin/helper; do
        [[ "${summary}" == *$'\n'"$(printf '  %4dx  %s' 1 "${cmd}")"$'\n'* ]]
    done
    [[ "${summary}" == *$'\n  [host development tool binds prepared] 1 forks: 1x mkdir\n'* ]]
    [[ "${summary}" == *$'\n  [(after bwrap command built)] 4 forks: '* ]]
    [[ "${summary}" != *"[(pre-phase)]"* ]]
}

@test "census credits no fork to builtins, assignments, or function calls and reads deep lines for hot lines" {
    run python3 "${CENSUS}" "${BATS_TEST_TMPDIR}/trace.txt" "${BATS_TEST_TMPDIR}/launcher.sh"
    [ "$status" -eq 0 ]
    summary="${output%%hot lines*}"
    [[ "${summary}" == *$'\nsubshells ($(...)/( ), from trace depth — approximate): 2\n'* ]]
    for non_fork in '[[' local entry_name=x trace_startup '"${sand_p}")' "0.13.1'"; do
        [[ "${summary}" != *"${non_fork}"* ]]
    done
    [[ "${output}" == *"hot lines (traced-ms, inflated — compare shares, not absolutes):"* ]]
    [[ "${output}" == *$'\n    400.0ms L103: realpath -- /x'* ]]
}
