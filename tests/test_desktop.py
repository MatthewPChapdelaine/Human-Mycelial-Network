import io
import sys
import types
import unittest
from contextlib import redirect_stderr
from unittest.mock import patch

from mycelial_network.cli import build_parser
from mycelial_network.desktop import main as desktop_main


class DesktopEntryPointTests(unittest.TestCase):
    def test_desktop_command_is_available(self):
        options = build_parser().parse_args(["desktop"])
        self.assertEqual(options.command, "desktop")

    def test_missing_display_fails_with_actionable_message(self):
        tk = types.ModuleType("tkinter")

        class TclError(Exception):
            pass

        def no_display():
            raise TclError("no display")

        tk.TclError = TclError
        tk.Tk = no_display
        tk.filedialog = types.ModuleType("tkinter.filedialog")
        tk.messagebox = types.ModuleType("tkinter.messagebox")
        tk.ttk = types.ModuleType("tkinter.ttk")

        stderr = io.StringIO()
        with patch.dict(sys.modules, {"tkinter": tk}), redirect_stderr(stderr):
            self.assertEqual(desktop_main(), 2)
        self.assertIn("graphical desktop session", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
