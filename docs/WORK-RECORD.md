# Work record

## 2026-12-04 - Initial repository

User selected Curiosities and authorized a repository under robotdad, Smart Tool Creator init, then collaborative work on the contracts. Created a private GitHub repository and initialized with Smart Tool Creator 0.6.1, the companion skill and all four generated provider adapters. No MCP App or domain capabilities added.

Next: develop docs/00-vision.md and the project contracts using Amplifier Converge. The generated vision is a starting template, not an accepted agreement. Discussion includes finding references, selecting and saving results, natural-language retrieval, scoped annotations, cross-project use and an optional gallery. Those behaviors are not implemented.

Scaffold verification on Windows/Python 3.13.11: 134 tests passed, one skipped; lock, lint, formatting and type checks passed; deterministic conformance passed all 17 checks. Default long temporary paths caused one Claude adapter test to fail. A short test root resolved it without changing generated code. Run pytest with a fresh short --basetemp directory whose parent exists. Set PYTHONUTF8=1 for the conformance runner to avoid Windows subprocess decoding errors. No live provider calls were tested. Conformance does not establish reference-collection functionality.
