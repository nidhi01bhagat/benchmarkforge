import click
from click.core import Argument, Command, Group, Option
from click.shell_completion import CompletionItem, ShellComplete


def test_option_value_diagnostics():
    cli = Command(
        "cli",
        params=[Option(["--environment"], type=click.Choice(["staging", "production"]))],
    )
    complete = ShellComplete(cli, {}, "cli", "_CLICK_COMPLETE")

    report = complete.get_completions_with_diagnostics(["--environment"], "sta")

    assert report.target_type == "option"
    assert report.target_name == "environment"
    assert report.resolution_reason == "option_value"
    assert report.original_incomplete == "sta"
    assert report.normalized_incomplete == "sta"
    assert [item.value for item in report.completions] == ["staging"]


def test_argument_value_diagnostics():
    cli = Command(
        "cli",
        params=[Argument(["environment"], type=click.Choice(["staging", "production"]))],
    )
    complete = ShellComplete(cli, {}, "cli", "_CLICK_COMPLETE")

    report = complete.get_completions_with_diagnostics([], "sta")

    assert report.target_type == "argument"
    assert report.target_name == "environment"
    assert report.resolution_reason == "argument_value"
    assert [item.value for item in report.completions] == ["staging"]


def test_command_or_option_name_diagnostics():
    cli = Command("cli", params=[Option(["--environment"])])
    complete = ShellComplete(cli, {}, "cli", "_CLICK_COMPLETE")

    report = complete.get_completions_with_diagnostics([], "--")

    assert report.target_type == "command"
    assert report.target_name is None
    assert report.resolution_reason == "command_or_option_name"


def test_nested_command_path_diagnostics():
    cli = Group(
        "cli",
        commands=[
            Group(
                "get",
                commands=[Group("full", commands=[Command("data")])],
            )
        ],
    )
    complete = ShellComplete(cli, {}, "cli", "_CLICK_COMPLETE")

    report = complete.get_completions_with_diagnostics(["get", "full"], "")

    assert report.command_path == ["cli", "get", "full"]
    assert report.target_type == "command"
    assert report.resolution_reason == "command_fallback"
    assert [item.value for item in report.completions] == ["data"]


def test_equals_input_normalization_and_no_args_mutation():
    cli = Command(
        "cli",
        params=[Option(["--environment"], type=click.Choice(["staging", "production"]))],
    )
    complete = ShellComplete(cli, {}, "cli", "_CLICK_COMPLETE")
    args = ["--environment"]

    report = complete.get_completions_with_diagnostics(args, "sta")

    assert report.original_incomplete == "sta"
    assert report.normalized_incomplete == "sta"
    assert args == ["--environment"]


def test_equals_sign_input_normalization():
    cli = Command(
        "cli",
        params=[Option(["--environment"], type=click.Choice(["staging", "production"]))],
    )
    complete = ShellComplete(cli, {}, "cli", "_CLICK_COMPLETE")

    report = complete.get_completions_with_diagnostics(
        ["--environment"], "--environment=sta"
    )

    assert report.target_type == "option"
    assert report.original_incomplete == "--environment=sta"
    assert report.normalized_incomplete == "sta"
    assert [item.value for item in report.completions] == ["staging"]


def test_separate_equals_sign_normalizes_to_empty():
    cli = Command(
        "cli",
        params=[Option(["--environment"], type=click.Choice(["staging", "production"]))],
    )
    complete = ShellComplete(cli, {}, "cli", "_CLICK_COMPLETE")

    report = complete.get_completions_with_diagnostics(["--environment"], "=")

    assert report.normalized_incomplete == ""
    assert [item.value for item in report.completions] == ["staging", "production"]


def test_diagnostics_do_not_invoke_callbacks_or_prompts():
    callback_called = False

    def callback():
        nonlocal callback_called
        callback_called = True

    cli = Command(
        "cli",
        callback=callback,
        params=[Option(["--environment"], prompt="Environment")],
    )
    complete = ShellComplete(cli, {}, "cli", "_CLICK_COMPLETE")

    complete.get_completions_with_diagnostics(["--environment"], "")

    assert callback_called is False


def test_existing_completion_api_still_works():
    cli = Command(
        "cli",
        params=[Option(["--environment"], type=click.Choice(["staging", "production"]))],
    )
    complete = ShellComplete(cli, {}, "cli", "_CLICK_COMPLETE")

    completions = complete.get_completions(["--environment"], "sta")

    assert [item.value for item in completions] == ["staging"]
    assert isinstance(completions[0], CompletionItem)
