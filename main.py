
"""Desktop interface for the FOSSEE Automated Tool Manager prototype."""

import logging
import queue
import threading
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path

from config_manager import ConfigManager
from tool_manager import ToolManager, TOOL_INFO


APP_DIR = Path(__file__).resolve().parent
CONFIG_PATH = APP_DIR / "config.json"
LOG_PATH = APP_DIR / "tool_manager.log"


logging.basicConfig(
    filename=LOG_PATH,
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    encoding="utf-8"
)

logger = logging.getLogger("ToolManager")


class ToolManagerApp:

    def __init__(self, root):
        self.root = root
        self.root.title("Automated Tool Manager | FOSSEE Prototype")
        self.root.geometry("1080x700")
        self.root.minsize(900, 600)
        self.root.configure(bg="#eef1f5")

        self.config_manager = ConfigManager(CONFIG_PATH)
        self.config = self.config_manager.load()
        self.manager = ToolManager(self.config_manager, logger)

        self.events = queue.Queue()
        self.current_page = "overview"

        self._setup_style()
        self._build_layout()

        self.refresh_tools()
        self.refresh_logs()

        self.root.after(150, self._process_events)

        logger.info("Tool Manager GUI started")

    def _setup_style(self):
        style = ttk.Style()

        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(
            "Treeview",
            rowheight=26,
            font=("Segoe UI", 9),
            background="white",
            fieldbackground="white",
            foreground="#263746"
        )

        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 9, "bold"),
            padding=(6, 5),
            background="#dce3eb",
            foreground="#20364d"
        )

        style.map(
            "Treeview",
            background=[("selected", "#d6e5f2")],
            foreground=[("selected", "#172638")]
        )

        style.configure(
            "TButton",
            font=("Segoe UI", 9),
            padding=(9, 5)
        )

        style.configure(
            "TLabel",
            font=("Segoe UI", 9),
            background="#eef1f5"
        )

        style.configure(
            "Title.TLabel",
            font=("Segoe UI", 20, "bold"),
            foreground="#182433",
            background="#eef1f5"
        )

        style.configure(
            "Sub.TLabel",
            font=("Segoe UI", 9),
            foreground="#657386",
            background="#eef1f5"
        )

        style.configure(
            "Card.TLabelframe",
            background="white",
            padding=12
        )

        style.configure(
            "Card.TLabelframe.Label",
            font=("Segoe UI", 10, "bold"),
            background="white",
            foreground="#243447"
        )

    def _build_layout(self):
        shell = tk.Frame(self.root, bg="#eef1f5")
        shell.pack(fill="both", expand=True)

        sidebar = tk.Frame(shell, bg="#172638", width=215)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="TOOL MANAGER",
            bg="#172638",
            fg="white",
            font=("Segoe UI", 15, "bold")
        ).pack(anchor="w", padx=20, pady=(28, 4))

        tk.Label(
            sidebar,
            text="FOSSEE eSim Internship Prototype",
            bg="#172638",
            fg="#aebdcd",
            font=("Segoe UI", 8)
        ).pack(anchor="w", padx=20, pady=(0, 30))

        pages = [
            ("Overview", "overview"),
            ("Tools & Versions", "tools"),
            ("Dependencies", "dependencies"),
            ("Install / Update", "install"),
            ("Configuration", "config"),
            ("Activity Logs", "logs")
        ]

        for label, page in pages:
            tk.Button(
                sidebar,
                text=label,
                anchor="w",
                relief="flat",
                bg="#24394f",
                fg="white",
                activebackground="#35516d",
                activeforeground="white",
                font=("Segoe UI", 9),
                padx=20,
                pady=10,
                command=lambda p=page: self.show_page(p)
            ).pack(fill="x", padx=12, pady=3)

        tk.Label(
            sidebar,
            text="Prototype • Windows-first",
            bg="#172638",
            fg="#8fa1b5",
            font=("Segoe UI", 8)
        ).pack(side="bottom", pady=18)

        self.content = tk.Frame(shell, bg="#eef1f5")
        self.content.pack(
            side="left",
            fill="both",
            expand=True,
            padx=28,
            pady=24
        )

        self.show_page("overview")

    def _clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def _header(self, title, subtitle):
        ttk.Label(
            self.content,
            text=title,
            style="Title.TLabel"
        ).pack(anchor="w")

        ttk.Label(
            self.content,
            text=subtitle,
            style="Sub.TLabel"
        ).pack(anchor="w", pady=(4, 16))

    def _button_row(self, parent, buttons):
        # ttk.LabelFrame does not support the normal Tkinter "bg" option.
        # Give its child button row a white background instead.
        if isinstance(parent, ttk.LabelFrame):
            row_bg = "white"
        else:
            row_bg = parent.cget("bg")

        row = tk.Frame(parent, bg=row_bg)
        row.pack(anchor="w", pady=8)

        for label, callback in buttons:
            ttk.Button(
                row,
                text=label,
                command=callback
            ).pack(side="left", padx=(0, 8))

    def show_page(self, page):
        self.current_page = page
        self._clear_content()

        if page == "overview":
            self._overview_page()

        elif page == "tools":
            self._tools_page()
            self.refresh_tools()

        elif page == "dependencies":
            self._dependencies_page()

        elif page == "install":
            self._install_page()

        elif page == "config":
            self._config_page()

        elif page == "logs":
            self._logs_page()

    def _overview_page(self):
        self._header(
            "Overview",
            "A single place to inspect and manage development tools."
        )

        cards = tk.Frame(self.content, bg="#eef1f5")
        cards.pack(fill="x")

        self.summary_vars = {}

        for key, title in [
            ("detected", "Tools detected"),
            ("missing", "Tools missing"),
            ("required", "Required dependencies")
        ]:
            card = ttk.LabelFrame(
                cards,
                text=title,
                style="Card.TLabelframe"
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=(0, 12),
                pady=4
            )

            value = tk.StringVar(value="—")
            self.summary_vars[key] = value

            tk.Label(
                card,
                textvariable=value,
                font=("Segoe UI", 22, "bold"),
                bg="white",
                fg="#20364d"
            ).pack(anchor="w", padx=4, pady=8)

        ttk.Label(
            self.content,
            text="Quick actions",
            style="Title.TLabel"
        ).pack(anchor="w", pady=(28, 8))

        self._button_row(
            self.content,
            [
                ("Refresh tool status", self.refresh_tools),
                ("Check dependencies", self.open_dependencies_and_check),
                ("View activity log", lambda: self.show_page("logs"))
            ]
        )

        note = ttk.LabelFrame(
            self.content,
            text="Prototype notes",
            style="Card.TLabelframe"
        )

        note.pack(fill="x", pady=18)

        tk.Label(
            note,
            text=(
                "• Python, Git, Ngspice and KiCad are checked using their command-line tools.\n"
                "• KiCad installation and upgrades use Windows Package Manager (winget).\n"
                "• Ngspice installation opens its official download page for manual setup.\n"
                "• Tool actions that can change the system always ask for confirmation."
            ),
            justify="left",
            bg="white",
            fg="#425466",
            font=("Segoe UI", 9),
            padx=4,
            pady=4
        ).pack(anchor="w")

    def _tools_page(self):
        self._header(
            "Tools & Versions",
            "Installed versions, expected versions and executable paths."
        )

        columns = (
            "tool",
            "status",
            "version",
            "expected",
            "comparison",
            "path"
        )

        table_frame = tk.Frame(self.content, bg="#eef1f5")
        table_frame.pack(fill="both", expand=True)

        self.tool_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=12
        )

        column_settings = [
            ("tool", "Tool", 90),
            ("status", "Status", 85),
            ("version", "Installed Version", 145),
            ("expected", "Expected", 95),
            ("comparison", "Version Check", 115),
            ("path", "Executable Path", 300)
        ]

        for col, title, width in column_settings:
            self.tool_tree.heading(col, text=title)

            self.tool_tree.column(
                col,
                width=width,
                minwidth=65,
                anchor="w",
                stretch=(col == "path")
            )

        self.tool_tree.tag_configure(
            "matching",
            foreground="#247346"
        )

        self.tool_tree.tag_configure(
            "mismatch",
            foreground="#c0392b"
        )

        self.tool_tree.tag_configure(
            "unverified",
            foreground="#9a6700"
        )

        self.tool_tree.tag_configure(
            "missing",
            foreground="#c0392b"
        )

        self.tool_tree.tag_configure(
            "normal",
            foreground="#263746"
        )

        scrollbar_y = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tool_tree.yview
        )

        scrollbar_x = ttk.Scrollbar(
            table_frame,
            orient="horizontal",
            command=self.tool_tree.xview
        )

        self.tool_tree.configure(
            yscrollcommand=scrollbar_y.set,
            xscrollcommand=scrollbar_x.set
        )

        self.tool_tree.grid(row=0, column=0, sticky="nsew")
        scrollbar_y.grid(row=0, column=1, sticky="ns")
        scrollbar_x.grid(row=1, column=0, sticky="ew")

        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self._button_row(
            self.content,
            [("Refresh", self.refresh_tools)]
        )

    def _dependencies_page(self):
        self._header(
            "Dependency Checker",
            "Check required tools before using related workflows."
        )

        self.dep_text = tk.Text(
            self.content,
            height=18,
            wrap="word",
            font=("Consolas", 9),
            bg="white",
            fg="#263746",
            relief="flat",
            padx=14,
            pady=14
        )

        self.dep_text.pack(fill="both", expand=True)

        self._button_row(
            self.content,
            [("Run dependency check", self.run_dependency_check)]
        )

    def open_dependencies_and_check(self):
        """Open the dependency page before displaying the check results."""
        self.show_page("dependencies")

        # Wait briefly so the dependency text area exists before running.
        self.root.after(150, self.run_dependency_check)

    def _install_page(self):
        self._header(
            "Install / Update",
            "Choose a supported tool action. Review prompts before proceeding."
        )

        panel = ttk.LabelFrame(
            self.content,
            text="KiCad and Ngspice installation",
            style="Card.TLabelframe"
        )

        panel.pack(fill="x", pady=(0, 16))

        ttk.Label(
            panel,
            text=(
                "KiCad can be installed through Windows Package Manager (winget).\n"
                "Ngspice installation is currently manual through its official download page."
            ),
            wraplength=700,
            justify="left"
        ).pack(anchor="w", pady=(0, 10))

        self._button_row(
            panel,
            [
                ("Install KiCad", self.confirm_install_kicad),
                ("Ngspice download page", self.open_ngspice)
            ]
        )

        updates = ttk.LabelFrame(
            self.content,
            text="Update management",
            style="Card.TLabelframe"
        )

        updates.pack(fill="x", pady=(0, 12))

        ttk.Label(
            updates,
            text=(
                "Check available updates using Winget, or request an upgrade "
                "for KiCad."
            ),
            wraplength=700
        ).pack(anchor="w", pady=(0, 6))

        self._button_row(
            updates,
            [
                ("Check available updates", self.check_updates),
                ("Upgrade KiCad", self.confirm_upgrade_kicad)
            ]
        )

        output_panel = ttk.LabelFrame(
            self.content,
            text="Action output",
            style="Card.TLabelframe"
        )

        output_panel.pack(fill="both", expand=True)

        output_frame = tk.Frame(output_panel, bg="white")
        output_frame.pack(fill="both", expand=True)

        self.update_output = tk.Text(
            output_frame,
            height=9,
            wrap="word",
            font=("Consolas", 9),
            bg="white",
            fg="#263746",
            relief="flat",
            padx=10,
            pady=10
        )

        output_scroll = ttk.Scrollbar(
            output_frame,
            orient="vertical",
            command=self.update_output.yview
        )

        self.update_output.configure(
            yscrollcommand=output_scroll.set
        )

        self.update_output.pack(
            side="left",
            fill="both",
            expand=True
        )

        output_scroll.pack(side="right", fill="y")

        self.update_output.insert(
            "end",
            "Installation and update results will appear here.\n"
        )

    def _config_page(self):
        self._header(
            "Configuration",
            "Set a custom executable path or installation folder for each tool."
        )

        self.config_vars = {}

        panel = ttk.LabelFrame(
            self.content,
            text="Tool paths",
            style="Card.TLabelframe"
        )

        panel.pack(fill="x")

        for name, info in TOOL_INFO.items():
            row = tk.Frame(panel, bg="white")
            row.pack(fill="x", pady=7)

            tk.Label(
                row,
                text=info["label"],
                width=14,
                anchor="w",
                bg="white",
                fg="#263746",
                font=("Segoe UI", 9, "bold")
            ).pack(side="left")

            var = tk.StringVar(
                value=self.config["tools"].get(name, {}).get("path", "")
            )

            self.config_vars[name] = var

            entry = ttk.Entry(row, textvariable=var)
            entry.pack(side="left", fill="x", expand=True, padx=8)

            ttk.Button(
                row,
                text="Browse",
                command=lambda v=var: self.browse_path(v)
            ).pack(side="left")

        self._button_row(
            panel,
            [
                ("Save configuration", self.save_configuration),
                ("Reset custom paths", self.reset_paths)
            ]
        )

        ttk.Label(
            self.content,
            text=f"Configuration file: {CONFIG_PATH}",
            style="Sub.TLabel"
        ).pack(anchor="w", pady=12)

    def _logs_page(self):
        self._header(
            "Activity Logs",
            "Recorded checks, configuration changes and installation actions."
        )

        self.log_text = tk.Text(
            self.content,
            wrap="word",
            font=("Consolas", 9),
            bg="white",
            fg="#263746",
            relief="flat",
            padx=12,
            pady=12
        )

        self.log_text.pack(fill="both", expand=True)

        self._button_row(
            self.content,
            [("Refresh logs", self.refresh_logs)]
        )

        self.refresh_logs()

    def _run_background(self, label, function, on_success=None):
        def worker():
            try:
                result = function()
                self.events.put(("success", label, result, on_success))

            except Exception as exc:
                self.events.put(("error", label, str(exc), None))

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

        logger.info("%s started", label)

    def _process_events(self):
        try:
            while True:
                kind, label, result, callback = self.events.get_nowait()

                if kind == "success":
                    logger.info("%s completed", label)

                    if callback:
                        callback(result)

                    else:
                        messagebox.showinfo(
                            label,
                            str(result) if result is not None else "Completed."
                        )

                else:
                    logger.error("%s failed: %s", label, result)
                    messagebox.showerror(label, result)

                self.refresh_logs()

        except queue.Empty:
            pass

        self.root.after(150, self._process_events)

    def refresh_tools(self):

        def work():
            return self.manager.inspect_all()

        def done(results):
            if (
                hasattr(self, "tool_tree")
                and self.tool_tree.winfo_exists()
            ):
                for item in self.tool_tree.get_children():
                    self.tool_tree.delete(item)

                for item in results:
                    status = (
                        "Detected"
                        if item["installed"]
                        else "Missing"
                    )

                    expected = item.get("expected_version", "")
                    comparison = item.get(
                        "version_status",
                        "Not available"
                    )

                    if comparison == "Matching":
                        tag = "matching"

                    elif comparison == "Mismatch":
                        tag = "mismatch"

                    elif comparison in (
                        "Unable to verify",
                        "Not configured"
                    ):
                        tag = "unverified"

                    elif comparison == "Not installed":
                        tag = "missing"

                    else:
                        tag = "normal"

                    self.tool_tree.insert(
                        "",
                        "end",
                        values=(
                            item["label"],
                            status,
                            item["version"],
                            expected or "—",
                            comparison,
                            item["path"] or "—"
                        ),
                        tags=(tag,)
                    )

            detected = sum(
                1 for item in results if item["installed"]
            )

            if hasattr(self, "summary_vars"):
                self.summary_vars["detected"].set(str(detected))

                self.summary_vars["missing"].set(
                    str(len(results) - detected)
                )

                self.summary_vars["required"].set(
                    str(
                        sum(
                            1 for x in TOOL_INFO.values()
                            if x["required"]
                        )
                    )
                )

        self._run_background(
            "Tool status refresh",
            work,
            done
        )

    def run_dependency_check(self):

        def work():
            return self.manager.check_dependencies()

        def done(results):
            if (
                hasattr(self, "dep_text")
                and self.dep_text.winfo_exists()
            ):
                self.dep_text.delete("1.0", "end")

                for item in results:
                    status = (
                        "AVAILABLE"
                        if item["available"]
                        else item.get("status", "MISSING")
                    )

                    self.dep_text.insert(
                        "end",
                        f"{item['name']}: {status}\n"
                        f"{item['detail']}\n\n"
                    )

                missing = [
                    x["name"]
                    for x in results
                    if not x["available"]
                ]

                summary = (
                    "All required dependencies are available."
                    if not missing
                    else "Missing: " + ", ".join(missing)
                )

                self.dep_text.insert(
                    "end",
                    "Summary: " + summary
                )

        self._run_background(
            "Dependency check",
            work,
            done
        )

    def browse_path(self, variable):
        selected = filedialog.askopenfilename(
            title="Select tool executable"
        )

        if not selected:
            selected = filedialog.askdirectory(
                title="Or select installation folder"
            )

        if selected:
            variable.set(selected)

    def save_configuration(self):
        self.config = self.config_manager.load()

        for name, variable in self.config_vars.items():
            self.config["tools"][name]["path"] = variable.get().strip()

        try:
            self.config_manager.save(self.config)

            logger.info("Configuration saved from GUI")

            messagebox.showinfo(
                "Configuration",
                "Settings saved successfully."
            )

            self.refresh_tools()

        except OSError as exc:
            messagebox.showerror(
                "Configuration error",
                str(exc)
            )

    def reset_paths(self):
        for variable in self.config_vars.values():
            variable.set("")

        self.save_configuration()

    def confirm_install_kicad(self):
        if messagebox.askyesno(
            "Install KiCad",
            "This will run winget to install KiCad. Continue?"
        ):
            self._run_background(
                "KiCad installation",
                self.manager.install_kicad,
                lambda result: self._show_process_result(
                    "KiCad installation",
                    result
                )
            )

    def open_ngspice(self):
        try:
            opened = self.manager.open_ngspice_download()

            if opened:
                logger.info("Ngspice download page opened")

                messagebox.showinfo(
                    "Ngspice",
                    "Opened the official Ngspice download page."
                )

            else:
                messagebox.showwarning(
                    "Ngspice",
                    "The browser could not be opened automatically."
                )

        except Exception as exc:
            messagebox.showerror("Ngspice", str(exc))

    def check_updates(self):

        def done(result):
            if (
                hasattr(self, "update_output")
                and self.update_output.winfo_exists()
            ):
                self.update_output.delete("1.0", "end")
                self.update_output.insert(
                    "end",
                    str(result).strip()
                )

            messagebox.showinfo(
                "Update check",
                "Winget update list received. Review the results in the window."
            )

        self._run_background(
            "Winget update check",
            self.manager.check_winget_updates,
            done
        )

    def confirm_upgrade_kicad(self):
        if messagebox.askyesno(
            "Upgrade KiCad",
            "This will run winget upgrade for KiCad. Continue?"
        ):
            self._run_background(
                "KiCad upgrade",
                self.manager.upgrade_kicad,
                lambda result: self._show_process_result(
                    "KiCad upgrade",
                    result
                )
            )

    def _show_process_result(self, title, result):
        output = (
            (getattr(result, "stdout", "") or "")
            + "\n"
            + (getattr(result, "stderr", "") or "")
        )

        code = getattr(result, "returncode", -1)

        if (
            hasattr(self, "update_output")
            and self.update_output.winfo_exists()
        ):
            self.update_output.delete("1.0", "end")

            self.update_output.insert(
                "end",
                output.strip() or f"Process exit code: {code}"
            )

        if code == 0:
            messagebox.showinfo(
                title,
                "Command completed successfully."
            )

            self.refresh_tools()

        else:
            messagebox.showwarning(
                title,
                f"Command returned exit code {code}. Review the output."
            )

    def refresh_logs(self):
        if (
            not hasattr(self, "log_text")
            or not self.log_text.winfo_exists()
        ):
            return

        self.log_text.delete("1.0", "end")

        try:
            if LOG_PATH.exists():
                self.log_text.insert(
                    "end",
                    LOG_PATH.read_text(encoding="utf-8")
                )

            else:
                self.log_text.insert(
                    "end",
                    "No activity recorded yet."
                )

        except OSError as exc:
            self.log_text.insert(
                "end",
                f"Could not read log: {exc}"
            )


def main():
    root = tk.Tk()
    ToolManagerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
