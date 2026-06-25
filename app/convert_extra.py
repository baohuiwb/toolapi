"""Color and unit conversion helpers."""
import re
from typing import Any, Dict, List, Optional, Tuple

# --- Color ---

def _clamp(n: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, n))


def _parse_hex(color: str) -> Tuple[int, int, int]:
    s = color.strip().lstrip("#")
    if len(s) == 3:
        s = "".join(c * 2 for c in s)
    if len(s) != 6 or not re.fullmatch(r"[0-9a-fA-F]{6}", s):
        raise ValueError("Invalid hex color")
    return int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)


def _parse_rgb(color: str) -> Tuple[int, int, int]:
    m = re.match(r"^\s*rgb\s*\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)\s*$", color, re.I)
    if not m:
        raise ValueError("Invalid rgb() color")
    r, g, b = int(m.group(1)), int(m.group(2)), int(m.group(3))
    if any(v < 0 or v > 255 for v in (r, g, b)):
        raise ValueError("RGB values must be 0-255")
    return r, g, b


def _parse_hsl(color: str) -> Tuple[float, float, float]:
    m = re.match(
        r"^\s*hsl\s*\(\s*([\d.]+)\s*,\s*([\d.]+)%\s*,\s*([\d.]+)%\s*\)\s*$",
        color,
        re.I,
    )
    if not m:
        raise ValueError("Invalid hsl() color")
    h, s, l = float(m.group(1)), float(m.group(2)), float(m.group(3))
    if s < 0 or s > 100 or l < 0 or l > 100:
        raise ValueError("HSL S/L must be 0-100%")
    return h % 360, s, l


def _rgb_to_hsl(r: int, g: int, b: int) -> Tuple[float, float, float]:
    r1, g1, b1 = r / 255, g / 255, b / 255
    mx, mn = max(r1, g1, b1), min(r1, g1, b1)
    l = (mx + mn) / 2
    if mx == mn:
        return 0.0, 0.0, l * 100
    d = mx - mn
    s = d / (2 - mx - mn) if l > 0.5 else d / mx
    if mx == r1:
        h = (g1 - b1) / d + (6 if g1 < b1 else 0)
    elif mx == g1:
        h = (b1 - r1) / d + 2
    else:
        h = (r1 - g1) / d + 4
    return h * 60, s * 100, l * 100


def _hsl_to_rgb(h: float, s: float, l: float) -> Tuple[int, int, int]:
    s1, l1 = s / 100, l / 100
    if s == 0:
        v = int(round(l1 * 255))
        return v, v, v
    q = l1 * (1 + s1) if l1 < 0.5 else l1 + s1 - l1 * s1
    p = 2 * l1 - q
    h1 = h / 360

    def hue2rgb(t: float) -> float:
        if t < 0:
            t += 1
        if t > 1:
            t -= 1
        if t < 1 / 6:
            return p + (q - p) * 6 * t
        if t < 1 / 2:
            return q
        if t < 2 / 3:
            return p + (q - p) * (2 / 3 - t) * 6
        return p

    r = hue2rgb(h1 + 1 / 3)
    g = hue2rgb(h1)
    b = hue2rgb(h1 - 1 / 3)
    return int(round(r * 255)), int(round(g * 255)), int(round(b * 255))


def _detect_color(color: str) -> Tuple[str, Tuple]:
    c = color.strip()
    if c.startswith("#") or re.fullmatch(r"[0-9a-fA-F]{3,6}", c):
        return "hex", _parse_hex(c)
    if c.lower().startswith("rgb"):
        return "rgb", _parse_rgb(c)
    if c.lower().startswith("hsl"):
        return "hsl", _parse_hsl(c)
    raise ValueError("Color must be hex, rgb(), or hsl()")


