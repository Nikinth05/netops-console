import re


def parse_show_version(raw_output):
    """Extract structured fields from Cisco IOS-XE 'show version' output."""
    data = {
        "hostname": None,
        "ios_version": None,
        "hardware_model": None,
        "uptime": None,
    }

    version_match = re.search(
        r"(?:IOS[- ]XE Software|IOS Software)[,\s]+Version\s+(\S+)",
        raw_output,
        re.IGNORECASE,
    )
    if version_match:
        data["ios_version"] = version_match.group(1).rstrip(",")

    model_match = re.search(
        r"Model [Nn]umber\s*:\s*(.+)|Model name\s*:\s*(.+)|cisco\s+(\S+)\s+\(",
        raw_output,
    )
    if model_match:
        data["hardware_model"] = next(
            g.strip() for g in model_match.groups() if g
        )

    uptime_match = re.search(
        r"(?:System uptime|Switch uptime|uptime) is\s+(.+?)(?:\n|$)",
        raw_output,
        re.IGNORECASE,
    )
    if uptime_match:
        data["uptime"] = uptime_match.group(1).strip()

    hostname_patterns = [
        r"^(\S+)\s+uptime\s+is",
        r"Hostname\s*:\s*(\S+)",
        r"Device name\s*:\s*(\S+)",
    ]

    for pattern in hostname_patterns:
        match = re.search(pattern, raw_output,
                      re.IGNORECASE | re.MULTILINE)
        if match:
            data["hostname"] = match.group(1)
            break

    return data


def parse_cpu_utilization(raw_output):
    """Pull the one-minute CPU figure — stable enough for periodic polling."""
    match = re.search(
        r"CPU utilization.*?one minute:\s*(\d+)%",
        raw_output,
        re.IGNORECASE | re.DOTALL,
    )
    if match:
        return float(match.group(1))

    fallback = re.search(r"five seconds:\s*(\d+)%", raw_output, re.IGNORECASE)
    return float(fallback.group(1)) if fallback else None


def parse_memory_utilization(raw_output):
    """Parse memory utilization from 'show version' when present."""
    # IOS-XE format: "with 2017068K/6147K bytes of memory"
    xe_match = re.search(
        r"with\s+(\d+)K/(\d+)K\s+bytes of memory",
        raw_output,
        re.IGNORECASE,
    )
    if xe_match:
        total, reserved = float(xe_match.group(1)), float(xe_match.group(2))
        if total > 0:
            pct = round((reserved / total) * 100, 2)
            return pct if 0 <= pct <= 100 else None

    match = re.search(
        r"(\d+)K bytes of (?:processor|memory).*?(\d+)K bytes",
        raw_output,
        re.IGNORECASE | re.DOTALL,
    )
    if not match:
        match = re.search(
            r"Memory.*?(\d+)M bytes.*?(\d+)M bytes",
            raw_output,
            re.IGNORECASE | re.DOTALL,
        )
        if match:
            total, used = float(match.group(1)), float(match.group(2))
            return round((used / total) * 100, 2) if total else None

    if match:
        total, free = float(match.group(1)), float(match.group(2))
        used = total - free
        if total > 0:
            pct = round((used / total) * 100, 2)
            return pct if 0 <= pct <= 100 else None

    return None


def parse_interface_brief(raw_output):
    """Return a list of interface dicts from 'show ip interface brief'."""
    interfaces = []
    for line in raw_output.splitlines():
        line = line.strip()
        if not line or line.startswith("Interface"):
            continue
        parts = line.split()
        if len(parts) < 6:
            continue
        interfaces.append(
            {
                "interface": parts[0],
                "ip_address": parts[1],
                "status": parts[-2],
                "protocol": parts[-1],
            }
        )
    return interfaces
