import click
from click._utils import UNSET
from click.testing import CliRunner


def test_validate_parameters_collects_errors_without_changing_context():
    command = click.Command(
        "cli",
        params=[
            click.Option(["--count"], type=int),
            click.Option(["--limit"], type=int),
        ],
    )
    ctx = click.Context(command)
    ctx.params = {"existing": "unchanged"}

    report = command.validate_parameters(
        ctx, {"count": "invalid-count", "limit": "invalid-limit"}
    )

    assert not report.valid
    assert [(issue.parameter, issue.value) for issue in report.issues] == [
        ("count", "invalid-count"),
        ("limit", "invalid-limit"),
    ]
    assert all("not a valid integer" in issue.message for issue in report.issues)
    assert ctx.params == {"existing": "unchanged"}


def test_validate_parameters_collects_repeated_and_nargs_errors():
    command = click.Command(
        "cli",
        params=[
            click.Option(["--item"], type=int, multiple=True),
            click.Option(["--point"], type=int, nargs=3),
        ],
    )
    ctx = click.Context(command)

    report = command.validate_parameters(
        ctx,
        {
            "item": ("1", "bad-item", "also-bad"),
            "point": ("bad-x", "2", "bad-z"),
        },
    )

    assert [
        (issue.parameter, issue.value, issue.value_path) for issue in report.issues
    ] == [
        ("item", "bad-item", (1,)),
        ("item", "also-bad", (2,)),
        ("point", "bad-x", (0,)),
        ("point", "bad-z", (2,)),
    ]


def test_validate_parameters_never_calls_callback_or_prompt(monkeypatch):
    callback_calls = []
    prompt_calls = []

    def callback(ctx, param, value):
        callback_calls.append(value)
        return value

    def prompt_for_value(self, ctx):
        prompt_calls.append(self.name)
        raise AssertionError("prompt should not run during report collection")

    option = click.Option(
        ["--secret"], type=int, prompt=True, callback=callback, default="invalid"
    )
    command = click.Command("cli", params=[option])
    ctx = click.Context(command)
    monkeypatch.setattr(click.Option, "prompt_for_value", prompt_for_value)

    report = command.validate_parameters(ctx, {"secret": "3"})

    assert report.valid
    assert callback_calls == []
    assert prompt_calls == []
    assert ctx.params == {}


def test_validate_parameters_ignores_omitted_values_and_unset():
    command = click.Command(
        "cli",
        params=[
            click.Option(["--value"], type=int, default="not-an-int"),
            click.Option(["--other"], type=int),
        ],
    )
    ctx = click.Context(command)

    report = command.validate_parameters(ctx, {"other": UNSET})

    assert report.valid
    assert report.issues == ()
    assert ctx.params == {}


def test_validate_parameters_reports_invalid_nargs_arity():
    command = click.Command(
        "cli", params=[click.Option(["--point"], type=int, nargs=2)]
    )
    ctx = click.Context(command)

    report = command.validate_parameters(ctx, {"point": ("1",)})

    assert len(report.issues) == 1
    issue = report.issues[0]
    assert issue.parameter == "point"
    assert issue.value == ("1",)
    assert "Takes 2 values but 1 was given" in issue.message


def test_normal_invocation_still_raises_for_invalid_parameter():
    @click.command()
    @click.option("--count", type=int)
    def cli(count):
        click.echo(count)

    result = CliRunner().invoke(cli, ["--count", "invalid"])

    assert result.exit_code == 2
    assert "not a valid integer" in result.output
