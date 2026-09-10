# 📋 Survey Questionnaire Application — 学生问卷调查系统

A desktop survey application built with Python and Tkinter, featuring a
scrollable multi-section form, real-time validation, file upload with image
preview, and embedded matplotlib statistics charts.

---

## 📑 Table of Contents

- [Features](#-features)
- [Project Structure](#-project-structure)
- [Requirements](#-requirements)
- [Installation](#-installation)
- [Running the App](#-running-the-app)
- [How to Use](#-how-to-use)
- [Configuration & Customisation](#-configuration--customisation)
- [Data Storage](#-data-storage)
- [Error Handling](#-error-handling)
- [Architecture Overview](#-architecture-overview)
- [Known Limitations](#-known-limitations)
- [License](#-license)

---

## ✨ Features

### Form & Input
| Feature | Detail |
|---|---|
| **Text fields** | Accepts English letters, Chinese characters (Unicode), numbers, spaces |
| **Number fields** | Age validated as integer in range 1–120 |
| **E-mail field** | Regex pattern validation, optional field |
| **Radio buttons** | Single-choice enforced at the widget level (shared `StringVar`) |
| **Checkboxes** | Multi-select with optional minimum-selection enforcement |
| **File upload** | Image picker (PNG/JPG/GIF/BMP) with live 120×120 thumbnail preview |
| **Comments box** | Multi-line `Text` widget, supports Unicode/Chinese input |
| **Scrollable form** | Full form scrollable via mouse-wheel or scrollbar |

### Validation & Error Handling
- All validation runs **on submit** — every field is checked before saving
- All errors are **batched** into a single dialog so users see every problem at once
- Field-level rules: required check, length limits, character-set enforcement, range checks
- Upload type check: non-image files are rejected with an error dialog immediately

### Statistics & Charts
- **Single-choice** questions → **Pie charts** (% labels + count annotations)
- **Multiple-choice** questions → **Horizontal bar charts** (sorted by frequency)
- Charts are embedded directly inside a scrollable Toplevel window (no external pop-ups)
- "No data yet" placeholder shown when the database is empty

### Persistence
- Responses saved to `responses.json` (UTF-8, human-readable)
- Uploaded images copied to the `uploads/` folder
- Each response timestamped automatically
- JSON structure is append-only — previous responses are never overwritten

---

## 🗂 Project Structure

```
survey_app/
│
├── main.py              # Entry point — initialises and launches the app
├── config.py            # All question definitions & UI constants
├── validator.py         # Pure validation functions (no UI dependencies)
├── data_manager.py      # JSON read/write and aggregation helpers
├── chart_generator.py   # Matplotlib Figure builders
├── survey_form.py       # Main form window — all widgets and layout
├── results_window.py    # Statistics Toplevel window with embedded charts
│
├── requirements.txt     # Third-party Python dependencies
├── README.md            # This file
│
├── responses.json       # ← auto-created on first submission
└── uploads/             # ← auto-created on first file upload
    └── <copied images>
```

> **Note:** `responses.json` and `uploads/` are generated at runtime.
> They are **not** included in the source repository.

---

## 📦 Requirements

### Python Version
```
Python 3.10 or higher
```
> Python 3.10+ is required for the `tuple[bool, str]` return-type hints
> used in `validator.py`. If you are on Python 3.9, replace those hints
> with `Tuple[bool, str]` imported from `typing`.

### System Dependency — Tkinter
Tkinter ships with the standard Python installer on **Windows** and **macOS**.
On **Linux** you may need to install it manually:

```bash
# Debian / Ubuntu
sudo apt-get install python3-tk

# Fedora
sudo dnf install python3-tkinter

# Arch Linux
sudo pacman -S tk
```

### Python Packages
Listed in `requirements.txt`:

```
matplotlib>=3.7.0
Pillow>=10.0.0
```

| Package | Purpose |
|---|---|
| `matplotlib` | Generates pie and bar charts embedded in the results window |
| `Pillow` | Opens uploaded images and creates thumbnail previews |

All other dependencies (`tkinter`, `json`, `os`, `re`, `shutil`, `datetime`)
are part of the Python standard library.

---

## 🛠 Installation

### 1 — Clone or download the project

```bash
git clone https://github.com/your-username/survey-app.git
cd survey-app
```

Or download the ZIP from GitHub and extract it.

### 2 — Create a virtual environment (recommended)

```bash
# Create
python -m venv .venv

# Activate — macOS / Linux
source .venv/bin/activate

# Activate — Windows (Command Prompt)
.venv\Scripts\activate.bat

# Activate — Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

### 3 — Install dependencies

```bash
pip install -r requirements.txt
```

---

## 🚀 Running the App

```bash
python main.py
```

The main survey window will open immediately.

---

## 📖 How to Use

### Filling in the Survey

| Section | Instructions |
|---|---|
| **Personal Information** | Fill in all fields marked with `*` (required). English and Chinese characters are both accepted. |
| **Single-Choice (Q1–Q3)** | Click one radio button per question. You cannot physically select more than one option. Leaving a required question blank triggers an error on submit. |
| **Multiple-Choice (Q4–Q5)** | Tick as many checkboxes as apply. Q5 (Programming Languages) requires at least one selection. |
| **File Upload** | Click **Choose File** and select a PNG, JPG, GIF, or BMP image. A 120×120 preview appears immediately. |
| **Comments** | Optional free-text box. Supports Chinese and English. |

### Submitting

Click **✔ Submit 提交**.

- If there are errors, a dialog lists **all** problems at once.
  Fix them and click Submit again.
- On success, a confirmation dialog appears and the form is cleared
  automatically.

### Viewing Statistics

Click **📊 View Results 查看统计** at any time (before or after submitting).

- A new window opens with charts for every choice question.
- **Pie charts** — single-choice questions (Q1, Q2, Q3)
- **Bar charts** — multiple-choice questions (Q4, Q5)
- Charts update live — re-open the window after each submission to see
  the latest data.

### Clearing the Form

Click **🗑 Clear 清空** to reset every field to its default blank state
without saving.

---

## ⚙️ Configuration & Customisation

All survey content and UI constants live in **`config.py`** — no other
file needs to be edited for typical customisation.

### Adding or editing a personal-info field

```python
# config.py → PERSONAL_FIELDS list
{
    "key":      "phone",           # unique identifier (also JSON key)
    "label":    "Phone  电话",
    "type":     "text",            # "text" | "number" | "textarea"
    "required": False,
    "max_len":  15,
    "hint":     "e.g. +86 138 0000 0000",
},
```

Then add a validator in `validator.py` and register it in `FIELD_VALIDATORS`.

### Adding a single-choice question

```python
# config.py → SINGLE_CHOICE list
{
    "key":      "campus",
    "label":    "Q6  Home Campus  校区  *",
    "required": True,
    "options":  ["Main Campus 主校区", "North Campus 北校区", "Online 网络"],
},
```

No other file needs changing — the form and results window both iterate
the `SINGLE_CHOICE` / `MULTIPLE_CHOICE` lists dynamically.

### Changing colours

```python
# config.py → COLORS dict
COLORS = {
    "bg":      "#F5F7FA",   # window background
    "section": "#E8EEF7",   # question-block background
    "accent":  "#3A6BC4",   # header bars and buttons
    "error":   "#D9534F",   # (reserved for future inline errors)
    "success": "#5CB85C",
    "text":    "#2C3E50",
    "border":  "#BDC3CE",
}
```

---

## 💾 Data Storage

### `responses.json`

Created automatically on first submission.
Structure — a JSON **array** of response objects:

```json
[
  {
    "name":         "张三",
    "student_id":   "S20240001",
    "age":          "21",
    "nationality":  "Chinese",
    "email":        "zs@example.com",
    "comments":     "Great survey!",
    "gender":       "Male 男",
    "education":    "Bachelor's 本科",
    "learning_pref":"Online video 在线视频",
    "hobbies":      ["Reading 阅读", "Music 音乐"],
    "languages":    ["Python", "Java"],
    "photo":        "uploads/avatar.png",
    "submitted_at": "2025-08-01T14:32:07"
  }
]
```

- Encoding: **UTF-8** — Chinese characters are stored as-is (not escaped).
- New responses are **appended**; existing entries are never modified.
- Delete `responses.json` to reset all statistics.

### `uploads/`

Copies of every uploaded image are stored here, named after the original
file. If two users upload files with the same name, the second copy
**overwrites** the first (a future improvement could add UUID prefixes).

---

## 🛡 Error Handling

| Scenario | Behaviour |
|---|---|
| Required field left blank | Batched error message on submit |
| Name contains digits or symbols | Validation error with field-specific message |
| Age is not an integer | Error: "Age must be a whole number" |
| Age outside 1–120 | Error: "Age X is out of range" |
| Invalid email format | Regex error message (only when field is non-empty) |
| Single-choice question skipped | Error: "please choose an option" |
| Multi-choice required question with nothing checked | Error: "requires at least one selection" |
| Non-image file uploaded | Immediate `showerror` dialog; file is not accepted |
| Corrupted `responses.json` | `data_manager._load_raw()` catches `JSONDecodeError` and returns `[]` safely |
| Image preview failure (corrupt file) | `try/except` in `_on_upload` shows text fallback instead of crashing |

---

## 🏗 Architecture Overview

```
main.py
  └─► SurveyForm  (survey_form.py)   ← tk.Tk root window
        │
        ├── reads ──► config.py          question data & constants
        ├── calls ──► validator.py        pure validation (no UI)
        ├── calls ──► data_manager.py     JSON persistence
        │
        └─► ResultsWindow  (results_window.py)   ← tk.Toplevel
              ├── calls ──► data_manager.py   aggregate_choice()
              └── calls ──► chart_generator.py   Figure objects
                                └── matplotlib (Agg backend, embedded)
```

### Module responsibilities (one-liner each)

| Module | Single Responsibility |
|---|---|
| `main.py` | Boot — create dirs, instantiate `SurveyForm`, start event loop |
| `config.py` | Data only — question defs, colour palette, constants |
| `validator.py` | Logic only — pure functions, no imports of tkinter or config |
| `data_manager.py` | I/O only — read, write, aggregate JSON responses |
| `chart_generator.py` | Visualisation only — returns `Figure` objects, never displays them |
| `survey_form.py` | UI only — builds widgets, wires events, delegates to other modules |
| `results_window.py` | UI only — builds chart window, embeds `Figure` objects |

---

## ⚠️ Known Limitations

1. **Concurrent writes** — `responses.json` uses a read-then-write pattern.
   Running multiple instances simultaneously may corrupt the file.
   *Fix:* add a file lock (`fcntl` / `msvcrt`) around save operations.

2. **Duplicate upload filenames** — two uploads with the same filename
   will overwrite each other in `uploads/`.
   *Fix:* prepend a UUID or timestamp to the saved filename.

3. **Font rendering of Chinese on some Linux systems** — DejaVu Sans
   (matplotlib default) may not render CJK characters in chart labels.
   *Fix:* set `plt.rcParams["font.family"]` to a CJK-capable font such as
   `"Noto Sans CJK SC"`.

4. **No edit/delete of past responses** — the app is append-only.
   *Fix:* add an admin panel backed by `data_manager`.

5. **Python 3.9 compatibility** — built-in generic type hints
   (`tuple[bool, str]`, `list[dict]`) require Python 3.10+.
   *Fix:* use `from __future__ import annotations` at the top of each file,
   or replace with `typing` equivalents.