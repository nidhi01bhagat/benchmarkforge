# BF-003: Completion Resolution Diagnostics — API Design

## 1. Design goals

- Preserve existing Click completion behavior.
- Provide diagnostics through an explicit opt-in API.
- Reuse existing completion resolution logic.
- Avoid executing command callbacks or interactive prompts.
- Keep custom completion implementations compatible.

## 2. Proposed API

Add a method to ShellComplete:

get_completions_with_diagnostics(args, incomplete)

The method returns a structured diagnostic result rather than
changing the existing get_completions() return type.

## 3. Diagnostic report

The report should contain:

- command_path: list of resolved command names
- target_type: command, option, or argument
- target_name: parameter name, or null for command completion
- original_incomplete: original incomplete input
- normalized_incomplete: normalized input passed to the resolver
- resolution_reason: one of the four documented reason values
- completions: list of CompletionItem objects

## 4. Resolution reasons

- command_or_option_name
- option_value
- argument_value
- command_fallback

## 5. Compatibility

- Existing get_completions() remains unchanged.
- Existing complete() behavior remains unchanged.
- No shell protocol changes.
- No changes to CompletionItem.
- Custom parameter and command completion methods remain supported.

## 6. Implementation approach

1. Introduce an internal resolution helper that returns the selected
   object, normalized input, and resolution reason.
2. Preserve _resolve_incomplete() compatibility by reusing the helper.
3. Build the command path from the resolved Context hierarchy.
4. Call the selected object's shell_complete() method.
5. Construct the diagnostic report.
6. Add focused tests for the new API.
7. Run the existing shell completion regression tests.

## 7. Open design questions

- Should the diagnostic report be a dataclass or a TypedDict?
- Should the report be publicly exported from click.shell_completion?
- How should chained groups be represented in command_path?

## 8. Status

Proposed design only. No Click source files have been modified.

## 9. Finalized design decisions

- The report will be represented by a Python dataclass named
  CompletionDiagnostics.
- The report type will be available from click.shell_completion.
- The command path will represent the active resolved Context hierarchy,
  using Context.info_name where available.
- For chained groups, the report represents the active context hierarchy,
  not previously executed sibling commands.
- The report will contain completion suggestions but no unrelated
  parsed parameter values.
- Existing completion APIs and shell output must remain compatible.
