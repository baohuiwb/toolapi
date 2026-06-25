"""Cron semantic validation and next-run preview."""
import re
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple

import pytz
from croniter import croniter

MONTH_NAMES = {
    "JAN": 1, "FEB": 2, "MAR": 3, "APR": 4, "MAY": 5, "JUN": 6,
    "JUL": 7, "AUG": 8, "SEP": 9, "OCT": 10, "NOV": 11, "DEC": 12,
}
DOW_NAMES = {"SUN": 0, "MON": 1, "TUE": 2, "WED": 3, "THU": 4, "FRI": 5, "SAT": 6}


def _parse_token(token: str, min_val: int, max_val: int, names: Optional[Dict[str, int]] = None) -> List[Tuple[str, Optional[int]]]:
    """Return list of (type, value) issues or empty if ok. types: range_error, syntax_error."""
    issues: List[Tuple[str, Optional[int]]] = []
    t = token.strip().upper()
    if t == "*":
        return issues
    if t.startswith("*/"):
        step = t[2:]
        if not step.isdigit() or int(step) <= 0:
            issues.append(("syntax_error", None))
        return issues
    for part in t.split(","):
        part = part.strip()
        if not part:
            issues.append(("syntax_error", None))
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            a, b = a.strip(), b.strip()
            try:
                va = _token_value(a, names)
                vb = _token_value(b, names)
                if va is None or vb is None:
                    issues.append(("syntax_error", None))
                    continue
                if va < min_val or va > max_val or vb < min_val or vb > max_val:
                    issues.append(("range_error", None))
                if va > vb:
                    issues.append(("range_error", None))
            except ValueError:
                issues.append(("syntax_error", None))
        else:
            try:
                v = _token_value(part, names)
                if v is None or v < min_val or v > max_val:
                    issues.append(("range_error", v))
            except ValueError:
                issues.append(("syntax_error", None))
    return issues


def _token_value(s: str, names: Optional[Dict[str, int]] = None) -> Optional[int]:
    s = s.strip().upper()
    if names and s in names:
        return names[s]
    if s.isdigit():
        return int(s)
    raise ValueError("bad token")


def cron_semantic_validate(expr: str) -> Dict[str, Any]:
    parts = expr.strip().split()
    fields_meta = [
        ("minute", 0, 59, None),
        ("hour", 0, 23, None),
        ("day_of_month", 1, 31, None),
        ("month", 1, 12, MONTH_NAMES),
        ("day_of_week", 0, 7, DOW_NAMES),
    ]
    result: Dict[str, Any] = {
        "expression": expr,
        "valid_structure": len(parts) == 5,
        "valid_semantics": False,
        "fields": {},
        "errors": [],
    }
    if len(parts) != 5:
        result["errors"].append("Cron must have exactly 5 fields")
        return result

    all_ok = True
    for i, (name, lo, hi, names) in enumerate(fields_meta):
        token = parts[i]
        field_result: Dict[str, Any] = {"token": token, "valid": True, "issues": []}
        issues = _parse_token(token, lo, hi, names)
        for issue_type, val in issues:
            all_ok = False
            field_result["valid"] = False
            if issue_type == "range_error":
                msg = f"{name} value out of range [{lo}-{hi}]"
                if val is not None:
                    msg += f" (got {val})"
            else:
                msg = f"{name} syntax error in '{token}'"
            field_result["issues"].append(msg)
            result["errors"].append(msg)
        result["fields"][name] = field_result

    # day_of_week: 7 is Sunday alias
    dow_token = parts[4].strip().upper()
    if dow_token.isdigit() and int(dow_token) == 7:
        pass  # allowed

    result["valid_semantics"] = all_ok
    result["valid"] = result["valid_structure"] and all_ok
    return result


def _parse_cron_base(value: str, timezone_str: str) -> datetime:
    tz = pytz.timezone(timezone_str)
    value = str(value).strip()
    if value.isdigit() or (value.startswith("-") and value[1:].isdigit()):
        return datetime.fromtimestamp(int(value), tz=pytz.UTC).astimezone(tz)
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        return tz.localize(dt)
    return dt.astimezone(tz)


def cron_next_runs(
    expr: str,
    count: int = 5,
    from_time: Optional[str] = None,
    timezone_str: str = "UTC",
) -> Dict[str, Any]:
    validation = cron_semantic_validate(expr)
    if not validation.get("valid"):
        raise ValueError("; ".join(validation.get("errors", ["Invalid cron expression"])))

    count = min(max(int(count), 1), 20)
    base = _parse_cron_base(from_time, timezone_str) if from_time else datetime.now(pytz.timezone(timezone_str))

    try:
        itr = croniter(expr.strip(), base)
    except (ValueError, KeyError) as e:
        raise ValueError(f"Cannot parse cron for scheduling: {e}") from e

    runs: List[Dict[str, Any]] = []
    for _ in range(count):
        next_dt = itr.get_next(datetime)
        if next_dt.tzinfo is None:
            next_dt = pytz.timezone(timezone_str).localize(next_dt)
        runs.append({"iso": next_dt.isoformat(), "unix": int(next_dt.timestamp())})

    return {
        "expression": expr,
        "timezone": timezone_str,
        "from": base.isoformat(),
        "count": count,
        "next_runs": runs,
    }


