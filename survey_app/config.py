"""
config.py
─────────
Central configuration: all survey question definitions,
app-wide constants, and colour palette.
No UI or IO logic lives here.
"""

APP_TITLE  = "校园生活与兴趣调查"
APP_SUBTITLE = "Campus Life & Interests Survey"
WIN_WIDTH  = 920
WIN_HEIGHT = 780
DATA_FILE  = "responses.json"
UPLOAD_DIR = "uploads"          # folder that stores copied files

# ── Colour palette (ttk-compatible hex strings) ──────────────────────────────
COLORS = {
    "bg":       "#F4F7FB",
    "surface":  "#FFFFFF",
    "section":  "#F8FAFD",
    "accent":   "#315EFB",
    "accent_dark": "#2448C7",
    "accent_soft": "#EAF0FF",
    "secondary": "#13A38B",
    "error":    "#D9485F",
    "success":  "#159570",
    "text":     "#172033",
    "muted":    "#68738A",
    "border":   "#DDE3EE",
}

# ── Personal-info fields ──────────────────────────────────────────────────────
# Each dict: key, label, type ("text"|"number"|"textarea"), required, max_len
PERSONAL_FIELDS = [
    {
        "key":      "name",
        "label":    "Full Name  姓名  *",
        "type":     "text",
        "required": True,
        "max_len":  60,
        "hint":     "",
    },
    {
        "key":      "student_id",
        "label":    "Student ID  学号  *",
        "type":     "text",
        "required": True,
        "max_len":  20,
        "hint":     "",
    },
    {
        "key":      "age",
        "label":    "Age  年龄  *",
        "type":     "number",
        "required": True,
        "max_len":  3,
        "hint":     "",
    },
    {
        "key":      "nationality",
        "label":    "Nationality  国籍",
        "type":     "text",
        "required": False,
        "max_len":  40,
        "hint":     "",
    },
    {
        "key":      "email",
        "label":    "E-mail  邮箱",
        "type":     "text",
        "required": False,
        "max_len":  80,
        "hint":     "",
    },
]

# ── Single-choice questions (radio buttons) ───────────────────────────────────
SINGLE_CHOICE = [
    {
        "key":      "fav_canteen",
        "label":    "Q1  请选择你最喜欢的食堂  *",
        "required": True,
        "options":  [
            "清芬", "桃李", "玉树", "紫荆", "丁香",
            "观畴", "听涛", "澜园", "荷园", "芝兰", "其他",
        ],
    },
    {
        "key":      "sleep_time",
        "label":    "Q2  工作日一般睡觉时间  *",
        "required": True,
        "options":  ["22-24", "0-2", "2-4", "其他"],
    },
    {
        "key":      "fav_season",
        "label":    "Q3  选择你最喜欢的季节  *",
        "required": True,
        "options":  ["春", "夏", "秋", "冬"],
    },
    {
        "key":      "fav_component",
        "label":    "Q4  选择你最喜欢的电子元件  *",
        "required": True,
        "options":  ["电阻", "电容", "电感", "二极管", "BJT", "MOSFET", "其他"],
    },
]

# ── Multiple-choice questions (checkboxes) ────────────────────────────────────
MULTIPLE_CHOICE = [
    {
        "key":      "programming_languages",
        "label":    "Q5  掌握的编程语言  (choose all that apply)  *",
        "required": True,
        "options":  [
            "Python", "Java", "C/C++", "JavaScript",
            "Go", "Rust", "R", "MATLAB", "无"
        ],
    },
    {
        "key":      "anime_characters",
        "label":    "Q6  选出你认识的二次元角色  (choose all that apply)",
        "required": False,
        "options":  [
            "初音未来", "艾米莉亚", "桐谷和人", "上伊那牡丹",
            "坂田银时", "利威尔·阿克曼", "宫园薰", "夏目贵志", "四宫辉夜",
            "月见八千代", "千早爱音", "五条悟", "五更琉璃", "无"
        ],
    },
]

# ── Fill-in-the-blank questions ──────────────────────────────────────────────
FILL_IN_BLANK = [
    {
        "key":      "fav_song",
        "label":    "推荐一首你喜欢的歌曲",
        "required": False,
        "max_len":  120,
    },
    {
        "key":      "first_word",
        "label":    "填写你第一个想到的单词",
        "required": False,
        "max_len":  50,
    },
]

# Aggregated list used by the results window
ALL_CHOICE_KEYS = [q["key"] for q in SINGLE_CHOICE + MULTIPLE_CHOICE + FILL_IN_BLANK]
