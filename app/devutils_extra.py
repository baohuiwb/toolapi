"""YAML/XML, nanoid, CIDR, timezone — devutils-style helpers."""
import ipaddress
import json
import secrets
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import Any, Dict, List, Optional
from xml.dom import minidom

import pytz
import yaml

NANOID_ALPHABET = "_-0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"

COMMON_TIMEZONES = [
    "UTC", "America/New_York", "America/Los_Angeles", "America/Chicago",
    "Europe/London", "Europe/Paris", "Europe/Berlin",
    "Asia/Shanghai", "Asia/Hong_Kong", "Asia/Tokyo", "Asia/Singapore",
    "Australia/Sydney", "Pacific/Auckland",
]


def nanoid_generate(size: int = 21) -> Dict[str, Any]:
    size = min(max(int(size), 1), 64)
    return {"id": "".join(secrets.choice(NANOID_ALPHABET) for _ in range(size)), "size": size}


def yaml_validate(text: str) -> Dict[str, Any]:
    try:
        data = yaml.safe_load(text)
        return {"valid": True, "parsed": data}
    except yaml.YAMLError as e:
        return {"valid": False, "error": str(e)}


def yaml_to_json(text: str) -> Any:
    data = yaml.safe_load(text)
    return json.loads(json.dumps(data, default=str))


def json_to_yaml(text: str) -> str:
    obj = json.loads(text)
    return yaml.dump(obj, default_flow_style=False, allow_unicode=True, sort_keys=False)


def xml_validate(text: str) -> Dict[str, Any]:
    try:
        ET.fromstring(text.strip())
        return {"valid": True}
    except ET.ParseError as e:
        return {"valid": False, "error": str(e)}


def xml_format(text: str) -> str:
    root = ET.fromstring(text.strip())
    rough = ET.tostring(root, encoding="unicode")
    return minidom.parseString(rough).toprettyxml(indent="  ")


def cidr_calc(cidr: str) -> Dict[str, Any]:
    net = ipaddress.ip_network(cidr.strip(), strict=False)
    hosts = list(net.hosts())
    result: Dict[str, Any] = {
        "cidr": str(net),
        "version": net.version,
        "network": str(net.network_address),
        "prefixlen": net.prefixlen,
        "num_addresses": net.num_addresses,
        "usable_hosts": max(net.num_addresses - 2, 0) if net.version == 4 and net.num_addresses > 2 else net.num_addresses,
        "is_private": net.is_private,
        "is_global": net.is_global,
    }
    if net.version == 4:
        result["broadcast"] = str(net.broadcast_address)
    if hosts:
        result["first_host"] = str(hosts[0])
        result["last_host"] = str(hosts[-1])
    return result


def cidr_contains(cidr: str, ip: str) -> Dict[str, Any]:
    net = ipaddress.ip_network(cidr.strip(), strict=False)
    addr = ipaddress.ip_address(ip.strip())
    return {"cidr": str(net), "ip": str(addr), "contains": addr in net}


def _parse_datetime(value: str, from_tz: str) -> datetime:
    value = str(value).strip()
    tz_from = pytz.timezone(from_tz)
    if value.isdigit() or (value.startswith("-") and value[1:].isdigit()):
        return datetime.fromtimestamp(int(value), tz=pytz.UTC).astimezone(tz_from)
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        return tz_from.localize(dt)
    return dt.astimezone(tz_from)


def timezone_convert(value: str, from_timezone: str, to_timezone: str) -> Dict[str, Any]:
    tz_to = pytz.timezone(to_timezone)
    dt = _parse_datetime(value, from_timezone)
    target = dt.astimezone(tz_to)
    return {
        "input": value,
        "from_timezone": from_timezone,
        "to_timezone": to_timezone,
        "unix": int(target.timestamp()),
        "iso": target.isoformat(),
        "formatted": target.strftime("%Y-%m-%d %H:%M:%S %Z"),
    }


def timezone_list() -> Dict[str, List[str]]:
    return {"common": COMMON_TIMEZONES, "count": len(COMMON_TIMEZONES)}
