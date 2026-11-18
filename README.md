# Automated Tool Manager

This project is a Python-based desktop application developed for **FOSSEE eSim Internship – Task 5**.

The idea is to make it easier to check and manage tools like Python, Git, Ngspice and KiCad from one place instead of checking each one manually.

## What the application does

- Checks whether Python, Git, Ngspice and KiCad are installed.
- Shows the detected installation path and version.
- Checks whether the required tools are available.
- Allows users to save custom paths for installed tools.
- Opens the official Ngspice download page.
- Installs KiCad using Winget after asking for confirmation.
- Checks for available software updates through Winget.
- Allows users to upgrade KiCad through Winget.
- Maintains an activity log of operations.

The application also uses background threads for longer operations so that the GUI does not freeze while they are running.

## Technologies used

- Python
- Tkinter for the graphical interface
- JSON for configuration storage
- Subprocess and shutil for checking and managing external tools
- Logging for recording application activity
- Winget for KiCad installation and upgrades

No additional Python packages are currently required.

## Requirements

- Windows 10 or 11
- Python 3.10 or later
- Tkinter
- Winget (required for KiCad installation and update operations)

## How to run

1. Download or clone this repository.
2. Open the project folder in Command Prompt.
3. Run the following command:

```bash
python main.py
```

The application will create a default `config.json` file if one does not already exist.

## Configuration

The Configuration section allows users to enter custom paths for tools.

A user can select either the executable file or the folder containing it. These settings are saved in `config.json`, so they remain available when the application is opened again.

If no custom path is provided, the application searches the system PATH. Python uses the interpreter running the application.

## Installation and updates

**KiCad:** The application uses Winget to install or upgrade KiCad. The user is asked for confirmation before these operations begin.

**Ngspice:** The application opens the official Ngspice download page. The user has to download and install it manually and configure its path if required.

The update checker displays the available updates reported by Winget. It does not automatically upgrade every application on the system.

## Project structure

| File | Purpose |
|---|---|
| `main.py` | Main GUI application |
| `tool_manager.py` | Tool detection, version checking, dependencies and installation operations |
| `config_manager.py` | Loading and saving configuration |
| `config.example.json` | Example configuration file |
| `requirements.txt` | Python package requirements |
| `DESIGN.md` | Project design and architecture |

The application also creates `config.json` and `tool_manager.log` locally when needed.

## Limitations

- The current implementation is designed primarily for Windows.
- KiCad installation and upgrades depend on Winget.
- Ngspice installation is not automated.
- A tool must be available through its configured path or system PATH to be detected.
- Version checking depends on the version information returned by each tool.

## Testing

The following operations have been tested during development:

- Launching the GUI.
- Detecting installed tools.
- Checking tool versions.
- Checking dependencies.
- Saving custom paths and loading them again after restarting the application.
- Checking available Winget updates.
- Recording application activity in the log file.

Installation and upgrade operations should be tested separately because they make changes to the system.