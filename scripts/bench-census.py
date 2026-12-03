#!/usr/bin/env python3
"""Fork census over a `bash -x` trace of a shell script.

usage: bench-census.py TRACE SCRIPT

TRACE must come from PS4='+T ${EPOCHREALTIME} ${LINENO}: ' (scripts/bench sets
it). SCRIPT is the traced launcher, read only for its function definitions:
xtrace prints a function call exactly like an external command, so without
that list every `add_parent_dirs_once` call would be counted as a fork.
"""
import re
import sys

# xtrace repeats PS4's leading '+' once per subshell level: one or more pluses,
# and their count is the nesting depth.
TRACE_LINE = re.compile(r"^(\++)T ([0-9.]+) (\d+): (.*)")
# name() {, function name {, function name() { — at any indent.
FUNCTION_DEF = re.compile(r"^[ \t]*(?:function[ \t]+)?([A-Za-z_]\w*)[ \t]*\(\)?[ \t]*\{", re.M)
# NAME=v NAME+=v NAME[k]=v NAME+=(…) NAME[k]+=(…): assignments never fork by
# themselves; anything they run in $(…) is traced on its own deeper line.
ASSIGNMENT = re.compile(r"^[A-Za-z_]\w*(\[[^\]]*\])?\+?=")
# NAME=(…) / NAME+=(…): a compound assignment fills the rest of the trace line
# with its elements, unlike NAME=v, which may prefix a real command.
COMPOUND_ASSIGNMENT = re.compile(r"^[A-Za-z_]\w*(\[[^\]]*\])?\+?=\(")
PHASE_LABEL = re.compile(r"^trace_startup '([^']+)'")
# Builtins and keywords run in-process.
NON_FORK = {
    "((", "[[", "[", "test", "if", "then", "else", "elif", "fi", "for", "while",
    "until", "do", "done", "case", "esac", "function", "select", "in", "printf",
    "echo", "read", "shift", "unset", "export", "local", "declare", "typeset",
    "readonly", "set", "trap", "eval", "source", ".", ":", "true", "false", "cd",
    "pwd", "type", "command", "builtin", "hash", "getopts", "let", "break",
    "continue", "exit", "wait", "kill", "umask", "compgen", "complete", "mapfile",
    "readarray", "shopt", "enable", "help", "return",
}


def fork_name(cmd, functions):
    """External command a traced line forks, or None when it runs in-process."""
    words = cmd.split(None, 1)
    if not words:
        return None
    first = words[0]
    # `VAR=x cmd args` forks for cmd, so look past leading assignments.
    # shortcut: a prefix like X='a b' cmd is missed too, upgrade when a real trace shows one
    while ASSIGNMENT.match(first):
        if len(words) < 2 or COMPOUND_ASSIGNMENT.match(first) or first.count("'") % 2 or first.count('"') % 2:
            return None  # bare, compound or multi-word assignment: its $(...) is traced deeper
        words = words[1].split(None, 1)
        first = words[0]
    if first in NON_FORK:
        return None
    if first == "exec":
        # `exec >file` / `exec 3<file` only redirect: a program name never
        # contains a redirection character.
        words = words[1].split(None, 1) if len(words) > 1 else []
        if not words or "<" in words[0] or ">" in words[0]:
            return None
        first = words[0]
    return None if first in functions else first


def main(trace_path, script_path):
    with open(script_path, errors="replace") as script:
        functions = set(FUNCTION_DEF.findall(script.read()))
    counts = {}
    phase_forks = {}
    pending = {}
    traced = []  # (timestamp, source line, command) per trace line, for hot lines
    subshells = 0
    prev_depth = 1
    with open(trace_path, errors="replace") as trace:
        for raw in trace:
            m = TRACE_LINE.match(raw)
            if not m:
                continue
            depth = len(m.group(1))
            t = float(m.group(2))
            content = m.group(4)
            # Each descent into a deeper level is one $(...)/( ) entered.
            subshells += max(0, depth - prev_depth)
            prev_depth = depth
            traced.append((t, int(m.group(3)), content))
            label = PHASE_LABEL.match(content)
            if label:
                # a label closes its phase: forks seen after it belong to the next phase
                phase_forks[label.group(1)] = pending
                pending = {}
            name = fork_name(content, functions)
            if name is not None:
                counts[name] = counts.get(name, 0) + 1
                pending[name] = pending.get(name, 0) + 1

    phase_forks["(after bwrap command built)"] = pending
    span = traced[-1][0] - traced[0][0] if traced else 0.0
    print(f"trace lines: {len(traced)} (all depths), span: {span * 1000:.0f}ms (inflated by tracing)")
    print(f"external forks: {sum(counts.values())}")
    print(f"subshells ($(...)/( ), from trace depth — approximate): {subshells}")
    for name, count in sorted(counts.items(), key=lambda kv: -kv[1])[:15]:
        print(f"  {count:4d}x  {name}")
    print("per-phase fork attribution:")
    for phase, pk in phase_forks.items():
        total = sum(pk.values())
        top = ", ".join(f"{v}x {k}" for k, v in sorted(pk.items(), key=lambda kv: -kv[1])[:6])
        print(f"  [{phase}] {total} forks: {top}")

    # Hot lines: biggest traced-time gaps attributed to the preceding source
    # line. Tracing inflates absolute values ~5-10x; relative shares still
    # identify interpreter-hot functions reliably.
    gaps = [
        ((traced[i + 1][0] - traced[i][0]) * 1000, traced[i][1], traced[i][2][:90])
        for i in range(len(traced) - 1)
    ]
    gaps.sort(reverse=True)
    print("hot lines (traced-ms, inflated — compare shares, not absolutes):")
    for d, lineno, content in gaps[:12]:
        print(f"  {d:7.1f}ms L{lineno}: {content}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(f"usage: {sys.argv[0]} TRACE SCRIPT")
    sys.exit(main(sys.argv[1], sys.argv[2]))
