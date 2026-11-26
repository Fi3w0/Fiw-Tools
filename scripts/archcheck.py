#!/usr/bin/env python3
"""archcheck: keeps a repo's architecture the way Fi3w0 designed it.

Rules live in archcheck.json at the repo root:
  max_lines      new source files may not exceed this (split by concern instead)
  size_exempt    globs exempt from max_lines (tests, generated files)
  ratchet        existing oversized files and their current size: they may shrink, never grow
  boundaries     module boundaries: files matching `paths` (minus `except`) must not match `forbid`
  forbid         patterns that must not appear in matching files (hardcoded paths, outputs, vendors)

  python3 scripts/archcheck.py            check; exit 1 on any violation
  python3 scripts/archcheck.py --init     record current oversized files in the ratchet
  python3 scripts/archcheck.py --tighten  lower the ratchet to current sizes, drop fixed files

Copied from Kelp-skills (skills/arch-check). Version 1. Python 3.8+, no dependencies.
"""
import json
import os
import re
import subprocess
import sys

RULES_FILE = "archcheck.json"


def glob_re(pattern):
    out, i = "", 0
    while i < len(pattern):
        if pattern.startswith("**/", i):
            out += "(?:.*/)?"; i += 3
        elif pattern.startswith("**", i):
            out += ".*"; i += 2
        elif pattern[i] == "*":
            out += "[^/]*"; i += 1
        elif pattern[i] == "?":
            out += "[^/]"; i += 1
        else:
            out += re.escape(pattern[i]); i += 1
    return re.compile("^" + out + "$")


def matcher(globs):
    regs = [glob_re(g) for g in globs or []]
    return lambda path: any(r.match(path) for r in regs)


def repo_files(root):
    try:
        out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "-z"], cwd=root,
                             check=True, capture_output=True).stdout.decode("utf-8", "replace")
        return sorted(p for p in out.split("\0") if p and os.path.isfile(os.path.join(root, p)))
    except (OSError, subprocess.CalledProcessError):
        files = []
        for d, dirs, fs in os.walk(root):
            dirs[:] = [x for x in dirs if not x.startswith(".") and x not in ("build", "target", "node_modules")]
            files += [os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/") for f in fs]
        return sorted(files)


def read_lines(path):
    with open(path, "rb") as fh:
        data = fh.read()
    if b"\0" in data[:4096]:
        return None
    return data.decode("utf-8", "replace").splitlines()


def load(root):
    with open(os.path.join(root, RULES_FILE)) as fh:
        return json.load(fh)


def save(root, rules):
    with open(os.path.join(root, RULES_FILE), "w") as fh:
        json.dump(rules, fh, indent=2)
        fh.write("\n")


def check(root, rules):
    is_source = matcher(rules.get("sources", []))
    exempt = matcher(rules.get("size_exempt", []))
    max_lines = int(rules.get("max_lines", 400))
    ratchet = rules.get("ratchet", {})
    bounds = [(b, matcher(b.get("paths")), matcher(b.get("except")), [re.compile(p) for p in b["forbid"]])
              for b in rules.get("boundaries", [])]
    forbids = [(f, matcher(f.get("paths", ["**"])), matcher(f.get("except")), [re.compile(p) for p in f["patterns"]])
               for f in rules.get("forbid", [])]
    problems, sizes = [], {}
    for path in repo_files(root):
        if path in (RULES_FILE, "scripts/archcheck.py"):
            continue
        source = is_source(path)
        checked = source or any(m(path) for _, m, _, _ in bounds + forbids)
        if not checked:
            continue
        lines = read_lines(os.path.join(root, path))
        if lines is None:
            continue
        if source and not exempt(path):
            n = len(lines)
            sizes[path] = n
            limit = ratchet.get(path)
            if limit is not None and n > limit:
                problems.append("%s grew to %d lines (was %d). Oversized files may only shrink: move the new code into its own file." % (path, n, limit))
            elif limit is None and n > max_lines:
                problems.append("%s has %d lines (limit %d). Split it by concern into smaller files." % (path, n, max_lines))
        for rule, inside, outside, regs in bounds + forbids:
            if not inside(path) or outside(path):
                continue
            for i, line in enumerate(lines, 1):
                if any(r.search(line) for r in regs):
                    problems.append("%s:%d breaks \"%s\": %s" % (path, i, rule["name"], line.strip()[:120]))
                    break
    return problems, sizes


def main(argv):
    root = os.getcwd()
    if not os.path.exists(os.path.join(root, RULES_FILE)):
        print("archcheck: no %s in %s" % (RULES_FILE, root))
        return 2
    rules = load(root)
    problems, sizes = check(root, rules)
    max_lines = int(rules.get("max_lines", 400))
    if argv[:1] in (["--init"], ["--tighten"]):
        ratchet = rules.get("ratchet", {}) if argv[0] == "--tighten" else {}
        for path, n in sizes.items():
            if n > max_lines:
                ratchet[path] = min(n, ratchet.get(path, n)) if argv[0] == "--tighten" else n
        ratchet = {p: v for p, v in ratchet.items() if p in sizes and sizes[p] > max_lines}
        rules["ratchet"] = dict(sorted(ratchet.items()))
        save(root, rules)
        print("archcheck: ratchet holds %d oversized files" % len(ratchet))
        problems, _ = check(root, rules)
    for p in problems:
        print("archcheck: " + p)
    print("archcheck: %s (%d files checked)" % ("ok" if not problems else "%d problems" % len(problems), len(sizes)))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
