# BF-003: Completion Resolution Diagnostics

## Repository
- Project: pallets/click
- Version: 8.5.1
- Base commit: cf19179e8e2fd54c601378cec9e0d21bb12b6fb1
- Language: Python
- Test runner: pytest

## Problem

Click resolves the command context and determines which command,
option, or argument should provide shell completions.

The resolution logic is implemented through:
- _resolve_context()
- _resolve_incomplete()
- _start_of_option()
- _is_incomplete_option()
- _is_incomplete_argument()

The current public completion flow returns completion items but does
not expose a structured diagnostic report describing the resolution
decision.

## Proposed feature

Add an opt-in completion resolution diagnostics API.

The API should expose a structured report containing:
- Resolved command path.
- Completion target type: command, option, or argument.
- Target parameter name when applicable.
- Original incomplete input.
- Normalized incomplete input.
- Resolution reason.
- Completion suggestions returned by the selected target.

Supported resolution reasons:
- command_or_option_name
- option_value
- argument_value
- command_fallback

## Expected behavior

1. Existing completion APIs must continue to work.
2. Diagnostics must be opt-in.
3. Normal shell completion output must remain unchanged.
4. Nested command resolution must be represented correctly.
5. Option values and positional arguments must be distinguished.
6. Existing custom shell completion implementations must remain
   compatible.
7. Diagnostics must not trigger command callbacks or interactive prompts.
8. The report must not expose sensitive parameter values beyond the
   input already supplied for completion.

## Explicit exclusions

- Do not change completion filtering behavior.
- Do not add new shell protocols.
- Do not add arbitrary metadata to CompletionItem.
- Do not attempt to explain every rejected completion candidate.
- Do not change normal command parsing or invocation behavior.

## Grounding evidence

Source files:
- src/click/shell_completion.py
- src/click/core.py

Relevant implementation:
- ShellComplete.get_completions()
- _resolve_context()
- _resolve_incomplete()
- _start_of_option()
- _is_incomplete_option()
- _is_incomplete_argument()

Relevant existing tests:
- tests/test_shell_completion.py
- tests/test_options.py
- tests/test_context.py

## Novelty status

Candidate grounded in the inspected Click 8.5.1 implementation.
The existing resolver selects a completion target, but the inspected
implementation does not expose a structured resolution report.

This is a candidate feature specification, not yet a validated task.
Further upstream novelty checks and regression testing are required.

## Acceptance criteria

- A diagnostic report identifies the selected completion target.
- The report identifies the resolution reason.
- Nested command paths are represented correctly.
- Option-value completion is distinguished from argument completion.
- Existing completion tests continue to pass.
- New feature tests pass with the reference implementation.
- Existing behavior remains unchanged when diagnostics are disabled.
