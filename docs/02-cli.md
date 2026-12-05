# CLI Reference

The CLI is a thin wrapper over the [library](01-library.md): one command per capability, taking the same arguments under the same names, and doing nothing the library does not. 
What each argument means and what a capability returns or raises is documented there. This page covers only what the CLI adds: the invocation shape, and what reaches stdout, stderr, and the exit code.

Results go to stdout and diagnostics to stderr. A failure the library can name prints its message and remedy to stderr and exits 1; a bad invocation exits 2.

`curiosities --version` (or `-V`) prints the distribution name and its installed version.

## Help

```
curiosities -h                 terse summary for a person: the commands, a line each
curiosities --help             the tool's skill, written for an agent driving it
curiosities <command> -h       terse summary of one command: its arguments and defaults
curiosities <command> --help   that command's skill, written for an agent about to call it
```

`--help` on the tool prints what `lib.skill()` returns and on a command what `lib.skill("<command>")` returns; the CLI adds nothing of its own.

## curiosities manifest

```bash
curiosities manifest
```

`lib.load_manifest()`, printed as JSON.

## curiosities list-intelligence-models

```bash
curiosities list-intelligence-models
```

`lib.list_intelligence_models()`, printed as JSON.

## Reference capabilities

```bash
curiosities collect REQUEST [--library PATH]
curiosities manage REQUEST [--library PATH]
curiosities discover REQUEST [--library PATH] [--model provider/model] [--agent-provider amplifier-agent] [--reasoning-effort low]
curiosities gallery SELECTION_ID SELECTION_VERSION [--library PATH] [--port 0]
```

REQUEST is a UTF-8 JSON file path; `-` reads stdin. collect/manage/discover call the corresponding library function and print JSON. A partial acquisition returns a qualified receipt. Blocked, exhausted or cancelled discovery exits 1 after printing its result. A malformed request exits nonzero with an explanation. Gallery prints its private loopback URL and runs until Ctrl+C; callers can use the library handle instead.

See each command's --help for request fields and return types. The library owns actions, acquisition, discovery and gallery behavior.

Reasoning effort defaults to `low`. Higher effort is an explicit override, for example `--reasoning-effort high`; Curiosities does not escalate it automatically.

`discover` searches the selected library or reviews supplied `seeds`/`candidates`. External search is the caller's responsibility. The former JSON `connector` field is rejected. Acquisition of supplied URLs remains available; saved-library data requires no migration.
