# Add composable parameter validation reports to Click

Implement an opt-in API for collecting parameter type-conversion errors
without changing normal Click invocation behavior. The baseline is Click
8.5.1 at commit `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`.

Add `Command.validate_parameters(ctx, values)`, where `values` maps parameter
names to explicit raw values. Return a public immutable
`ParameterValidationReport` with a `valid` property and an `issues` tuple.
Each `ParameterValidationIssue` must identify the parameter name, invalid raw
value, conversion message, and zero-based `value_path`. Repeated values use
the occurrence index; `nargs` values use the value index; repeated `nargs`
values use both indices in that order. Composite parameter types may report
the raw composite value as one issue.

Collect all conversion failures across supplied parameters, repeated
occurrences, and `nargs` elements. Ignore omitted values and `UNSET`; do not
read defaults or environment variables. Report collection must not invoke
parameter callbacks or prompts, modify `ctx.params`, or expose successfully
converted values. Existing invocation must continue to raise its normal
exception on the first invalid value.

Keep conversion semantics compatible with existing custom `Parameter`
subclasses, and let unexpected conversion exceptions propagate rather than
silently treating them as validation issues.
