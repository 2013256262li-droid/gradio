from __future__ import annotations

import shlex
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Annotated

from rich.markup import escape
from typer import Argument, Option

from gradio.cli.commands.display import LivePanelDisplay
from gradio.utils import set_directory


def _get_npm(npm_install: str):
    npm_install = npm_install.strip()
    if npm_install == "npm install":
        npm = shutil.which("npm")
        if not npm:
            if sys.platform == "win32":
                npm = shutil.which("npm.cmd")
            if not npm:
                raise ValueError(
                    "By default, the install command uses npm to install "
                    "the frontend dependencies. Please install npm or pass your own install command "
                    "via the --npm-install option.\n"
                    "On Windows, make sure Node.js is installed and npm is in your PATH. "
                    "You may need to restart your terminal after installing Node.js."
                )
        npm_install = f"{npm} install"
    return npm_install


def _get_executable_path(
    executable: str,
    executable_path: str | None,
    cli_arg_name: str,
    check_3: bool = False,
) -> str:
    """Get the path to an executable, either from the provided path or from the PATH environment variable.

    The value of executable_path takes precedence in case the value in PATH is incorrect.
    This should give more control to the developer in case their environment is not set up correctly.

    If check_3 is True (and not on Windows), we append 3 to the executable name to give python3 priority over python (same for pip).

    On Windows:
    - We skip the check_3 priority because python3.exe is often a Windows Store placeholder, not a real Python installation.
    - We check for common extensions like .exe, .cmd, .bat.
    - We prefer paths that are NOT in WindowsApps directory.
    """
    if executable_path:
        if not Path(executable_path).exists() or not Path(executable_path).is_file():
            raise ValueError(
                f"The provided {executable} path ({executable_path}) does not exist or is not a file."
            )
        return executable_path

    path = None
    win_extensions = [".exe", ".cmd", ".bat", ".com"] if sys.platform == "win32" else []

    def _is_windows_store_placeholder(p: str) -> bool:
        if sys.platform != "win32":
            return False
        lower_path = p.lower()
        return "windowsapps" in lower_path or "appdata\\local\\microsoft\\windowsapps" in lower_path.replace("/", "\\")

    def _find_executable(name: str) -> str | None:
        found = shutil.which(name)
        if found and not _is_windows_store_placeholder(found):
            return found
        
        if sys.platform == "win32":
            for ext in win_extensions:
                found_ext = shutil.which(f"{name}{ext}")
                if found_ext and not _is_windows_store_placeholder(found_ext):
                    return found_ext
        
        return shutil.which(name)

    if check_3 and sys.platform != "win32":
        path = _find_executable(f"{executable}3")

    if not path:
        path = _find_executable(executable)

    if not path and check_3 and sys.platform == "win32":
        path = _find_executable(f"{executable}3")

    if not path:
        win_hint = ""
        if sys.platform == "win32":
            win_hint = (
                f"\nOn Windows, make sure {executable} is installed and in your PATH.\n"
                f"Common locations:\n"
                f"  - Python: C:\\Python3xx\\ or %LOCALAPPDATA%\\Programs\\Python\\Python3xx\\\n"
                f"  - Node.js/npm: C:\\Program Files\\nodejs\\\n"
                f"After installation, restart your terminal for PATH changes to take effect.\n"
                f"Note: Windows Store 'python3.exe' placeholder is automatically skipped."
            )
        raise ValueError(
            f"Could not find {executable}. "
            f"Please ensure it is installed and in your PATH or pass the {cli_arg_name} parameter."
            f"{win_hint}"
        )
    return path


def _install_command(
    directory: Path, live: LivePanelDisplay, npm_install: str, pip_path: str | None
):
    pip_executable_path = _get_executable_path(
        "pip", executable_path=pip_path, cli_arg_name="--pip-path", check_3=True
    )
    cmds = [pip_executable_path, "install", "-e", f"{str(directory)}[dev]"]
    live.update(
        f":construction_worker: Installing python... [grey37]({escape(' '.join(cmds))})[/]"
    )
    pipe = subprocess.run(cmds, capture_output=True, text=True, check=False)

    if pipe.returncode != 0:
        live.update(":red_square: Python installation [bold][red]failed[/][/]")
        live.update(pipe.stderr)
        raise SystemExit("Python installation failed")

    else:
        live.update(":white_check_mark: Python install succeeded!")

    live.update(
        f":construction_worker: Installing javascript... [grey37]({npm_install})[/]"
    )
    with set_directory(directory / "frontend"):
        try:
            if sys.platform == "win32":
                npm_args = shlex.split(npm_install, posix=False)
            else:
                npm_args = shlex.split(npm_install)
        except ValueError as e:
            raise ValueError(
                f"Failed to parse npm install command: {npm_install}\n"
                f"Error: {e}\n"
                "If your npm path contains spaces, make sure to quote it properly. "
                "For example: --npm-install \"C:\\Program Files\\nodejs\\npm.cmd\" install"
            ) from e
        pipe = subprocess.run(
            npm_args, capture_output=True, text=True, check=False
        )
        if pipe.returncode != 0:
            live.update(":red_square: NPM install [bold][red]failed[/][/]")
            live.update(pipe.stdout)
            live.update(pipe.stderr)
            raise SystemExit("NPM install failed")
        else:
            live.update(":white_check_mark: NPM install succeeded!")


def _install(
    directory: Annotated[
        Path, Argument(help="The directory containing the custom components.")
    ] = Path("."),
    npm_install: Annotated[
        str, Option(help="NPM install command to use. Default is 'npm install'.")
    ] = "npm install",
    pip_path: Annotated[
        str | None,
        Option(
            help="Path to pip executable. If None, will use the default path found by `which pip3`. If pip3 is not found, `which pip` will be tried. If both fail an error will be raised."
        ),
    ] = None,
):
    npm_install = _get_npm(npm_install)
    with LivePanelDisplay() as live:
        _install_command(directory, live, npm_install, pip_path)
