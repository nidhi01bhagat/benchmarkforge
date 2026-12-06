import click
from click.core import Command, Group
from click.shell_completion import ShellComplete


def test_command_alias_invokes_command_with_canonical_context(runner):
    cli = Group("cli")

    @cli.command(aliases=["pu"])
    @click.pass_context
    def push(ctx):
        click.echo(ctx.command_path)

    result = runner.invoke(cli, ["pu"])

    assert result.exit_code == 0
    assert result.output == "cli push\n"
    assert push.name == "push"


def test_alias_help_uses_canonical_name_and_only_lists_canonical_command(runner):
    cli = Group("cli")

    @cli.command(aliases=["pu"])
    def push():
        """Push a change."""

    result = runner.invoke(cli, ["pu", "--help"])
    help_output = runner.invoke(cli, ["--help"]).output

    assert result.exit_code == 0
    assert result.output.startswith("Usage: cli push [OPTIONS]")
    assert "push  Push a change." in help_output
    assert all(not line.lstrip().startswith("pu ") for line in help_output.splitlines())


def test_nested_group_aliases_keep_canonical_usage_path(runner):
    cli = Group("cli")

    @cli.group(aliases=["g"])
    def get():
        pass

    @get.group(aliases=["f"])
    def full():
        pass

    @full.command(aliases=["d"])
    def data():
        pass

    result = runner.invoke(cli, ["g", "f", "d", "--help"])

    assert result.exit_code == 0
    assert result.output.startswith("Usage: cli get full data [OPTIONS]")


def test_add_command_accepts_aliases():
    cli = Group("cli")
    command = Command("push")
    cli.add_command(command, aliases=["pu"])

    assert cli.get_command(click.Context(cli), "pu") is command
    assert cli.get_command(click.Context(cli), "push") is command


def test_aliases_are_suggested_by_shell_completion():
    cli = Group("cli")
    cli.add_command(Command("push"), aliases=["pu"])
    complete = ShellComplete(cli, {}, "cli", "_CLICK_COMPLETE")

    assert [item.value for item in complete.get_completions([], "p")] == [
        "push",
        "pu",
    ]


def test_alias_collision_with_existing_alias_has_clear_error():
    cli = Group("cli")
    cli.add_command(Command("first"), aliases=["shared"])

    try:
        cli.add_command(Command("second"), aliases=["shared"])
    except ValueError as error:
        assert str(error) == (
            "Command alias 'shared' is already registered for command 'first'."
        )
    else:
        raise AssertionError("Expected duplicate alias registration to fail.")


def test_alias_collision_with_canonical_name_has_clear_error():
    cli = Group("cli")
    cli.add_command(Command("first"), aliases=["second"])

    try:
        cli.add_command(Command("second"))
    except ValueError as error:
        assert str(error) == (
            "Command name 'second' conflicts with an alias for command 'first'."
        )
    else:
        raise AssertionError("Expected canonical name collision to fail.")


def test_alias_cannot_equal_its_canonical_name():
    cli = Group("cli")

    try:
        cli.add_command(Command("first"), aliases=["first"])
    except ValueError as error:
        assert str(error) == (
            "Command alias 'first' conflicts with its canonical name."
        )
    else:
        raise AssertionError("Expected self-alias registration to fail.")


def test_replacing_command_replaces_its_aliases():
    cli = Group("cli")
    cli.add_command(Command("push"), aliases=["old"])
    replacement = Command("push")
    cli.add_command(replacement, aliases=["new"])

    assert cli.get_command(click.Context(cli), "old") is None
    assert cli.get_command(click.Context(cli), "new") is replacement


def test_aliases_work_in_chain_mode(runner):
    cli = Group("cli", chain=True)

    @cli.command(aliases=["a"])
    def first():
        return "first"

    @cli.command(aliases=["b"])
    def second():
        return "second"

    @cli.result_callback()
    def process(results):
        click.echo(",".join(results))

    result = runner.invoke(cli, ["a", "b"])

    assert result.exit_code == 0
    assert result.output == "first,second\n"


def test_custom_group_lookup_and_listing_are_preserved(runner):
    class CustomGroup(Group):
        def get_command(self, ctx, cmd_name):
            if cmd_name == "dynamic":
                return dynamic

            return super().get_command(ctx, cmd_name)

        def list_commands(self, ctx):
            return list(reversed(super().list_commands(ctx)))

    cli = CustomGroup("cli")

    @cli.command(aliases=["p"])
    def push():
        click.echo("push")

    dynamic = Command("dynamic", callback=lambda: click.echo("dynamic"))

    cli.add_command(dynamic)

    assert cli.list_commands(click.Context(cli)) == ["push", "dynamic"]
    assert runner.invoke(cli, ["p"]).output == "push\n"
    assert runner.invoke(cli, ["dynamic"]).output == "dynamic\n"
