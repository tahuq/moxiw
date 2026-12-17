# moxiw

A tiny Python checker: trailing audit for file paths, readable in one sitting.

Trailing audit checks for file paths (python, single file, no dependencies)


## Links

- [Releases](https://github.com/tahuq/moxiw/releases) and [wiki](https://github.com/tahuq/moxiw/wiki)

## Setup

```sh
pip install git+https://github.com/tahuq/moxiw
```

Zero dependencies; requires Python 3.10 or newer.

## Quick start

```sh
python -m moxiw sample.path
```

From code:

```python
from main import run

code = run(["--json", "sample.path"])
raise SystemExit(code)
```

Returns 0 if nothing was found, 1 if any check failed, 2 if the input could not be read.

## Command-line options

| Option | Effect |
|---|---|
| `--first N` | check only the first N paths |
| `--from-stdin` | take input on standard input |
| `--json` | emit a JSON array of findings |
| `--apply` | write fixes to a new file |

## The problem

Unicode file names may be stored in NFC or NFD depending on the OS. That alone justifies a check. Add the fact that symlinks can make two different paths point to one file.

## Checks

- Case-insensitive file systems make Readme.md and README.md collide.
- Windows accepts both slashes but some APIs only one.
- Path length limits differ between systems and APIs.

## Common questions

**CI friendly?**
Yes; exit status plus optional JSON.

**Why not a full framework?**
This is meant to be dropped into a script without adding a dependency tree.

**Large inputs?**
It reads paths incrementally, so memory use stays low.


## Reporting issues

Please paste the exact input; most bugs are edge cases.

## Reference

Unicode file names may be stored in NFC or NFD depending on the OS. Symlinks can make two different paths point to one file. Case-insensitive file systems make Readme.md and README.md collide. Windows accepts both slashes but some APIs only one. Path length limits differ between systems and APIs. Reserved names like CON and NUL cannot be files on Windows.

## Example run

```
[FIXABLE] moxiw path=1 Unicode file names may be stored in NFC or NFD depending on 
[FIXABLE] moxiw path=2 symlinks can make two different paths point to one file
[OK] moxiw path=3 case-insensitive file systems make Readme.md and README.md c
[FIXABLE] moxiw path=4 Windows accepts both slashes but some APIs only one
[WARN] moxiw path=5 path length limits differ between systems and APIs
[FIXABLE] moxiw path=6 reserved names like CON and NUL cannot be files on Windows
[WARN] moxiw path=7 Unicode file names may be stored in NFC or NFD depending on 
```

## How it is tested

Tests run every check against small inputs and compare the result with a golden file. Regressions get a new golden file.

## Principles

Fails closed; options open it up. Stable ordering of results. Unclear input is flagged rather than interpreted.

## Releases

- 0.1.0 published as a GitHub release.

## Scope

moxiw only handles trailing audit for file paths. Anything outside that, such as converting formats or fixing unrelated problems, is left to other tools so the output stays small and predictable.
