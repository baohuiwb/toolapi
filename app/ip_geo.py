"""IP geolocation via public APIs (no API key)."""
import ipaddress
import json
import urllib.error
import urllib.request
from typing import Any, Dict, Optional


def _fetch_json(url: str, timeout: float = 8.0) -> Dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "toolapi.org/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode())


def ip_geolocation(ip: str) -> Dict[str, Any]:
    addr = ip.strip()
    try:
        parsed = ipaddress.ip_address(addr)
    except ValueError as e:
        raise ValueError(f"Invalid IP address: {e}") from e

    if parsed.is_private or parsed.is_loopback or parsed.is_link_local:
        return {
            "ip": str(parsed),
            "private": True,
            "message": "Private or local address — no public geolocation",
        }

    if parsed.is_multicast or parsed.is_reserved:
        return {
            "ip": str(parsed),
            "private": True,
            "message": "Reserved or multicast address",
        }

    # ipwho.is — HTTPS, no key
    try:
        data = _fetch_json(f"https://ipwho.is/{addr}")
        if data.get("success"):
            return {
                "ip": data.get("ip", addr),
                "private": False,
                "country": data.get("country"),
                "country_code": data.get("country_code"),
                "region": data.get("region"),
                "city": data.get("city"),
                "latitude": data.get("latitude"),
                "longitude": data.get("longitude"),
                "timezone": data.get("timezone", {}).get("id") if isinstance(data.get("timezone"), dict) else data.get("timezone"),
                "isp": data.get("connection", {}).get("isp") if isinstance(data.get("connection"), dict) else None,
                "org": data.get("connection", {}).get("org") if isinstance(data.get("connection"), dict) else None,
                "source": "ipwho.is",
            }
    except (urllib.error.URLError, json.JSONDecodeError, TimeoutError):
        pass

    # fallback: ip-api.com (HTTP free tier)
    try:
        fields = "status,message,country,countryCode,region,regionName,city,lat,lon,timezone,isp,org,query"
        data = _fetch_json(f"http://ip-api.com/json/{addr}?fields={fields}")
        if data.get("status") == "success":
            return {
                "ip": data.get("query", addr),
                "private": False,
                "country": data.get("country"),
                "country_code": data.get("countryCode"),
                "region": data.get("regionName"),
                "city": data.get("city"),
                "latitude": data.get("lat"),
                "longitude": data.get("lon"),
                "timezone": data.get("timezone"),
                "isp": data.get("isp"),
                "org": data.get("org"),
                "source": "ip-api.com",
            }
        return {"ip": addr, "private": False, "error": data.get("message", "lookup failed")}
    except (urllib.error.URLError, json.JSONDecodeError, TimeoutError) as e:
        raise ValueError(f"Geolocation lookup failed: {e}") from e
