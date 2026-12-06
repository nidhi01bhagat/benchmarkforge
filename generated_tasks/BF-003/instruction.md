# Implement shell completion resolution diagnostics

You are working in a Click 8.5.1 source tree pinned to commit
`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`.

Add an opt-in API that reports how Click resolved a shell-completion
request without changing existing completion behavior.

## Required API

In `click.shell_completion`, add a public dataclass named
`CompletionDiagnostics` with these fields:

- `command_path: list[str]`
- `target_type: str`
- `target_name: str | None`
- `original_incomplete: str`
- `normalized_incomplete: str`
- `resolution_reason: str`
- `completions: list[CompletionItem[str]]`

Add `ShellComplete.get_completions_with_diagnostics(args, incomplete)`.
It must return `CompletionDiagnostics` and must not change the args list,
invoke command callbacks, or execute interactive prompts.

## Resolution behavior

Use the existing completion resolver so custom parameter and command
completion implementations continue to work.

The report must identify:

- `command_or_option_name` for incomplete command or option names
- `option_value` for an option value
- `argument_value` for a positional argument value
- `command_fallback` when no parameter remains

For nested commands, `command_path` must contain the active resolved
context hierarchy, such as `["cli", "get", "full"]`.

Keep these behaviors unchanged:

- `get_completions()` return values and normal shell formatting
- `complete()` behavior
- `CompletionItem`
- Existing command parsing and invocation
- Existing custom completion methods

Normalize shell representations of `--option=value` and `--option=`
consistently. The report must expose only the completion input and
completions, not unrelated parsed parameter values.