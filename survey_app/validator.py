"""
validator.py
────────────
Pure functions — no tkinter imports.
Each function returns (is_valid: bool, error_message: str).
"""

import re


def validate_name(value: str) -> tuple[bool, str]:
    """Allow letters, Chinese characters, spaces, hyphens. Min 2 chars."""
    v = value.strip()
    if not v:
        return False, "Name is required.  姓名不能为空。"
    if len(v) < 2:
        return False, "Name must be at least 2 characters."
    # Unicode ranges: basic Latin + CJK Unified Ideographs + spaces/hyphens
    if not re.fullmatch(r"[\u4e00-\u9fffA-Za-z\s\-']+", v):
        return False, "Name contains invalid characters.  姓名含有无效字符。"
    return True, ""


def validate_student_id(value: str) -> tuple[bool, str]:
    """Alphanumeric, 4–20 chars."""
    v = value.strip()
    if not v:
        return False, "Student ID is required.  学号不能为空。"
    if not re.fullmatch(r"[A-Za-z0-9]{4,20}", v):
        return False, "Student ID: 4–20 alphanumeric characters only."
    return True, ""


def validate_age(value: str) -> tuple[bool, str]:
    """Must be integer in [1, 120]."""
    v = value.strip()
    if not v:
        return False, "Age is required.  年龄不能为空。"
    if not v.isdigit():
        return False, "Age must be a whole number.  年龄必须是整数。"
    age = int(v)
    if not (1 <= age <= 120):
        return False, f"Age {age} is out of range (1–120)."
    return True, ""


def validate_email(value: str) -> tuple[bool, str]:
    """Optional field — only validate when non-empty."""
    v = value.strip()
    if not v:
        return True, ""          # optional
    pattern = r"^[\w\.\+\-]+@[\w\-]+(\.[\w\-]+)*\.[a-zA-Z]{2,}$"
    if not re.fullmatch(pattern, v):
        return False, "Invalid e-mail format.  邮箱格式不正确。"
    return True, ""


def validate_nationality(value: str) -> tuple[bool, str]:
    """Optional free-text, Chinese or English."""
    v = value.strip()
    if not v:
        return True, ""
    if not re.fullmatch(r"[\u4e00-\u9fffA-Za-z\s\-]+", v):
        return False, "Nationality contains invalid characters."
    return True, ""


def validate_single_choice(selected: str, required: bool, label: str) -> tuple[bool, str]:
    """
    Radio-button groups use a StringVar initialised to "".
    Guard: if someone bypasses the UI and passes multiple values, flag it.
    """
    if isinstance(selected, (list, tuple)) and len(selected) > 1:
        return False, f"'{label}' is single-choice — please select only ONE option."
    if required and not selected:
        return False, f"'{label}' is required. Please choose an option.  请选择一项。"
    return True, ""


def validate_multiple_choice(selected: list, required: bool, label: str) -> tuple[bool, str]:
    """Checkboxes — must select at least one if required."""
    if required and not selected:
        return False, f"'{label}' requires at least one selection.  请至少选一项。"
    return True, ""


# Dispatch map used by survey_form to iterate all personal fields
FIELD_VALIDATORS = {
    "name":        validate_name,
    "student_id":  validate_student_id,
    "age":         validate_age,
    "email":       validate_email,
    "nationality": validate_nationality,
}