"""
statistics.py
────────────
Standalone entry point for viewing survey response statistics.
Run:  python statistics.py
"""

import tkinter as tk
from results_window import ResultsWindow


def main():
    # Create a hidden root window to host the ResultsWindow Toplevel
    root = tk.Tk()
    root.tk.call("tk", "scaling", 1.25)
    root.withdraw()

    app = ResultsWindow(root)

    # When user closes the results window, clean up and exit
    app.protocol("WM_DELETE_WINDOW", lambda: (app.destroy(), root.destroy()))

    root.mainloop()


if __name__ == "__main__":
    main()
