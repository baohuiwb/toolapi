"""SQL formatting (syntax only, never executed)."""
from typing import Any, Dict

import sqlparse


def sql_format(text: str, keyword_case: str = "upper", reindent: bool = True) -> Dict[str, Any]:
    kc = keyword_case.lower()
    if kc not in {"upper", "lower", "capitalize"}:
        raise ValueError("keyword_case must be upper, lower, or capitalize")
    formatted = sqlparse.format(
        text,
        reindent=reindent,
        keyword_case=kc,
    )
    return {"formatted": formatted, "keyword_case": kc, "reindent": reindent}
