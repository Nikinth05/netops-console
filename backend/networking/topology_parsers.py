import re


def parse_cdp_neighbors_detail(raw_output):
    """Parse Cisco 'show cdp neighbors detail' into neighbor dicts."""
    if (
        not raw_output
        or "% CDP is not enabled" in raw_output
        or re.search(r"Total cdp entries displayed\s*:\s*0", raw_output, re.I)
    ):
        return []

    neighbors = []
    blocks = re.split(r"-+\s*\nDevice ID:", raw_output)

    for block in blocks:
        if not block.strip():
            continue
        text = block if block.lstrip().startswith("Device ID:") else f"Device ID:{block}"

        hostname_match = re.search(r"Device ID:\s*(.+)", text)
        if not hostname_match:
            continue

        ip_match = re.search(r"IP address:\s*(\S+)", text)
        platform_match = re.search(r"Platform:\s*([^,\n]+)", text)
        local_intf_match = re.search(
            r"Interface:\s*([^,\n]+).*?Port ID \(outgoing port\):\s*(\S+)",
            text,
            re.DOTALL,
        )

        # Skip entries missing a remote port — not a valid neighbor record
        if not local_intf_match:
            continue

        neighbors.append(
            {
                "hostname": hostname_match.group(1).strip(),
                "ip_address": ip_match.group(1) if ip_match else None,
                "platform": platform_match.group(1).strip() if platform_match else None,
                "local_interface": local_intf_match.group(1).strip(),
                "remote_interface": local_intf_match.group(2).strip(),
                "source": "cdp",
            }
        )

    return neighbors


def parse_lldp_neighbors_detail(raw_output):
    """Parse Cisco 'show lldp neighbors detail' into neighbor dicts."""
    if not raw_output or "LLDP is not enabled" in raw_output:
        return []

    neighbors = []
    blocks = re.split(r"\n(?=Local Intf:)", raw_output)

    for block in blocks:
        if "Local Intf:" not in block:
            continue

        local_match = re.search(r"Local Intf:\s*(\S+)", block)
        hostname_match = re.search(r"System Name:\s*(\S+)", block)
        remote_match = re.search(r"Port id:\s*(\S+)", block)
        ip_match = re.search(r"Management Addresses:\s*\n\s*IP:\s*(\S+)", block)
        platform_match = re.search(r"System Description:\s*\n\s*(.+)", block)

        if not hostname_match and not local_match:
            continue

        neighbors.append(
            {
                "hostname": hostname_match.group(1).strip()
                if hostname_match
                else f"unknown-{local_match.group(1) if local_match else 'peer'}",
                "ip_address": ip_match.group(1) if ip_match else None,
                "platform": platform_match.group(1).strip()[:128]
                if platform_match
                else None,
                "local_interface": local_match.group(1).strip() if local_match else None,
                "remote_interface": remote_match.group(1).strip() if remote_match else None,
                "source": "lldp",
            }
        )

    return neighbors
