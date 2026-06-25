"""Radix conversion, QR code, Markdown/HTML."""
import base64
import io
from typing import Any, Dict, List, Union

import html2text
import markdown
import qrcode
from qrcode.image.svg import SvgPathImage

BASE_ALIASES = {
    "binary": 2, "bin": 2,
    "octal": 8, "oct": 8,
    "decimal": 10, "dec": 10, "int": 10,
    "hex": 16, "hexadecimal": 16,
}
DIGITS = "0123456789abcdefghijklmnopqrstuvwxyz"


def _parse_base(base: Union[str, int]) -> int:
    if isinstance(base, int):
        b = base
    else:
        s = str(base).strip().lower()
        if s.isdigit():
            b = int(s)
        elif s in BASE_ALIASES:
            b = BASE_ALIASES[s]
        else:
            raise ValueError(f"Unknown base: {base}")
    if b < 2 or b > 36:
        raise ValueError("Base must be between 2 and 36")
    return b


def _int_to_base(n: int, base: int) -> str:
    if base == 10:
        return str(n)
    if n == 0:
        return "0"
    neg = n < 0
    n = abs(n)
    chars: List[str] = []
    while n:
        n, rem = divmod(n, base)
        chars.append(DIGITS[rem])
    out = "".join(reversed(chars))
    return "-" + out if neg else out


def radix_convert(value: str, from_base: Union[str, int], to_base: Union[str, int]) -> Dict[str, Any]:
    fb = _parse_base(from_base)
    tb = _parse_base(to_base)
    raw = value.strip()
    if not raw:
        raise ValueError("value is required")
    try:
        n = int(raw, fb)
    except ValueError as e:
        raise ValueError(f"Invalid value for base {fb}: {e}") from e
    result = _int_to_base(n, tb)
    extras: Dict[str, str] = {}
    if abs(n) < 2 ** 63:
        extras = {
            "binary": _int_to_base(n, 2),
            "octal": _int_to_base(n, 8),
            "decimal": str(n),
            "hex": _int_to_base(n, 16),
        }
    return {
        "input": raw,
        "from_base": fb,
        "to_base": tb,
        "decimal": n,
        "result": result,
        "formats": extras,
    }


def qr_generate(text: str, border: int = 4) -> Dict[str, Any]:
    if not text:
        raise ValueError("text is required")
    border = min(max(int(border), 1), 10)
    qr = qrcode.QRCode(box_size=8, border=border, image_factory=SvgPathImage)
    qr.add_data(text)
    qr.make(fit=True)
    img = qr.make_image()
    buf = io.BytesIO()
    img.save(buf)
    svg = buf.getvalue().decode("utf-8")
    return {
        "format": "svg",
        "svg": svg,
        "base64_svg": base64.b64encode(svg.encode("utf-8")).decode("ascii"),
        "text_length": len(text),
        "data_uri": "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii"),
    }


def markdown_to_html(text: str) -> Dict[str, Any]:
    html_out = markdown.markdown(text, extensions=["extra", "nl2br"])
    return {"html": html_out, "length": len(html_out)}


def html_to_markdown(html: str) -> Dict[str, Any]:
    handler = html2text.HTML2Text()
    handler.body_width = 0
    handler.ignore_images = False
    handler.ignore_links = False
    md = handler.handle(html).strip()
    return {"markdown": md, "length": len(md)}
