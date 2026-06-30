"""PEM and X.509 certificate parsing (offline, no network)."""
import base64
import hashlib
import re
from datetime import timezone
from typing import Any, Dict, List

from cryptography import x509
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives import hashes

_PEM_BLOCK = re.compile(
    r"-----BEGIN ([A-Z0-9 ]+)-----\s*(.*?)\s*-----END \1-----",
    re.DOTALL,
)


def pem_decode(text: str) -> Dict[str, Any]:
    blocks: List[Dict[str, Any]] = []
    for label, body in _PEM_BLOCK.findall(text.strip()):
        raw = body.replace("\n", "").replace("\r", "")
        try:
            der = base64.b64decode(raw)
        except Exception as e:
            blocks.append({"label": label, "error": str(e)})
            continue
        blocks.append({
            "label": label,
            "der_bytes": len(der),
            "base64_sha256": hashlib.sha256(der).hexdigest(),
        })
    if not blocks:
        raise ValueError("No PEM blocks found")
    return {"blocks": blocks, "count": len(blocks)}


def _dt_iso(dt) -> str:
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc).isoformat()


def x509_parse(pem: str) -> Dict[str, Any]:
    text = pem.strip()
    if "-----BEGIN" not in text:
        text = f"-----BEGIN CERTIFICATE-----\n{text}\n-----END CERTIFICATE-----"
    cert = x509.load_pem_x509_certificate(text.encode(), default_backend())
    san: List[str] = []
    try:
        ext = cert.extensions.get_extension_for_class(x509.SubjectAlternativeName)
        san = [str(n.value) for n in ext.value]
    except x509.ExtensionNotFound:
        pass
    fp = cert.fingerprint(hashes.SHA256()).hex()
    return {
        "subject": cert.subject.rfc4514_string(),
        "issuer": cert.issuer.rfc4514_string(),
        "serial_number": str(cert.serial_number),
        "not_before": _dt_iso(cert.not_valid_before),
        "not_after": _dt_iso(cert.not_valid_after),
        "signature_algorithm": cert.signature_algorithm_oid._name,
        "sha256_fingerprint": fp,
        "subject_alt_names": san,
        "is_self_signed": cert.subject == cert.issuer,
    }
