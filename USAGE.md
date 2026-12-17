# Using moxiw

This usage guide shows how to run moxiw on file paths, from a one-off trailing audit check to a step in a CI job.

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
