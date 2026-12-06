import pytest

import click


def test_custom_states_are_normalized_and_replace_defaults():
    bool_type = click.BoolParamType({"enabled": True, "disabled": False})

    assert bool_type.convert(" ENABLED ", None, None) is True
    assert bool_type.convert("Disabled", None, None) is False
    assert click.BOOL.convert("yes", None, None) is True

    with pytest.raises(
        click.BadParameter, match="Recognized values: disabled, enabled"
    ):
        bool_type.convert("yes", None, None)


def test_custom_states_are_used_for_option_environment_values(runner):
    @click.command()
    @click.option(
        "--state",
        type=click.BoolParamType({"active": True, "inactive": False}),
        envvar="APP_STATE",
    )
    def cli(state):
        return state

    result = runner.invoke(
        cli, [], env={"APP_STATE": " ACTIVE "}, standalone_mode=False
    )

    assert result.exception is None
    assert result.return_value is True


def test_custom_states_are_copied_and_reported_in_info_dict():
    states = {"on": True, "off": False}
    bool_type = click.BoolParamType(states)
    states["on"] = False

    assert bool_type.convert("on", None, None) is True
    assert bool_type.to_info_dict()["bool_states"] == {"on": True, "off": False}


@pytest.mark.parametrize(
    ("states", "exception", "message"),
    [
        (["enabled", "disabled"], TypeError, "bool_states must be a mapping"),
        ({"enabled": 1}, TypeError, "values must be bool"),
        ({" ENABLED": True, "enabled ": False}, ValueError, "duplicated"),
    ],
)
def test_custom_states_validate_mapping(states, exception, message):
    with pytest.raises(exception, match=message):
        click.BoolParamType(states)
