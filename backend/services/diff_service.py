import difflib

HIGH_SIGNIFICANCE_KEYWORDS = ("vlan", "access-list", "interface", "router")


def is_high_significance_line(line):
    """Added/removed config lines touching topology or security are flagged."""
    content = line.lstrip("+-").strip().lower()
    return any(keyword in content for keyword in HIGH_SIGNIFICANCE_KEYWORDS)


def diff_backups(config_a, config_b, backup_a_id, backup_b_id):
    lines_a = config_a.splitlines()
    lines_b = config_b.splitlines()

    diff_lines = list(
        difflib.unified_diff(
            lines_a,
            lines_b,
            fromfile=f"backup_{backup_a_id}",
            tofile=f"backup_{backup_b_id}",
            lineterm="",
        )
    )

    high_significance_changes = []
    for line in diff_lines:
        if line.startswith(("+", "-")) and not line.startswith(("+++", "---")):
            if is_high_significance_line(line):
                high_significance_changes.append(line)

    return {
        "backup_a_id": backup_a_id,
        "backup_b_id": backup_b_id,
        "diff_lines": diff_lines,
        "high_significance_changes": high_significance_changes,
        "has_changes": any(
            line.startswith(("+", "-"))
            and not line.startswith(("+++", "---"))
            for line in diff_lines
        ),
    }
