# Machine-readable CLI schema export

Repository: click 8.5.1
Baseline commit: `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`

## Candidate proposal

Extend Click's existing metadata representation with a versioned, serializable CLI schema suitable for external tools.

## Evidence references

Source:
- `src/click/core.py:Context.to_info_dict`
- `src/click/core.py:Command.to_info_dict`
- `src/click/types.py:ParamType.to_info_dict`
- `src/click/types.py:Choice.to_info_dict`

Tests:
- `tests/test_info_dict.py`
- `tests/test_options.py`
- `tests/test_commands.py`

## Manual review and implementation required

This scaffold is not an approved feature specification. A reviewer must
confirm novelty, define observable behavior and acceptance criteria, add
feature tests, implement the feature, and create `solution/reference.patch`.
No reference patch or feature tests were generated automatically.
