"""moxiw: trailing audit.

Reads file paths, one per line, and audits what trails them. OK: nothing odd.
FIXABLE: trailing spaces or tabs, trailing slashes, or a trailing dot on the
last name (Windows drops it); --apply writes the cleaned path. WARN: the path
ends in ``.`` or ``..`` as a whole component, or collides, ignoring case, with
an earlier path.

>>> clean("src/a.txt  ")
'src/a.txt'
>>> clean("src/dir///")
'src/dir'
>>> clean("/")
'/'
>>> clean("notes.")
'notes'
>>> clean("a\\\\b\\\\")
'a/b'
>>> check("src/a.txt", set())
('OK', 'src/a.txt')
>>> check("src/a.txt ", set())
('FIXABLE', 'src/a.txt')
>>> check("src/..", set())[0]
'WARN'
>>> seen = set(); _ = check("Docs/Readme.md", seen)
>>> check("docs/README.md", seen)[0]
'WARN'
>>> import tempfile, os
>>> p = os.path.join(tempfile.mkdtemp(), "p.txt")
>>> _ = open(p, "w").write("a/b.txt\\nc/d/ \\nE/f\\ne/F\\n")
>>> run([p])
[OK] moxiw path=1 a/b.txt
[FIXABLE] moxiw path=2 c/d/·
[OK] moxiw path=3 E/f
[WARN] moxiw path=4 e/F
1
>>> run(["--first", "2", "--json", p])
[{"path": 1, "status": "OK", "text": "a/b.txt"}, {"path": 2, "status": "FIXABLE", "text": "c/d/\\u00b7"}]
1
>>> run(["--apply", p]) and None
[OK] moxiw path=1 a/b.txt
[FIXABLE] moxiw path=2 c/d/·
[OK] moxiw path=3 E/f
[WARN] moxiw path=4 e/F
>>> open(p + ".fixed").read().splitlines()
['a/b.txt', 'c/d', 'E/f', 'e/F']
>>> run([])
2
"""
import json
import re
import sys

VERSION = "0.3.6"
USAGE = "usage: moxiw [--first N] [--from-stdin] [--json] [--apply] FILE"


def clean(path):
    """The path without trailing blanks, slashes or a trailing dot on the last name."""
    p = path.replace("\\", "/").rstrip(" \t")
    if p.strip("/") == "":
        return "/" if p else p
    p = p.rstrip("/")
    last = p.rsplit("/", 1)[-1]
    if last not in (".", "..") and last.endswith("."):
        p = p.rstrip(".")
    return p


def show(line):
    """Line cut to 70 characters, with trailing blanks made visible as a middle dot."""
    body = line.rstrip(" \t")
    return (body + "\u00b7" * (len(line) - len(body)))[:70]


def check(path, seen):
    """Return (status, cleaned_path); seen collects case-folded cleaned paths."""
    new = clean(path)
    last = new.rsplit("/", 1)[-1]
    key = new.casefold()
    first_seen = key in seen
    seen.add(key)
    if last in (".", "..") and new not in ("/",):
        return "WARN", new
    if first_seen:
        return "WARN", new
    return ("OK" if new == path else "FIXABLE"), new


def run(argv):
    """Check the inputs named in argv and return an exit code."""
    opts = dict.fromkeys(("--from-stdin", "--json", "--apply"), False)
    first, paths = None, []
    args = list(argv)
    while args:
        a = args.pop(0)
        if a in opts:
            opts[a] = True
        elif a == "--first":
            try:
                first = int(args.pop(0))
                assert first > 0
            except (IndexError, ValueError, AssertionError):
                print("moxiw: --first needs a positive integer", file=sys.stderr)
                return 2
        elif a.startswith("--"):
            print("moxiw: unknown option " + a, file=sys.stderr)
            return 2
        else:
            paths.append(a)
    if not opts["--from-stdin"] and len(paths) != 1:
        print(USAGE, file=sys.stderr)
        return 2
    try:
        text = sys.stdin.read() if opts["--from-stdin"] else open(paths[0], encoding="utf-8").read()
    except (OSError, UnicodeDecodeError) as exc:
        print("moxiw: cannot read input: %s" % exc, file=sys.stderr)
        return 2
    lines = [l for l in text.splitlines() if l.strip() and not l.lstrip().startswith("#")]
    seen, findings, fixed, failed = set(), [], [], 0
    for n, line in enumerate(lines[:first], 1):
        status, new = check(line, seen)
        fixed.append(new if status != "WARN" else line.rstrip())
        failed += status != "OK"
        findings.append({"path": n, "status": status, "text": show(line)})
        if not opts["--json"]:
            print("[%s] moxiw path=%d %s" % (status, n, show(line)))
    if opts["--json"]:
        print(json.dumps(findings))
    if opts["--apply"] and not opts["--from-stdin"]:
        with open(paths[0] + ".fixed", "w", encoding="utf-8") as fh:
            fh.write("".join(l + "\n" for l in fixed))
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(run(sys.argv[1:]))
