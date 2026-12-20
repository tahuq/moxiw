# moxiw

A tiny Python checker: trailing audit for file paths, readable in one sitting.

Trailing audit checks for file paths (python, single file, no dependencies)


## Documentation

- [Usage guide](./USAGE.md): commands, flags and exit codes
- [Design notes](./DESIGN.md): scope and the decisions behind the output format
- [FAQ](./FAQ.md): common questions about trailing audit
- [Changelog](./CHANGELOG.md): what changed in each release
- [Examples](./EXAMPLES.md): sample inputs and the reports they produce
- [Releases](https://github.com/tahuq/moxiw/releases) and [wiki](https://github.com/tahuq/moxiw/wiki)

## Quick start

```sh
python3 src/main.py paths.txt
```

From code:

```python
from main import run

code = run(["--json", "sample.path"])
raise SystemExit(code)
```

Returns 0 if nothing was found, 1 if any check failed, 2 if the input could not be read.

## The problem

Edge cases drive this project. Paths pick up trailing debris easily: a space from a copy and paste, a slash from tab completion, a dot typed by habit. Some systems ignore it and others do not. Windows silently drops a trailing dot or space from a file name, so `build/output.` and `build/output` are the same file there but two different names elsewhere, and a trailing slash can turn a file lookup into a directory lookup.

moxiw reads a list of paths, one per line, and audits how each one ends.

## Setup

```sh
pip install git+https://github.com/tahuq/moxiw
```

Zero dependencies; requires Python 3.10 or newer. The tool is the single file `src/main.py`.

## Input

One path per line. Lines that are empty or start with `#` are skipped; everything else is a path, numbered from 1 as `path=N`. Trailing spaces and tabs are part of the path and are what moxiw is looking for, so they are not trimmed on input. In the report they are shown as a middle dot so you can see them.

```text
# exported paths
src/main.py
src/util/···
build/output.
docs/Readme.md
docs/README.md
logs/..
assets\img\logo.png\
```

(The three dots after `src/util/` stand for three trailing spaces.)

```sh
python3 src/main.py paths.txt
```

```text
[OK] moxiw path=1 src/main.py
[FIXABLE] moxiw path=2 src/util/···
[FIXABLE] moxiw path=3 build/output.
[OK] moxiw path=4 docs/Readme.md
[WARN] moxiw path=5 docs/README.md
[WARN] moxiw path=6 logs/..
[FIXABLE] moxiw path=7 assets\img\logo.png\
```

The exit status is 1.

## Checks

For each path moxiw computes a cleaned form: backslashes become `/`, trailing spaces, tabs and slashes are removed, and a trailing dot is removed from the last name. A lone `/` stays as it is.

- `OK`: the path is already equal to its cleaned form, and no earlier path has the same cleaned form ignoring case.
- `FIXABLE`: the cleaned form differs from the path. `--apply` writes the cleaned form.
- `WARN`: the last component is `.` or `..`, which cannot be tidied by dropping characters, or the cleaned path equals an earlier one when case is ignored, as `docs/README.md` does against `docs/Readme.md` above. Case-insensitive file systems would treat the two as one file.

Backslash conversion counts as a change, so the last sample line (`assets\img\logo.png\`) is `FIXABLE` for both its slashes and its trailing separator.

## Command-line options

| Option | Effect |
|---|---|
| `--first N` | check only the first N paths |
| `--from-stdin` | take input on standard input |
| `--json` | emit a JSON array of findings |
| `--apply` | write fixes to a new file |

`--first` needs a positive integer. An unknown `--` option exits with 2.

### JSON output

```sh
python3 src/main.py --json --first 3 paths.txt
```

```text
[{"path": 1, "status": "OK", "text": "src/main.py"}, {"path": 2, "status": "FIXABLE", "text": "src/util/\u00b7\u00b7\u00b7"}, {"path": 3, "status": "FIXABLE", "text": "build/output."}]
```

The array has `path`, `status` and `text` for each finding and replaces the line-per-path report. `text` keeps the visible dots for trailing blanks, in escaped form.

### Applying fixes

```sh
python3 src/main.py --apply paths.txt > /dev/null
cat paths.txt.fixed
```

```text
src/main.py
src/util
build/output
docs/Readme.md
docs/README.md
logs/..
assets/img/logo.png
```

`FIXABLE` and `OK` paths are written in cleaned form; `WARN` paths are copied as they were, apart from trailing whitespace. Comments and blank lines are dropped. The original is never touched.

## Reading from standard input

```sh
cat pipe.txt | python3 src/main.py --from-stdin
```

```text
[FIXABLE] moxiw path=1 tmp/x/
```

`--apply` has no effect on standard input.

## Edge cases

```text
[OK] moxiw path=1 x
[FIXABLE] moxiw path=2 /y/
[OK] moxiw path=3 /
[FIXABLE] moxiw path=4 name.
[WARN] moxiw path=5 ..
```

The file here holds `x`, `/y/`, `/`, `name.` and `..`. A root path `/` is never altered, a leading slash is kept, and a bare `..` is a warning. Paths are compared as text; moxiw never touches the file system, so it works on lists of paths from other machines.

## Why these checks

- Trailing whitespace is invisible in most editors and terminals, yet `"report.txt "` and `"report.txt"` are different names on Linux and macOS and the same name on Windows. Scripts that build paths from lists hit it constantly.
- A trailing slash asserts a directory. `rm -r dir/` and `rm -r dir` behave the same, but some tools treat `file/` as an error and some strip it.
- A trailing dot is dropped by Windows when creating the file, so a program that wrote `output.` and later looks for `output.` may not find what it wrote.
- Case collisions only show up when a repository is checked out on a case-insensitive system, long after the paths were created.

Each of these is cheap to detect on a list of paths, before anything touches a disk.

## In CI

Check a manifest of paths before it is committed, without printing anything on success:

```sh
python3 src/main.py --json manifest.txt > audit.json || echo "manifest has path problems, see audit.json" >&2
```

The JSON array is written whether or not the check fails, so it can be kept as a build artifact. Use `--first 100` on a very long list for a quick sample.

## Using it from code

`clean(path)` returns the cleaned form, `check(path, seen)` returns the status and cleaned path (pass a set to collect case-folded paths across calls), and `run(argv)` returns the status without exiting.

```python
from main import clean

print(clean("build/output."))
```

```text
build/output
```

## Return codes

| Code | Meaning |
|---|---|
| 0 | nothing was found |
| 1 | at least one path is `WARN` or `FIXABLE` |
| 2 | the input could not be read, an option is unknown, or `--first` has a bad value |

`--apply` and `--json` do not change the code.

## Not supported

Pathological inputs may be slow; correctness wins. moxiw does not check that paths exist, does not normalise `.` or `..` segments in the middle of a path, does not consider path length limits, and treats `\` as a separator on every platform.

## Troubleshooting

A file that cannot be read is reported on standard error, and the status is 2:

```text
moxiw: cannot read input: [Errno 2] No such file or directory: 'gone.txt'
```

If a trailing space is not reported, the editor that produced the list may have trimmed it, or the line is only whitespace, which is skipped.

## Common questions

**Why not a full framework?**
This is meant to be dropped into a script without adding a dependency tree.

**Does it rename files?**
No. It only reads a list and optionally writes a cleaned list.

**Why are collisions a warning and not a fix?**
There is no safe way to decide which of two paths is the right one.

## How it is tested

The file has doctests:

```sh
python3 -m doctest src/main.py
```

No output means they passed.

## Reporting issues

Open an issue with the smallest path list that shows the problem.

## Principles

Unclear input is flagged rather than interpreted. Fails closed; options open it up. Everything is a command-line option.

## Releases

- 0.1.0 published as a GitHub release.
