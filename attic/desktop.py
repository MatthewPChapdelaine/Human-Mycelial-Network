"""Archived Tk desktop interface retained for reference."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from mycelial_network.scenario import (
    ScenarioError, demo_scenario, load_scenario, run_scenario,
)


class DesktopApplication:
    """Tk-based scenario runner; does not access devices or remote services."""

    def __init__(
        self,
        root: Any,
        tk: Any,
        ttk: Any,
        filedialog: Any,
        messagebox: Any,
    ) -> None:
        self.root = root
        self.tk = tk
        self.ttk = ttk
        self.filedialog = filedialog
        self.messagebox = messagebox
        self.last_report: dict[str, Any] | None = None
        self.scenario_path = tk.StringVar(master=root, value="")
        self.status = tk.StringVar(master=root, value="Open a scenario or run the demo.")

        root.title("Mycelial Network Simulator")
        root.minsize(720, 480)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        container = ttk.Frame(root, padding=16)
        container.grid(row=0, column=0, sticky="nsew")
        container.columnconfigure(0, weight=1)

        ttk.Label(
            container,
            text="Mycelial Network Simulator",
            font=("TkDefaultFont", 16, "bold"),
        ).grid(row=0, column=0, sticky="w", pady=(0, 12))

        selected = ttk.Frame(container)
        selected.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        selected.columnconfigure(1, weight=1)
        ttk.Label(selected, text="Scenario:").grid(row=0, column=0, padx=(0, 8))
        ttk.Entry(
            selected, textvariable=self.scenario_path, state="readonly"
        ).grid(row=0, column=1, sticky="ew")
        ttk.Button(selected, text="Open…", command=self.open_scenario).grid(
            row=0, column=2, padx=(8, 0)
        )

        actions = ttk.Frame(container)
        actions.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        ttk.Button(actions, text="Validate", command=self.validate_selected).pack(
            side="left", padx=(0, 6)
        )
        ttk.Button(actions, text="Run scenario", command=self.run_selected).pack(
            side="left", padx=6
        )
        ttk.Button(actions, text="Run demo", command=self.run_demo).pack(
            side="left", padx=6
        )
        ttk.Button(actions, text="Save report…", command=self.save_report).pack(
            side="right"
        )

        report_frame = ttk.Frame(container)
        report_frame.grid(row=3, column=0, sticky="nsew")
        container.rowconfigure(3, weight=1)
        report_frame.columnconfigure(0, weight=1)
        report_frame.rowconfigure(0, weight=1)
        self.report_text = tk.Text(
            report_frame,
            wrap="none",
            height=20,
            width=80,
            state="disabled",
            undo=False,
        )
        vertical = ttk.Scrollbar(
            report_frame, orient="vertical", command=self.report_text.yview
        )
        horizontal = ttk.Scrollbar(
            report_frame, orient="horizontal", command=self.report_text.xview
        )
        self.report_text.configure(
            yscrollcommand=vertical.set,
            xscrollcommand=horizontal.set,
        )
        self.report_text.grid(row=0, column=0, sticky="nsew")
        vertical.grid(row=0, column=1, sticky="ns")
        horizontal.grid(row=1, column=0, sticky="ew")

        ttk.Label(container, textvariable=self.status).grid(
            row=4, column=0, sticky="w", pady=(8, 0)
        )
        self._show_report({
            "message": "Choose a version 3 scenario JSON file, or run the built-in demo."
        })

    def open_scenario(self) -> None:
        selected = self.filedialog.askopenfilename(
            parent=self.root,
            title="Open scenario",
            filetypes=(("JSON scenarios", "*.json"), ("All files", "*")),
        )
        if selected:
            self.scenario_path.set(selected)
            self.last_report = None
            self._show_report({"message": "No simulation report yet."})
            self.status.set("Scenario selected. Validate it or run the simulation.")

    def validate_selected(self) -> None:
        path = self._selected_path()
        if path is None:
            return
        try:
            scenario = load_scenario(path)
        except (OSError, ScenarioError) as error:
            self._show_error(error)
            return
        self.status.set(
            f"Valid scenario (schema version {scenario['version']}): {path}"
        )

    def run_selected(self) -> None:
        path = self._selected_path()
        if path is None:
            return
        try:
            report = run_scenario(load_scenario(path))
        except (OSError, ScenarioError) as error:
            self._show_error(error)
            return
        self.scenario_path.set(str(path))
        self._display_result(report)

    def run_demo(self) -> None:
        self.scenario_path.set("Built-in sample (simulated)")
        self._display_result(run_scenario(demo_scenario()))

    def save_report(self) -> None:
        if self.last_report is None:
            self.status.set("Run a scenario before saving a report.")
            return
        destination = self.filedialog.asksaveasfilename(
            parent=self.root,
            title="Save simulation report",
            defaultextension=".json",
            filetypes=(("JSON report", "*.json"), ("All files", "*")),
        )
        if not destination:
            return
        try:
            Path(destination).write_text(
                json.dumps(self.last_report, indent=2, sort_keys=True, allow_nan=False)
                + "\n",
                encoding="utf-8",
            )
        except OSError as error:
            self._show_error(error)
            return
        self.status.set(f"Report saved: {destination}")

    def _selected_path(self) -> Path | None:
        selected = self.scenario_path.get()
        if not selected or selected == "Built-in sample (simulated)":
            self.status.set("Open a scenario file first, or run the built-in demo.")
            return None
        return Path(selected)

    def _display_result(self, report: dict[str, Any]) -> None:
        self.last_report = report
        self._show_report(report)
        network = report["network"]
        self.status.set(
            f"Simulation complete: {network['node_count']} nodes, "
            f"{network['active_edge_count']} active links, "
            f"{network['component_count']} connected components."
        )

    def _show_report(self, report: dict[str, Any]) -> None:
        rendered = json.dumps(report, indent=2, sort_keys=True, allow_nan=False)
        self.report_text.configure(state="normal")
        self.report_text.delete("1.0", "end")
        self.report_text.insert("1.0", rendered)
        self.report_text.configure(state="disabled")

    def _show_error(self, error: Exception) -> None:
        self.status.set(f"Operation failed: {error}")
        self.messagebox.showerror(
            "Mycelial Network Simulator", str(error), parent=self.root
        )


def main() -> int:
    """Start the GUI, returning a useful error when Tk or a display is absent."""
    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox, ttk
    except ImportError:
        print(
            "Desktop mode requires the Python Tk package. Install your "
            "distribution's Tkinter package, then retry.",
            file=sys.stderr,
        )
        return 2

    try:
        root = tk.Tk()
    except tk.TclError as error:
        print(
            f"Cannot open the desktop window: {error}. Start this command "
            "inside a graphical desktop session.",
            file=sys.stderr,
        )
        return 2

    DesktopApplication(root, tk, ttk, filedialog, messagebox)
    root.mainloop()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
