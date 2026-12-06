import os
import pathlib

import click
import pytest
from click.testing import CliRunner


def test_path_expands_before_resolution_and_preserves_path_type(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", os.fspath(tmp_path))
    monkeypatch.setenv("USERPROFILE", os.fspath(tmp_path))
    target = tmp_path / "input.txt"
    target.touch()
    path_type = click.Path(
        exists=True, expand_user=True, resolve_path=True, path_type=pathlib.Path
    )

    assert path_type.convert("~/input.txt", None, None) == target.resolve()


def test_path_expands_home_from_environment_variable(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", os.fspath(tmp_path))
    monkeypatch.setenv("USERPROFILE", os.fspath(tmp_path))
    target = tmp_path / "input.txt"
    target.touch()
    command = click.Command(
        "cli",
        params=[
            click.Option(
                ["--path"],
                type=click.Path(exists=True, expand_user=True),
                envvar="CONFIG_PATH",
            )
        ],
        callback=lambda path: path,
    )

    result = CliRunner().invoke(
        command, [], env={"CONFIG_PATH": "~/input.txt"}, standalone_mode=False
    )

    assert result.exception is None
    assert result.return_value == os.fspath(target)


def test_path_error_keeps_original_input(tmp_path, monkeypatch):
    monkeypatch.setenv("HOME", os.fspath(tmp_path))
    monkeypatch.setenv("USERPROFILE", os.fspath(tmp_path))

    with pytest.raises(click.BadParameter, match=r"'~/missing\.txt' does not exist"):
        click.Path(exists=True, expand_user=True).convert("~/missing.txt", None, None)


def test_path_expansion_is_opt_in_and_does_not_expand_dash():
    assert click.Path().convert("~/input.txt", None, None) == "~/input.txt"
    assert click.Path(allow_dash=True, expand_user=True).convert("-", None, None) == "-"


def test_path_info_dict_reports_expansion_setting():
    assert click.Path().to_info_dict()["expand_user"] is False
    assert click.Path(expand_user=True).to_info_dict()["expand_user"] is True
