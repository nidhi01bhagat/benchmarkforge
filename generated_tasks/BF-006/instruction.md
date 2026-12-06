# Add opt-in home-directory expansion to Click paths

Implement a new `expand_user` option for `click.Path`. The baseline is Click
8.5.1 at commit `cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`.

`click.Path(expand_user=True)` must expand a leading `~` using Python's
`os.path.expanduser` behavior before applying `resolve_path` and filesystem
checks. Keep expansion disabled by default so existing path conversion is
unchanged. Recognize `allow_dash=True` before expansion so `-` remains the
standard-stream sentinel. Preserve the original input in conversion errors,
and retain `path_type` coercion for the converted path.

Expose the option in `Path.to_info_dict()` as `expand_user`, including `False`
for the default. Add documentation and tests for enabled and default behavior,
environment-variable values, resolved paths, error messages, dash handling,
and the info dictionary.
