import click
import pytest
from click.testing import CliRunner

from audiofudge.cli import cli


def get_all_commands(group, prefix=""):
    """Recursively extract all commands from a click Group."""
    cmds = []
    for name, cmd in group.commands.items():
        full_name = f"{prefix}{name}"
        if isinstance(cmd, click.Group):
            cmds.extend(get_all_commands(cmd, prefix=f"{full_name} "))
        else:
            cmds.append((full_name, cmd))
    return cmds


ALL_CLI_COMMANDS = get_all_commands(cli)


@pytest.mark.parametrize(
    "cmd_name, cmd_obj",
    ALL_CLI_COMMANDS,
    ids=[x[0].replace(" ", "-") for x in ALL_CLI_COMMANDS],
)
def test_cli_smoke(cmd_name, cmd_obj, mocker, tmp_path):
    """
    Test that every CLI command parses its arguments correctly and calls _run_dsp.
    We mock _run_dsp so no actual DSP processing or file I/O occurs.
    """
    runner = CliRunner()

    # Mock the imported dsp and cdp modules in audiofudge.cli so no actual DSP runs
    mocker.patch("audiofudge.cli.dsp")
    mocker.patch("audiofudge.cli.cdp")
    mocker.patch("audiofudge.cli._run_dsp")

    # Click arguments like `click.Path(exists=True)` will validate that the file exists.
    # So we must create dummy files for every argument the command expects.
    args = []

    # Some commands (like 'cdp texture') might not have 'input_path' but still have args.
    # We create a generic dummy file.
    for p in cmd_obj.params:
        if isinstance(p, click.Argument) or getattr(p, "required", False):
            # Create a dummy file in tmp_path
            dummy_file = tmp_path / f"dummy_{p.name}.wav"
            dummy_file.touch()
            args.append(str(dummy_file))

    # Subcommands are passed as a list of strings
    invoke_args = cmd_name.split() + args

    result = runner.invoke(cli, invoke_args)

    # If the command failed, print its output for debugging
    if result.exit_code != 0:
        pytest.fail(
            f"CLI command '{cmd_name}' failed with exit code {result.exit_code}. Output:\n{result.output}\nException:\n{result.exception}"
        )
