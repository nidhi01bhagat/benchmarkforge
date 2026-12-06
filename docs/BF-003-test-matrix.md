# BF-003: Completion Resolution Diagnostics — Test Matrix

## 1. Basic resolution

| ID | Scenario | Expected result |
|---|---|---|
| T01 | Incomplete command name | Target type is command; reason is command_or_option_name |
| T02 | Incomplete option name | Target type is command; reason is command_or_option_name |
| T03 | Incomplete option value | Target type is option; reason is option_value |
| T04 | Incomplete positional argument | Target type is argument; reason is argument_value |
| T05 | No matching parameter remains | Target type is command; reason is command_fallback |

## 2. Nested command resolution

| ID | Scenario | Expected result |
|---|---|---|
| T06 | One nested subcommand | Report contains the correct command path |
| T07 | Multiple nested subcommands | Report contains the complete command path |
| T08 | Group command completion | Correct group is identified as the target |

## 3. Input normalization

| ID | Scenario | Expected result |
|---|---|---|
| T09 | Empty incomplete input | Original and normalized input are represented correctly |
| T10 | Long option with equals sign | Option name and incomplete value are resolved correctly |
| T11 | Separate equals sign | Normalized incomplete value is empty |
| T12 | Double-dash separator | Option-name interpretation follows existing Click behavior |

## 4. Compatibility and safety

| ID | Scenario | Expected result |
|---|---|---|
| T13 | Diagnostics disabled | Existing completion behavior remains unchanged |
| T14 | Custom completion implementation | Existing custom completion behavior remains compatible |
| T15 | Command callbacks | Diagnostics do not trigger command callbacks |
| T16 | Interactive prompts | Diagnostics do not trigger interactive prompts |
| T17 | Sensitive parameter values | Report does not expose parsed values unrelated to completion input |

## 5. Regression requirements

- Existing shell completion tests must pass.
- Existing option tests must pass.
- Existing context tests must pass.
- No changes to normal shell completion output.
- No changes to normal command invocation behavior.

## 6. Validation status

All cases are proposed tests, not executed tests.
The implementation and test suite must establish the expected results.
