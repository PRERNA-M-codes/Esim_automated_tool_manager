
"""Core tool detection, version, dependency, install, and update operations."""

import os
import re
import shutil
import subprocess
import sys
import webbrowser
from pathlib import Path


TOOL_INFO = {
    "python": {
        "label": "Python",
        "command": "python",
        "version_args": ["--version"],
        "required": True
    },
    "git": {
        "label": "Git",
        "command": "git",
        "version_args": ["--version"],
        "required": False
    },
    "ngspice": {
        "label": "Ngspice",
        "command": "ngspice",
        "version_args": ["--version"],
        "required": True
    },
    "kicad": {
        "label": "KiCad",
        "command": "kicad-cli",
        "version_args": ["version"],
        "required": True
    }
}

NGSPICE_URL = "https://ngspice.sourceforge.io/download.html"
KICAD_PACKAGE_ID = "KiCad.KiCad"


class ToolManager:

    def __init__(self, config_manager, logger):
        self.config_manager = config_manager
        self.logger = logger

    def _settings(self, name):
        return self.config_manager.load()["tools"].get(name, {})

    def _compare_versions(self, installed, expected):
        """Compare installed version with the expected version."""

        expected = str(expected or "").strip()

        if not expected or expected.lower() == "unknown":
            return "Not configured"

        if not installed:
            return "Unable to verify"

        if installed in (
            "Not detected",
            "Version unavailable",
            "Version command returned an error"
        ):
            return "Unable to verify"

        if installed.startswith("Could not run:"):
            return "Unable to verify"

        pattern = rf"(?<!\d){re.escape(expected)}(?=$|[.\-\s])"

        if re.search(pattern, installed, re.IGNORECASE):
            return "Matching"

        return "Mismatch"

    def resolve_path(self, name):
        """Find a tool using its configured path or system PATH."""

        settings = self._settings(name)

        configured = str(
            settings.get("path", "") or ""
        ).strip().strip('"')

        command = settings.get("command") or TOOL_INFO[name]["command"]

        if configured:
            candidate = Path(configured).expanduser()

            if candidate.is_file():
                return str(candidate)

            if candidate.is_dir():
                executable = (
                    command + ".exe"
                    if os.name == "nt"
                    and not command.lower().endswith(".exe")
                    else command
                )

                possible = candidate / executable

                if possible.is_file():
                    return str(possible)

        if name == "python":
            return sys.executable

        return shutil.which(command)

    def inspect_tool(self, name):
        """Detect a tool and retrieve its installed version."""

        info = TOOL_INFO[name]
        settings = self._settings(name)

        expected = str(
            settings.get("expected_version", "") or ""
        ).strip()

        path = self.resolve_path(name)

        if not path:
            return {
                "name": name,
                "label": info["label"],
                "installed": False,
                "path": "",
                "version": "Not detected",
                "expected_version": expected,
                "version_status": "Not installed"
            }

        try:
            result = subprocess.run(
                [path] + info["version_args"],
                capture_output=True,
                text=True,
                timeout=15
            )

            output = (
                (result.stdout or "").strip()
                or (result.stderr or "").strip()
            )

            if result.returncode == 0 and output:
                version = output.splitlines()[0]

            elif output:
                version = "Version command returned an error"

            else:
                version = "Version unavailable"

            version_status = self._compare_versions(
                version, expected
            )

            return {
                "name": name,
                "label": info["label"],
                "installed": True,
                "path": path,
                "version": version,
                "expected_version": expected,
                "version_status": version_status
            }

        except (OSError, subprocess.TimeoutExpired) as exc:

            return {
                "name": name,
                "label": info["label"],
                "installed": True,
                "path": path,
                "version": f"Could not run: {exc}",
                "expected_version": expected,
                "version_status": "Unable to verify"
            }

    def inspect_all(self):
        """Inspect all supported tools."""

        return [
            self.inspect_tool(name)
            for name in TOOL_INFO
        ]

    def check_dependencies(self):
        """Check whether required tools can actually execute."""

        results = []

        for name, info in TOOL_INFO.items():

            if not info["required"]:
                continue

            path = self.resolve_path(name)

            if not path:
                results.append({
                    "name": info["label"],
                    "available": False,
                    "status": "MISSING",
                    "detail": "Executable not found in configured path or PATH"
                })

                self.logger.warning(
                    "%s dependency is missing",
                    info["label"]
                )

                continue

            try:
                result = subprocess.run(
                    [path] + info["version_args"],
                    capture_output=True,
                    text=True,
                    timeout=15
                )

                output = (
                    (result.stdout or "").strip()
                    or (result.stderr or "").strip()
                )

                if result.returncode == 0:

                    version = (
                        output.splitlines()[0]
                        if output
                        else "Version unavailable"
                    )

                    results.append({
                        "name": info["label"],
                        "available": True,
                        "status": "AVAILABLE",
                        "detail": f"Working correctly. Path: {path}. Version: {version}"
                    })

                    self.logger.info(
                        "%s dependency check passed",
                        info["label"]
                    )

                else:
                    results.append({
                        "name": info["label"],
                        "available": False,
                        "status": "NOT WORKING",
                        "detail": (
                            output
                            or f"Command returned exit code {result.returncode}"
                        )
                    })

                    self.logger.warning(
                        "%s executable was found but could not run successfully",
                        info["label"]
                    )

            except subprocess.TimeoutExpired:

                results.append({
                    "name": info["label"],
                    "available": False,
                    "status": "NOT WORKING",
                    "detail": "The tool did not respond within 15 seconds."
                })

                self.logger.error(
                    "%s dependency check timed out",
                    info["label"]
                )

            except OSError as exc:

                results.append({
                    "name": info["label"],
                    "available": False,
                    "status": "NOT WORKING",
                    "detail": str(exc)
                })

                self.logger.error(
                    "%s dependency check failed: %s",
                    info["label"],
                    exc
                )

        return results

    def install_kicad(self):
        """Install KiCad through Windows Package Manager."""

        if not shutil.which("winget"):
            raise RuntimeError(
                "Windows Package Manager (winget) was not found."
            )

        command = [
            "winget",
            "install",
            "--id",
            KICAD_PACKAGE_ID,
            "--exact",
            "--source",
            "winget",
            "--disable-interactivity"
        ]

        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=1800
        )

    def open_ngspice_download(self):
        """Open the official Ngspice download page."""

        return webbrowser.open(NGSPICE_URL)

    def check_winget_updates(self):
        """Check available updates through winget without interactive prompts."""

        if not shutil.which("winget"):
            raise RuntimeError(
                "Windows Package Manager (winget) was not found."
            )

        result = subprocess.run(
            [
                "winget",
                "upgrade",
                "--source",
                "winget",
                "--disable-interactivity"
            ],
            capture_output=True,
            text=True,
            timeout=120
        )

        output = (
            (result.stdout or "")
            + "\n"
            + (result.stderr or "")
        ).strip()

        if result.returncode != 0:
            raise RuntimeError(
                output
                or f"winget exited with code {result.returncode}"
            )

        self.logger.info("Winget update check completed.")

        return (
            output
            or "Winget did not return any update information."
        )

    def upgrade_kicad(self):
        """Upgrade KiCad through Windows Package Manager."""

        if not shutil.which("winget"):
            raise RuntimeError(
                "Windows Package Manager (winget) was not found."
            )

        command = [
            "winget",
            "upgrade",
            "--id",
            KICAD_PACKAGE_ID,
            "--exact",
            "--source",
            "winget",
            "--disable-interactivity"
        ]

        return subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=1800
        )
