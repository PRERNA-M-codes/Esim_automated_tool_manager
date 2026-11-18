# Design Document – Automated Tool Manager

## 1. Introduction

The aim of this project is to make checking and managing development tools easier through a single desktop application.

Tools like Python, Git, Ngspice and KiCad are commonly used in development and engineering work. Instead of checking their installation and versions separately, this application provides a GUI where users can check their status, manage paths, check dependencies and perform some installation and update operations.

## 2. Project Structure

The project is divided into three main Python files:

| File | What it does |
|---|---|
| `main.py` | Contains the GUI and handles user actions |
| `tool_manager.py` | Checks tools, versions and dependencies, and handles installation and update operations |
| `config_manager.py` | Handles reading, saving and validating the configuration file |

The application also uses `config.json` to store settings and `tool_manager.log` to record activities.

## 3. How the application works

When the application starts, `main.py` loads the configuration using `ConfigManager`.

If `config.json` is not present, a default configuration is created. If the file contains invalid JSON, the application tries to preserve the incorrect file and creates a fresh configuration.

After this, `ToolManager` uses the configuration to check the supported tools.

When a user selects an operation from the GUI, the corresponding method in `ToolManager` is called. Operations that may take longer are run in background threads so the application remains responsive.

The results are then passed back to the GUI using a queue and displayed to the user.

## 4. Tool detection and version checking

The application currently checks four tools:

- Python
- Git
- Ngspice
- KiCad

For checking whether a tool is installed, the application first looks at the custom path saved by the user. If it cannot find the executable there, it searches the system PATH.

Python is handled separately using `sys.executable`, which gives the path of the Python interpreter currently running the application.

The application runs version commands for each tool and displays the output.

It also compares the detected version with the expected version entered in the configuration.

## 5. Dependency checking

The dependency checker checks whether the required tools are available and whether their version commands execute successfully.

Python, Ngspice and KiCad are treated as required dependencies. Git is also checked by the application, but it is considered optional.

The result is shown in the Dependencies section of the GUI, where the user can identify missing or non-working tools.

## 6. Installation and updates

For installation and update operations, the application uses the following approach:

**KiCad**

KiCad installation and upgrades are handled through Windows Package Manager (Winget), using the package ID `KiCad.KiCad`.

Before starting these operations, the application asks the user for confirmation.

**Ngspice**

The application opens the official Ngspice download page. The user has to download and install it manually.

**Update checking**

The application runs the Winget update command and displays the available updates in the GUI. The update list is informational; the application does not automatically upgrade every listed application.

## 7. Configuration management

The configuration is stored in a JSON file named `config.json`.

For each tool, the file stores:

- Command name
- Expected version
- Custom executable path

Users can change the paths through the Configuration section of the GUI. These changes are saved so they are available the next time the application starts.

If a custom path is not provided, the application searches the system PATH.

## 8. Error handling and logging

Some of the situations handled by the application include:

- Missing tools
- Invalid configuration files
- Commands that fail to execute
- Commands that take too long to respond
- Errors during installation or update operations

The application records important actions and errors in `tool_manager.log`. This makes it easier to check what happened when an operation fails.

The application also asks for confirmation before running operations that can install or upgrade software on the system.

## 9. Limitations and possible improvements

There are a few things that can be improved in future versions:

- Ngspice installation is currently manual.
- The current implementation mainly targets Windows.
- Update checking depends on Winget.
- Version checking could be improved to handle different version formats more accurately.
- Automated tests could be added for individual modules and operations.

These improvements could make the application more flexible and useful across different systems.