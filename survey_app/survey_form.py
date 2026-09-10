"""
survey_form.py
──────────────
Main survey form window.
Renders all question sections, collects inputs, validates on submit,
persists the response, then optionally opens the results window.
"""

import os
import shutil
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk           # Pillow for image preview

from config import (
    APP_TITLE, APP_SUBTITLE, WIN_WIDTH, WIN_HEIGHT,
    COLORS, PERSONAL_FIELDS, SINGLE_CHOICE, MULTIPLE_CHOICE, FILL_IN_BLANK, UPLOAD_DIR,
)
from validator import FIELD_VALIDATORS, validate_single_choice, validate_multiple_choice
from data_manager import save_response
from results_window import ResultsWindow


# ── Helper: scrollable frame ──────────────────────────────────────────────────

class ScrollableFrame(tk.Frame):
    """A tk.Frame wrapped in a Canvas+Scrollbar for vertical scrolling."""

    def __init__(self, parent, **kwargs):
        super().__init__(parent, **kwargs)
        self.canvas = tk.Canvas(self, bg=COLORS["bg"], highlightthickness=0,
                                bd=0)
        scrollbar = ttk.Scrollbar(self, orient="vertical",
                                  command=self.canvas.yview)
        self.inner = tk.Frame(self.canvas, bg=COLORS["bg"])

        self.inner.bind("<Configure>",
                        lambda e: self.canvas.configure(
                            scrollregion=self.canvas.bbox("all")))
        self.canvas_window = self.canvas.create_window(
            (0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Resize inner frame to match canvas width
        self.canvas.bind("<Configure>", self._on_canvas_resize)
        # Mouse-wheel scrolling
        self.canvas.bind("<Enter>", lambda _e: self.canvas.bind_all(
            "<MouseWheel>", self._on_mousewheel))
        self.canvas.bind("<Leave>", lambda _e: self.canvas.unbind_all(
            "<MouseWheel>"))

    def _on_canvas_resize(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")


# ── SurveyForm ────────────────────────────────────────────────────────────────

class SurveyForm(tk.Tk):
    """Root window containing the full survey form."""

    def __init__(self):
        super().__init__()
        # Use a stable cross-display scale. Some Windows/Tk combinations report
        # a doubled scale factor, which makes text oversized and pushes grid
        # columns outside the visible canvas.
        self.tk.call("tk", "scaling", 1.25)
        self.title(APP_TITLE)
        self.geometry(f"{WIN_WIDTH}x{WIN_HEIGHT}")
        self.minsize(760, 620)
        self.resizable(True, True)
        self.configure(bg=COLORS["bg"])

        # Use Microsoft YaHei (微软雅黑) as the default tk font so Entry/Text
        # widgets render Chinese glyphs correctly — Helvetica falls back to
        # a Japanese font before a Chinese font on Windows.
        default_font = ("Microsoft YaHei UI", 10)
        self.option_add("*Font", default_font)

        self._apply_styles()

        # Storage for widget references
        self._entries:  dict[str, tk.Entry | tk.Text] = {}   # personal fields
        self._radio_vars:    dict[str, tk.StringVar]  = {}   # single choice
        self._check_vars:    dict[str, dict[str, tk.BooleanVar]] = {}  # multi
        self._fill_entries:  dict[str, tk.Entry] = {}          # fill-in-the-blank
        self._upload_path:   str = ""                         # file path
        self._preview_label: tk.Label | None = None

        self._build_ui()

    # ── Styling ───────────────────────────────────────────────────────────────

    def _apply_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background=COLORS["bg"])
        style.configure("TLabel",        background=COLORS["bg"],
                        foreground=COLORS["text"], font=("Microsoft YaHei UI", 10))
        style.configure("Section.TLabel", background=COLORS["section"],
                        foreground=COLORS["text"],
                        font=("Microsoft YaHei UI", 10))
        style.configure("Question.TLabel", background=COLORS["section"],
                        foreground=COLORS["text"],
                        font=("Microsoft YaHei UI", 10, "bold"))
        style.configure("Hint.TLabel", background=COLORS["section"],
                        foreground=COLORS["muted"],
                        font=("Microsoft YaHei UI", 8))
        style.configure("TRadiobutton",  background=COLORS["section"],
                        foreground=COLORS["text"], font=("Microsoft YaHei UI", 9),
                        padding=(2, 3))
        style.configure("TCheckbutton",  background=COLORS["section"],
                        foreground=COLORS["text"], font=("Microsoft YaHei UI", 9),
                        padding=(2, 3))
        style.configure("Accent.TButton", foreground="white",
                        background=COLORS["accent"],
                        font=("Microsoft YaHei UI", 10, "bold"), padding=(18, 9),
                        borderwidth=0)
        style.map("Accent.TButton",
                  background=[("active", COLORS["accent_dark"])])
        style.configure("Secondary.TButton", foreground=COLORS["accent"],
                        background=COLORS["accent_soft"],
                        font=("Microsoft YaHei UI", 10, "bold"), padding=(16, 9),
                        borderwidth=0)
        style.map("Secondary.TButton",
                  background=[("active", "#DCE6FF")])
        style.configure("Quiet.TButton", foreground=COLORS["muted"],
                        background=COLORS["surface"],
                        font=("Microsoft YaHei UI", 10), padding=(14, 9))

    # ── UI Build ──────────────────────────────────────────────────────────────

    def _build_ui(self):
        # Compact editorial header
        header = tk.Frame(self, bg=COLORS["surface"], padx=30, pady=16)
        header.pack(fill="x")
        title_box = tk.Frame(header, bg=COLORS["surface"])
        title_box.pack(side="left")
        tk.Label(title_box, text=APP_TITLE, bg=COLORS["surface"],
                 fg=COLORS["text"], font=("Microsoft YaHei UI", 18, "bold"),
                 anchor="w").pack(anchor="w")
        tk.Label(title_box, text=APP_SUBTITLE, bg=COLORS["surface"],
                 fg=COLORS["muted"], font=("Segoe UI", 9),
                 anchor="w").pack(anchor="w", pady=(2, 0))
        tk.Label(header, text="必填项以 * 标记", bg=COLORS["accent_soft"],
                 fg=COLORS["accent"], font=("Microsoft YaHei UI", 9),
                 padx=12, pady=6).pack(side="right")

        # Scrollable area
        sf = ScrollableFrame(self, bg=COLORS["bg"])
        sf.pack(fill="both", expand=True, padx=22, pady=(12, 0))
        body = sf.inner

        self._build_personal_section(body)
        self._build_single_choice_section(body)
        self._build_multiple_choice_section(body)
        self._build_fill_in_blank_section(body)
        self._build_upload_section(body)
        self._build_comments_section(body)
        self._build_buttons(self)

    # ── Section: Personal Info ────────────────────────────────────────────────

    def _build_personal_section(self, parent):
        frame = self._section_frame(parent, "Personal Information  个人信息")
        grid = tk.Frame(frame, bg=COLORS["section"])
        grid.pack(fill="x", padx=16, pady=(4, 10))
        grid.grid_columnconfigure(0, minsize=190)
        grid.grid_columnconfigure(1, weight=1)

        for idx, field in enumerate(PERSONAL_FIELDS):
            ttk.Label(grid, text=field["label"], style="Question.TLabel").grid(
                row=idx, column=0, sticky="w", padx=(0, 12), pady=5)

            entry = tk.Entry(grid, font=("Microsoft YaHei UI", 10),
                             width=1, bd=1, relief="solid",
                             bg="white", fg=COLORS["text"])
            entry.grid(row=idx, column=1, sticky="ew", pady=5, ipady=4)
            self._entries[field["key"]] = entry

    # ── Section: Single Choice ────────────────────────────────────────────────

    def _build_single_choice_section(self, parent):
        frame = self._section_frame(parent, "Single-Choice Questions  单选题")
        for q in SINGLE_CHOICE:
            var = tk.StringVar(value="")           # blank = not yet chosen
            self._radio_vars[q["key"]] = var

            ttk.Label(frame, text=q["label"],
                      style="Question.TLabel").pack(anchor="w", padx=16, pady=(9, 3))

            opt_frame = tk.Frame(frame, bg=COLORS["section"])
            opt_frame.pack(fill="x", padx=18, pady=(0, 5))

            columns = 2
            for idx, opt in enumerate(q["options"]):
                rb = ttk.Radiobutton(opt_frame, text=opt, variable=var,
                                     value=opt, style="TRadiobutton")
                rb.grid(row=idx // columns, column=idx % columns,
                        sticky="w", padx=(0, 28), pady=1)
            for col in range(columns):
                opt_frame.grid_columnconfigure(col, weight=1)

    # ── Section: Multiple Choice ──────────────────────────────────────────────

    def _build_multiple_choice_section(self, parent):
        frame = self._section_frame(parent, "Multiple-Choice Questions  多选题")
        for q in MULTIPLE_CHOICE:
            self._check_vars[q["key"]] = {}

            ttk.Label(frame, text=q["label"],
                      style="Question.TLabel").pack(anchor="w", padx=16, pady=(9, 3))

            opt_frame = tk.Frame(frame, bg=COLORS["section"])
            opt_frame.pack(fill="x", padx=18, pady=(0, 5))

            columns = 2
            for idx, opt in enumerate(q["options"]):
                bv = tk.BooleanVar(value=False)
                self._check_vars[q["key"]][opt] = bv
                cb = ttk.Checkbutton(opt_frame, text=opt, variable=bv,
                                     style="TCheckbutton")
                cb.grid(row=idx // columns, column=idx % columns,
                        sticky="w", padx=(0, 20), pady=1)
            for col in range(columns):
                opt_frame.grid_columnconfigure(col, weight=1)

    # ── Section: Fill-in-the-Blank ───────────────────────────────────────────

    def _build_fill_in_blank_section(self, parent):
        frame = self._section_frame(parent, "Fill-in-the-Blank Questions  填空题")
        for field in FILL_IN_BLANK:
            row = tk.Frame(frame, bg=COLORS["section"])
            row.pack(fill="x", padx=16, pady=5)

            ttk.Label(row, text=field["label"],
                      style="Question.TLabel").pack(anchor="w")

            entry = tk.Entry(row, font=("Microsoft YaHei UI", 10),
                             bd=1, relief="solid",
                             bg="white", fg=COLORS["text"])
            entry.pack(fill="x", pady=(3, 0), ipady=4)
            self._fill_entries[field["key"]] = entry

    # ── Section: File Upload ──────────────────────────────────────────────────

    def _build_upload_section(self, parent):
        frame = self._section_frame(parent, "Profile Photo Upload  上传头像 (Optional)")

        btn_row = tk.Frame(frame, bg=COLORS["section"])
        btn_row.pack(fill="x", padx=16, pady=8)

        ttk.Button(btn_row, text="Choose File  选择文件",
                   command=self._on_upload).pack(side="left")

        self._upload_label = ttk.Label(btn_row, text="No file selected  未选择文件",
                                       style="Hint.TLabel")
        self._upload_label.pack(side="left", padx=10)

        # Preview placeholder
        self._preview_label = tk.Label(frame, bg=COLORS["section"])
        self._preview_label.pack(pady=(0, 8))

    def _on_upload(self):
        """Open file dialog, validate extension, show thumbnail preview."""
        path = filedialog.askopenfilename(
            title="Select Image  选择图片",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"),
                       ("All files", "*.*")]
        )
        if not path:
            return

        ext = os.path.splitext(path)[1].lower()
        if ext not in (".png", ".jpg", ".jpeg", ".gif", ".bmp"):
            messagebox.showerror(
                "Invalid File Type  文件类型错误",
                "Please upload an image file (PNG/JPG/GIF/BMP).\n"
                "请上传图片文件。"
            )
            return

        self._upload_path = path
        self._upload_label.config(text=os.path.basename(path))

        # Show 120×120 thumbnail
        try:
            img = Image.open(path)
            img.thumbnail((120, 120))
            photo = ImageTk.PhotoImage(img)
            self._preview_label.config(image=photo)
            self._preview_label.image = photo    # prevent GC
        except Exception as exc:
            self._preview_label.config(text=f"Preview unavailable: {exc}")

    # ── Section: Comments ─────────────────────────────────────────────────────

    def _build_comments_section(self, parent):
        frame = self._section_frame(parent, "Additional Comments  附加意见 (Optional)")

        txt = tk.Text(frame, height=4, font=("Microsoft YaHei UI", 10),
                      bd=1, relief="solid", bg="white", fg=COLORS["text"],
                      wrap="word")
        txt.pack(fill="x", padx=16, pady=10)
        self._entries["comments"] = txt

    # ── Buttons ───────────────────────────────────────────────────────────────

    def _build_buttons(self, parent):
        row = tk.Frame(parent, bg=COLORS["surface"], bd=0,
                       padx=24, pady=12)
        row.pack(fill="x", side="bottom")

        ttk.Button(row, text="提交问卷  Submit",
                   style="Accent.TButton",
                   command=self._on_submit).pack(side="right", padx=(10, 0))

        ttk.Button(row, text="查看统计  Results", style="Secondary.TButton",
                   command=lambda: ResultsWindow(self)).pack(side="right")

        ttk.Button(row, text="清空表单  Clear", style="Quiet.TButton",
                   command=self._on_clear).pack(side="left")

    # ── Section Helper ────────────────────────────────────────────────────────

    def _section_frame(self, parent, title: str) -> tk.Frame:
        outer = tk.Frame(parent, bg=COLORS["bg"])
        outer.pack(fill="x", padx=8, pady=7)

        header = tk.Frame(outer, bg=COLORS["surface"])
        header.pack(fill="x")
        tk.Label(header, text=title, bg=COLORS["surface"],
                 fg=COLORS["accent"], font=("Microsoft YaHei UI", 11, "bold"),
                 anchor="w", padx=14, pady=9).pack(fill="x")

        body = tk.Frame(outer, bg=COLORS["section"], bd=1,
                        relief="solid", highlightbackground=COLORS["border"])
        body.pack(fill="x")
        return body

    # ── Validation & Submit ───────────────────────────────────────────────────

    def _collect_response(self) -> dict:
        """Read all widget values into a plain dict."""
        resp = {}
        # Personal text fields
        for field in PERSONAL_FIELDS:
            w = self._entries[field["key"]]
            resp[field["key"]] = w.get().strip()

        # Comments (Text widget API differs)
        comments_w = self._entries.get("comments")
        if comments_w:
            resp["comments"] = comments_w.get("1.0", "end-1c").strip()

        # Single choice
        for q in SINGLE_CHOICE:
            resp[q["key"]] = self._radio_vars[q["key"]].get()

        # Multiple choice — store list of selected option strings
        for q in MULTIPLE_CHOICE:
            resp[q["key"]] = [
                opt for opt, bv in self._check_vars[q["key"]].items()
                if bv.get()
            ]

        # Fill-in-the-blank entries
        for field in FILL_IN_BLANK:
            w = self._fill_entries[field["key"]]
            resp[field["key"]] = w.get().strip()

        # File upload — copy to uploads/ folder
        if self._upload_path:
            os.makedirs(UPLOAD_DIR, exist_ok=True)
            dest = os.path.join(UPLOAD_DIR, os.path.basename(self._upload_path))
            shutil.copy2(self._upload_path, dest)
            resp["photo"] = dest
        else:
            resp["photo"] = ""

        return resp

    def _validate_response(self, resp: dict) -> list[str]:
        """
        Run all validators; collect error messages.
        Returns empty list when everything is valid.
        """
        errors = []

        # Personal fields
        for field in PERSONAL_FIELDS:
            fn = FIELD_VALIDATORS.get(field["key"])
            if fn:
                ok, msg = fn(resp[field["key"]])
                if not ok:
                    errors.append(msg)

        # Single-choice
        for q in SINGLE_CHOICE:
            ok, msg = validate_single_choice(
                resp[q["key"]], q["required"], q["label"])
            if not ok:
                errors.append(msg)

        # Multiple-choice
        for q in MULTIPLE_CHOICE:
            ok, msg = validate_multiple_choice(
                resp[q["key"]], q["required"], q["label"])
            if not ok:
                errors.append(msg)

        return errors

    def _on_submit(self):
        resp   = self._collect_response()
        errors = self._validate_response(resp)

        if errors:
            # Show all errors in one dialog so the user sees everything at once
            error_text = "\n\n".join(f"• {e}" for e in errors)
            messagebox.showerror(
                "Please fix the following errors  请修正以下错误",
                error_text
            )
            return

        save_response(resp)
        messagebox.showinfo(
            "Submitted!  提交成功",
            "Thank you for completing the survey!\n感谢您填写问卷！"
        )
        self._on_clear()

    def _on_clear(self):
        """Reset all widgets to blank / default."""
        for field in PERSONAL_FIELDS:
            self._entries[field["key"]].delete(0, "end")
        comments_w = self._entries.get("comments")
        if comments_w:
            comments_w.delete("1.0", "end")
        for var in self._radio_vars.values():
            var.set("")
        for qvars in self._check_vars.values():
            for bv in qvars.values():
                bv.set(False)
        for entry in self._fill_entries.values():
            entry.delete(0, "end")
        self._upload_path = ""
        self._upload_label.config(text="No file selected  未选择文件")
        if self._preview_label:
            self._preview_label.config(image="", text="")

