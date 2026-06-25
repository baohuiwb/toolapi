"""UUID generation (v1/v3/v4/v5) and parsing."""
import uuid
from typing import Any, Dict, List, Optional, Union

STANDARD_NAMESPACES = {
    "dns": uuid.NAMESPACE_DNS,
    "url": uuid.NAMESPACE_URL,
    "oid": uuid.NAMESPACE_OID,
    "x500": uuid.NAMESPACE_X500,
}

VERSION_INFO = {
    1: "Time-based (MAC/node)",
    3: "Name-based MD5",
    4: "Random",
    5: "Name-based SHA-1",
}


def _resolve_namespace(namespace: Optional[str], namespace_type: Optional[str]) -> uuid.UUID:
    if namespace_type:
        key = namespace_type.strip().lower()
        if key in STANDARD_NAMESPACES:
            return STANDARD_NAMESPACES[key]
        raise ValueError(f"Unknown namespace_type: {namespace_type} (use dns, url, oid, x500)")
    if not namespace:
        raise ValueError("namespace or namespace_type required for UUID v3/v5")
    try:
        return uuid.UUID(namespace.strip())
    except ValueError as e:
        raise ValueError(f"Invalid namespace UUID: {e}") from e


def uuid_generate(
    version: int = 4,
    count: int = 1,
    namespace: Optional[str] = None,
    name: Optional[str] = None,
    namespace_type: Optional[str] = None,
) -> Dict[str, Any]:
    version = int(version)
    count = min(max(int(count), 1), 20)
    if version not in (1, 3, 4, 5):
        raise ValueError("version must be 1, 3, 4, or 5")

    uuids: List[str] = []
    for _ in range(count):
        if version == 1:
            uuids.append(str(uuid.uuid1()))
        elif version == 4:
            uuids.append(str(uuid.uuid4()))
        else:
            if not name:
                raise ValueError("name is required for UUID v3 and v5")
            ns = _resolve_namespace(namespace, namespace_type)
            fn = uuid.uuid3 if version == 3 else uuid.uuid5
            uuids.append(str(fn(ns, name)))

    return {
        "version": version,
        "description": VERSION_INFO[version],
        "uuids": uuids,
        "count": len(uuids),
    }


def uuid_parse(value: str) -> Dict[str, Any]:
    try:
        u = uuid.UUID(value.strip())
    except ValueError as e:
        raise ValueError(f"Invalid UUID: {e}") from e
    return {
        "uuid": str(u),
        "version": u.version,
        "variant": u.variant,
        "is_safe": u.is_safe,
        "version_description": VERSION_INFO.get(u.version, "unknown"),
        "hex": u.hex,
        "bytes": list(u.bytes),
    }