MONTH_EN = {
    1: "January", 2: "February", 3: "March", 4: "April", 5: "May", 6: "June",
    7: "July", 8: "August", 9: "September", 10: "October", 11: "November", 12: "December",
}
MONTH_ZH = {
    1: "一月", 2: "二月", 3: "三月", 4: "四月", 5: "五月", 6: "六月",
    7: "七月", 8: "八月", 9: "九月", 10: "十月", 11: "十一月", 12: "十二月",
}
DOW_EN = {0: "Sunday", 1: "Monday", 2: "Tuesday", 3: "Wednesday", 4: "Thursday", 5: "Friday", 6: "Saturday", 7: "Sunday"}
DOW_ZH = {0: "周日", 1: "周一", 2: "周二", 3: "周三", 4: "周四", 5: "周五", 6: "周六", 7: "周日"}


def _token_label_en(token: str, unit: str, names: Optional[Dict[str, int]] = None) -> str:
    t = token.strip().upper()
    if t == "*":
        return f"every {unit}"
    if t.startswith("*/"):
        return f"every {t[2:]} {unit}s"
    if "-" in t and "," not in t:
        a, b = t.split("-", 1)
        return f"{unit}s {a} through {b}"
    if "," in t:
        return f"{unit}s {t}"
    if names:
        for name, num in names.items():
            if t == name:
                return f"{unit} {name}"
    return f"{unit} {t}"


def _token_label_zh(token: str, unit_zh: str, names: Optional[Dict[str, int]] = None) -> str:
    t = token.strip().upper()
    if t == "*":
        return f"每{unit_zh}"
    if t.startswith("*/"):
        return f"每 {t[2:]} {unit_zh}"
    if names:
        rev = {v: k for k, v in names.items()}
        if t in names:
            return f"{names[t]}（{unit_zh}）"
        if t.isdigit() and int(t) in rev:
            return f"{rev[int(t)]}（{unit_zh}）"
    if "-" in t:
        a, b = t.split("-", 1)
        return f"{unit_zh} {a}-{b}"
    if "," in t:
        return f"{unit_zh} {t}"
    return f"{unit_zh} {t}"


def cron_describe(expr: str) -> Dict[str, Any]:
    parts = expr.strip().split()
    if len(parts) != 5:
        raise ValueError("Cron must have exactly 5 fields")

    minute, hour, dom, month, dow = parts
    m_t, h_t, dom_t, mon_t, dow_t = (
        minute.strip(), hour.strip(), dom.strip(), month.strip(), dow.strip(),
    )

    # Time phrase
    time_en = ""
    time_zh = ""
    if (
        m_t.isdigit() and h_t.isdigit()
        and "/" not in m_t and "/" not in h_t
        and "," not in m_t and "," not in h_t
    ):
        time_en = f"At {int(h_t):02d}:{int(m_t):02d}"
        time_zh = f"{int(h_t):02d}:{int(m_t):02d}"

    dom_en = _token_label_en(dom_t, "day-of-month")
    dom_zh = _token_label_zh(dom_t, "日", None)
    mon_en = _token_label_en(mon_t, "month", MONTH_NAMES)
    mon_zh = _token_label_zh(mon_t, "月", {k: v for k, v in MONTH_NAMES.items()})
    dow_en = _token_label_en(dow_t, "weekday", DOW_NAMES)
    dow_zh = _token_label_zh(dow_t, "周", {k: v for k, v in DOW_NAMES.items()})

    en_parts = [p for p in [time_en, dom_en, mon_en, dow_en] if p and p != "every day-of-month" and p != "every month" and p != "every weekday"]
    zh_parts = [p for p in [time_zh, dom_zh, mon_zh, dow_zh] if p and p != "每日" and p != "每月" and p != "每周"]

    if m_t == "*" and h_t == "*" and dom_t == "*" and mon_t == "*" and dow_t == "*":
        desc_en = "Every minute"
        desc_zh = "每分钟执行"
    elif time_en and dom_t == "*" and mon_t == "*" and dow_t == "*":
        desc_en = f"{time_en} every day"
        desc_zh = f"每天 {time_zh}"
    elif time_en and dow_t != "*" and dom_t == "*" and mon_t == "*":
        desc_en = f"{time_en} on {dow_en.replace('weekday ', '')}"
        desc_zh = f"每{dow_zh} {time_zh}"
    else:
        desc_en = "; ".join(en_parts) if en_parts else expr
        desc_zh = "，".join(zh_parts) if zh_parts else expr

    return {
        "expression": expr,
        "description": desc_en,
        "description_en": desc_en,
        "description_zh": desc_zh,
        "fields": {
            "minute": minute, "hour": hour, "day_of_month": dom,
            "month": month, "day_of_week": dow,
        },
    }
