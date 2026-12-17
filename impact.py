"""Measures defined for this lab. Inputs are two independent offline evaluations."""


def measures(data, rows):
    return {
        "Checks on hold": sum(r["status"] == "hold" for r in rows),
        "Checks without evidence": sum(r["evidence"].startswith("Missing") for r in rows),
        "Checks meeting the baseline": sum(r["status"] == "clear" for r in rows),
    }


GUIDANCE = (
    "Check asset coverage before closing a finding. Prioritize critical regressions and "
    "recheck client behavior after a change."
)


def validate_pair(before, after):
    def scope(data):
        return sorted(v.strip().lower() for v in data["critical"])

    if scope(before) != scope(after):
        raise ValueError("Keep the critical asset list fixed for this comparison")
