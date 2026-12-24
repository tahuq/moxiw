# moxiw

I wrote moxiw after the third time bool words in INI and config files broke a release; it is one Python file.

moxiw - bool words for INI and config files, in Python

## More docs

- [Usage](./USAGE.md)
- [Design](./DESIGN.md)

## Getting it

```sh
pip install git+https://github.com/tahuq/moxiw
```

Single file, standard library only. Works on Python 3.10 or newer.

## Running it

```sh
python -m moxiw sample.ini
```

From code:

```python
from main import run

code = run(["--format ndjson", "sample.ini"])
raise SystemExit(code)
```

Exit codes: 0 clean, 1 findings, 2 unreadable input.

## Flags

| Option | Effect |
|---|---|
| `--fail-fast` | stop at the first finding |
| `--silent` | suppress output; rely on the exit code |
| `--limit N` | inspect at most N settings |
| `-` | read from stdin |

## Motivation

It is easy to assume this is solved. It is not: line continuation with leading whitespace is a Python configparser feature, while repeated keys either override, append or raise, depending on the library.

## What it catches

- There is no INI standard; every parser picks its own comment and escape rules.
- Section names may or may not be case-sensitive.
- Inline comments after a value are part of the value for some parsers.

## Questions

**Is the ordering deterministic?**
Findings are ordered by position, then by rule name.

**How big can inputs be?**
Inputs are processed setting by setting, so size is bounded by disk, not memory.


## Helping out

Bug reports with a tiny reproducing setting get fixed first.

## Notes on INI and config files

Line continuation with leading whitespace is a Python configparser feature. Repeated keys either override, append or raise, depending on the library. There is no INI standard; every parser picks its own comment and escape rules. Section names may or may not be case-sensitive. Inline comments after a value are part of the value for some parsers. Keys outside any section are accepted by some parsers and rejected by others.

## Sample output

```
moxiw [note] setting #1: line continuation with leading whitespace is a Python config
moxiw [repair] setting #2: repeated keys either override, append or raise, depending on
moxiw [repair] setting #3: there is no INI standard; every parser picks its own comment
moxiw [repair] setting #4: section names may or may not be case-sensitive
moxiw [repair] setting #5: inline comments after a value are part of the value for some
```

## Tests

Each rule has a fixture under tests/ and an expected report; the runner diffs them exactly. A fixed bug gets a new fixture.

## Choices made

Strict by default, with flags to loosen. Output is ordered and reproducible. Ambiguity is reported, never guessed.

## History

- main: work in progress.
