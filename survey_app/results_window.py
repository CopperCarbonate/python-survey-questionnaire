"""
results_window.py
─────────────────
Toplevel window showing response statistics.
Embeds matplotlib figures via FigureCanvasTkAgg.
"""

import random
import tkinter as tk
from tkinter import ttk
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from config import COLORS, SINGLE_CHOICE, MULTIPLE_CHOICE, FILL_IN_BLANK
from data_manager import aggregate_choice, total_responses, load_all_responses
from chart_generator import make_pie_chart, make_bar_chart


class ResultsWindow(tk.Toplevel):
    """Displays charts for every single- and multiple-choice question."""

    def __init__(self, parent):
        super().__init__(parent)
        self.tk.call("tk", "scaling", 1.25)
        self.title("Survey Results  问卷统计结果")
        self.geometry("900x760")
        self.minsize(760, 620)
        self.configure(bg=COLORS["bg"])
        self._build_ui()

    # ── UI ────────────────────────────────────────────────────────────────────

    def _build_ui(self):
        total = total_responses()

        # Header
        header = tk.Frame(self, bg=COLORS["surface"], padx=28, pady=15)
        header.pack(fill="x")
        tk.Label(header, text="统计结果", bg=COLORS["surface"],
                 fg=COLORS["text"], font=("Microsoft YaHei UI", 18, "bold")).pack(side="left")
        tk.Label(header, text=f"共 {total} 份有效问卷", bg=COLORS["accent_soft"],
                 fg=COLORS["accent"], font=("Microsoft YaHei UI", 9),
                 padx=12, pady=6).pack(side="right")

        # Scrollable canvas
        canvas = tk.Canvas(self, bg=COLORS["bg"], highlightthickness=0)
        sb     = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        inner  = tk.Frame(canvas, bg=COLORS["bg"])

        inner.bind("<Configure>",
                   lambda e: canvas.configure(
                       scrollregion=canvas.bbox("all")))
        canvas_window = canvas.create_window((0, 0), window=inner, anchor="nw")
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(
            canvas_window, width=e.width))
        canvas.configure(yscrollcommand=sb.set)
        scroll = lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units")
        canvas.bind("<Enter>", lambda _e: canvas.bind_all("<MouseWheel>", scroll))
        canvas.bind("<Leave>", lambda _e: canvas.unbind_all("<MouseWheel>"))

        canvas.pack(side="left", fill="both", expand=True, padx=4)
        sb.pack(side="right", fill="y")

        # Single-choice → pie charts
        self._add_section_label(inner, "Single-Choice Statistics  单选题统计")
        for q in SINGLE_CHOICE:
            counts = aggregate_choice(q["key"])
            fig    = make_pie_chart(q["label"], counts)
            self._embed_figure(inner, fig)

        # Multiple-choice → bar charts
        self._add_section_label(inner, "Multiple-Choice Statistics  多选题统计")
        for q in MULTIPLE_CHOICE:
            counts = aggregate_choice(q["key"])
            fig    = make_bar_chart(q["label"], counts)
            self._embed_figure(inner, fig)

        # Fill-in-the-blank → random 5-sample display
        self._add_section_label(inner, "Fill-in-the-Blank Samples  填空题抽样")
        self._build_fill_in_blank_section(inner)

    # ── Fill-in-the-blank helpers ─────────────────────────────────────────────

    def _build_fill_in_blank_section(self, parent):
        """Show up to 5 random responses for each fill-in-the-blank question."""
        responses = load_all_responses()

        for q in FILL_IN_BLANK:
            key = q["key"]
            all_answers = [r.get(key, "") for r in responses if r.get(key, "").strip()]
            sample = random.sample(all_answers, min(5, len(all_answers))) if all_answers else []

            # Question label frame
            q_frame = tk.Frame(parent, bg=COLORS["section"], bd=1, relief="groove")
            q_frame.pack(fill="x", padx=16, pady=(8, 2))

            tk.Label(q_frame, text=q["label"], bg=COLORS["section"],
                     fg=COLORS["text"], font=("Microsoft YaHei", 10, "bold"),
                     anchor="w", padx=10, pady=4).pack(fill="x")

            if not sample:
                tk.Label(q_frame, text="  (no responses yet)",
                         bg=COLORS["section"], fg=COLORS["border"],
                         font=("Microsoft YaHei", 9, "italic"),
                         anchor="w", padx=14).pack(fill="x", pady=(0, 6))
            else:
                for i, answer in enumerate(sample, 1):
                    tk.Label(q_frame, text=f"  [{i}] {answer}",
                             bg=COLORS["section"], fg=COLORS["text"],
                             font=("Microsoft YaHei", 9),
                             anchor="w", padx=14).pack(fill="x", pady=1)
                # extra spacing after last item
                tk.Label(q_frame, text="", bg=COLORS["section"],
                         font=("Microsoft YaHei", 1)).pack()

    # ── Helpers ───────────────────────────────────────────────────────────────

    def _add_section_label(self, parent, text: str):
        lbl_frame = tk.Frame(parent, bg=COLORS["surface"])
        lbl_frame.pack(fill="x", padx=14, pady=(14, 2))
        tk.Label(lbl_frame, text=text, bg=COLORS["surface"],
                 fg=COLORS["accent"], font=("Microsoft YaHei UI", 11, "bold"),
                 anchor="w", padx=10, pady=8).pack(fill="x")

    def _embed_figure(self, parent, fig):
        """Wrap a matplotlib Figure in a FigureCanvasTkAgg and pack it."""
        frame = tk.Frame(parent, bg=COLORS["bg"], bd=1, relief="groove")
        frame.pack(fill="x", padx=14, pady=6)

        canvas_widget = FigureCanvasTkAgg(fig, master=frame)
        canvas_widget.draw()
        widget = canvas_widget.get_tk_widget()
        # FigureCanvas can inherit an excessive Tk display scale on high-DPI
        # systems. An explicit pixel viewport keeps the whole chart visible.
        widget.configure(width=350, height=300)
        widget.pack(anchor="w", padx=12, pady=8)
