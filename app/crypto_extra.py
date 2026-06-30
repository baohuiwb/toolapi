"""HMAC, JWT sign/verify, bcrypt — offline crypto helpers."""
import base64
import hashlib
import hmac
import json
import re
from typing import Any, Dict, List, Optional

import bcrypt
import jwt

_HMAC_ALG = {
    "sha1": hashlib.sha1,
    "sha256": hashlib.sha256,
    "sha512": hashlib.sha512,
}

_JWT_HS = {"HS256", "HS384", "HS512"}
_JWT_RS = {"RS256", "RS384", "RS512"}


def _parse_json_field(raw: Any, field: str) -> Any:
    if raw is None:
        raise ValueError(f"{field} is required")
    if isinstance(raw, (dict, list)):
        return raw
    if isinstance(raw, str):
        return json.loads(raw)
    raise ValueError(f"{field} must be JSON object or JSON string")


def hmac_sign(message: str, secret: str, algorithm: str = "sha256", encoding: str = "hex") -> Dict[str, Any]:
    alg = algorithm.lower().replace("-", "")
    if alg not in _HMAC_ALG:
        raise ValueError("algorithm must be sha1, sha256, or sha512")
    digest = hmac.new(secret.encode(), message.encode(), _HMAC_ALG[alg]).digest()
    if encoding == "hex":
        sig = digest.hex()
    elif encoding == "base64":
        sig = base64.b64encode(digest).decode()
    else:
        raise ValueError("encoding must be hex or base64")
    return {"algorithm": alg, "encoding": encoding, "signature": sig}


def hmac_verify(message: str, secret: str, signature: str, algorithm: str = "sha256") -> Dict[str, Any]:
    sig = signature.strip()
    enc = "hex" if re.fullmatch(r"[0-9a-fA-F]+", sig) else "base64"
    expected = hmac_sign(message, secret, algorithm, encoding=enc)
    if enc == "hex":
        match = hmac.compare_digest(expected["signature"].lower(), sig.lower())
    else:
        match = hmac.compare_digest(expected["signature"], sig)
    hex_sig = hmac_sign(message, secret, algorithm, encoding="hex")["signature"]
    return {"valid": match, "algorithm": algorithm.lower().replace("-", ""), "expected_hex": hex_sig}


def jwt_decode(token: str) -> Dict[str, Any]:
    parts = token.strip().split(".")
    if len(parts) < 2:
        raise ValueError("Invalid JWT format")

    def pad(s: str) -> bytes:
        s += "=" * (-len(s) % 4)
        return base64.urlsafe_b64decode(s)

    header = json.loads(pad(parts[0]))
    payload = json.loads(pad(parts[1]))
    return {"header": header, "payload": payload, "signature_present": len(parts) > 2}


def jwt_verify(
    token: str,
    secret: Optional[str] = None,
    public_key: Optional[str] = None,
    algorithms: Optional[List[str]] = None,
) -> Dict[str, Any]:
    algs = algorithms or []
    if not algs:
        header = jwt_decode(token)["header"]
        alg = header.get("alg")
        if not alg:
            raise ValueError("algorithms required when JWT header has no alg")
        algs = [alg]
    key = public_key or secret
    if not key:
        raise ValueError("secret or public_key is required")
    upper = {a.upper() for a in algs}
    if upper & _JWT_RS and public_key:
        verify_key = public_key
    elif upper <= _JWT_HS and secret:
        verify_key = secret
    elif public_key:
        verify_key = public_key
    elif secret:
        verify_key = secret
    else:
        raise ValueError("HS algorithms need secret; RS algorithms need public_key")
    try:
        payload = jwt.decode(token, verify_key, algorithms=algs, options={"verify_aud": False})
        return {"valid": True, "payload": payload, "algorithms": algs}
    except jwt.PyJWTError as e:
        return {"valid": False, "error": str(e), "algorithms": algs}


def jwt_sign(
    payload: Any,
    secret: Optional[str] = None,
    private_key: Optional[str] = None,
    algorithm: str = "HS256",
    header: Optional[Any] = None,
) -> Dict[str, Any]:
    claims = _parse_json_field(payload, "payload")
    alg = algorithm.upper()
    extra_headers = _parse_json_field(header, "header") if header is not None else None
    if alg in _JWT_HS:
        if not secret:
            raise ValueError("secret is required for HS algorithms")
        key = secret
    elif alg in _JWT_RS:
        if not private_key:
            raise ValueError("private_key is required for RS algorithms")
        key = private_key
    else:
        raise ValueError("algorithm must be HS256/384/512 or RS256/384/512")
    token = jwt.encode(claims, key, algorithm=alg, headers=extra_headers)
    if isinstance(token, bytes):
        token = token.decode()
    return {"token": token, "algorithm": alg}


def bcrypt_hash(password: str, rounds: int = 12) -> Dict[str, Any]:
    rounds = min(max(int(rounds), 4), 15)
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt(rounds=rounds))
    return {"hash": hashed.decode(), "rounds": rounds}


def bcrypt_verify(password: str, hash_value: str) -> Dict[str, Any]:
    ok = bcrypt.checkpw(password.encode(), hash_value.strip().encode())
    return {"valid": ok}
