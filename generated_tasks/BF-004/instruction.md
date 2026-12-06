# Add built-in command aliases to Click groups

Implement declarative aliases for commands registered on a Click `Group`.
The baseline is Click 8.5.1 at commit
`cf19179e8e2fd54c601378cec9e0d21bb12b6fb1`.

Support both `@group.command(aliases=[...])` and
`@group.group(aliases=[...])`, as well as direct registration with
`group.add_command(command, aliases=[...])`.

An alias must invoke the same command object as its canonical command.
Usage/help paths and the group help listing must retain canonical command
names; aliases must not appear as duplicate help entries. Nested groups
must preserve canonical paths at every level. Shell completion must
suggest registered aliases as well as canonical names.

Reject alias collisions with canonical command names, collisions between
different commands' aliases, duplicate aliases on one command, and an
alias equal to its own canonical name. Raise a clear `ValueError` during
registration. Re-registering a command under the same canonical name
replaces its old aliases.

Preserve normal behavior for groups without aliases, custom
`get_command()` and `list_commands()` implementations, command resolution,
and chain-mode groups. Canonical command names must be passed into the
child context even when the user invoked an alias.