# Add configurable boolean spellings to `click.BoolParamType`

The baseline is Click 8.5.1 at commit
`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`.

Add a public `click.BoolParamType` constructor that accepts an optional
`bool_states` mapping from strings to booleans. When omitted, preserve the
existing default spellings. When supplied, the mapping replaces the defaults.
Normalize state names by stripping surrounding whitespace and lowercasing them;
reject non-string keys, non-boolean values, and keys that collide after
normalization.

Use the configured states for direct conversion, option values, and environment
variable values. Keep existing boolean conversion behavior unchanged when the
mapping is omitted. Include the effective state mapping in
`BoolParamType.to_info_dict()`, and document the public API.