def color_convert(color: str, to_format: str = "all") -> Dict[str, Any]:
    fmt, data = _detect_color(color)
    if fmt == "hex":
        r, g, b = data
    elif fmt == "rgb":
        r, g, b = data
    else:
        r, g, b = _hsl_to_rgb(*data)
    h, s, l = _rgb_to_hsl(r, g, b)
    out = {
        "hex": f"#{r:02x}{g:02x}{b:02x}",
        "rgb": f"rgb({r}, {g}, {b})",
        "hsl": f"hsl({round(h, 1)}, {round(s, 1)}%, {round(l, 1)}%)",
        "components": {"r": r, "g": g, "b": b, "h": round(h, 1), "s": round(s, 1), "l": round(l, 1)},
    }
    if to_format == "all":
        return out
    key = to_format.lower()
    if key in out:
        return {"format": key, "value": out[key]}
    raise ValueError("to_format must be hex, rgb, hsl, or all")


# --- Units ---

UNIT_TABLE: Dict[str, Dict[str, float]] = {
    "length": {
        "m": 1.0, "km": 1000.0, "cm": 0.01, "mm": 0.001,
        "mi": 1609.344, "yd": 0.9144, "ft": 0.3048, "in": 0.0254,
    },
    "weight": {
        "kg": 1.0, "g": 0.001, "mg": 0.000001,
        "lb": 0.45359237, "oz": 0.028349523125,
    },
    "data": {
        "B": 1.0, "KB": 1024.0, "MB": 1024 ** 2, "GB": 1024 ** 3, "TB": 1024 ** 4,
        "KiB": 1024.0, "MiB": 1024 ** 2, "GiB": 1024 ** 3,
    },
    "speed": {
        "m/s": 1.0, "km/h": 1 / 3.6, "mph": 0.44704, "knot": 0.514444,
    },
    "time": {
        "s": 1.0, "ms": 0.001, "min": 60.0, "h": 3600.0, "d": 86400.0,
    },
}

TEMP_UNITS = {"C", "F", "K"}


def _convert_temperature(value: float, from_unit: str, to_unit: str) -> float:
    f, t = from_unit.upper(), to_unit.upper()
    if f not in TEMP_UNITS or t not in TEMP_UNITS:
        raise ValueError("Temperature units: C, F, K")
    if f == t:
        return value
    # to Kelvin
    if f == "C":
        k = value + 273.15
    elif f == "F":
        k = (value - 32) * 5 / 9 + 273.15
    else:
        k = value
    if t == "C":
        return k - 273.15
    if t == "F":
        return (k - 273.15) * 9 / 5 + 32
    return k


def unit_list() -> Dict[str, List[str]]:
    cats = {k: sorted(v.keys()) for k, v in UNIT_TABLE.items()}
    cats["temperature"] = sorted(TEMP_UNITS)
    return {"categories": cats}


def unit_convert(value: float, from_unit: str, to_unit: str, category: Optional[str] = None) -> Dict[str, Any]:
    f, t = from_unit.strip(), to_unit.strip()
    val = float(value)

    if f.upper() in TEMP_UNITS and t.upper() in TEMP_UNITS:
        result = _convert_temperature(val, f, t)
        return {
            "category": "temperature",
            "from": f.upper(),
            "to": t.upper(),
            "input": val,
            "result": round(result, 6),
        }

    if category:
        table = UNIT_TABLE.get(category)
        if not table:
            raise ValueError(f"Unknown category: {category}")
        if f not in table or t not in table:
            raise ValueError(f"Units not in category {category}")
        base = val * table[f]
        result = base / table[t]
        return {
            "category": category,
            "from": f,
            "to": t,
            "input": val,
            "result": round(result, 6),
        }

    for cat, table in UNIT_TABLE.items():
        if f in table and t in table:
            base = val * table[f]
            result = base / table[t]
            return {
                "category": cat,
                "from": f,
                "to": t,
                "input": val,
                "result": round(result, 6),
            }

    raise ValueError("Cannot convert units; specify category or use compatible units")
