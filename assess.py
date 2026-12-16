"""Evaluate only explicitly observed properties of a normalized inventory."""
import argparse
import csv
import json
import sys

RULES = {
    "storage": {"https": (True,), "tls": ("TLS1_2", "TLS1_3"), "blob": (False,)},
    "web": {"https": (True,)},
    "vault": {"purge": (True,), "rbac": (True,), "public": ("Disabled",)},
}


def assess(rows):
    if not isinstance(rows, list) or not rows:
        raise ValueError("Expected a nonempty inventory array")
    for row in rows:
        kind, name = row["kind"], row["name"]
        if kind not in RULES or not isinstance(name, str) or not name:
            raise ValueError("Unsupported resource or missing name")
        for key, allowed in RULES[kind].items():
            value = row.get(key)
            if type(value) is not type(allowed[0]) or value == "":
                status = "UNKNOWN"
            else:
                status = "PASS" if value in allowed else "REVIEW"
            yield dict(resource=name, kind=kind, control=key, status=status,
                       observed=value, expected=" or ".join(map(str, allowed)))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("inventory", type=argparse.FileType())
    p.add_argument("--csv", action="store_true")
    args = p.parse_args()
    report = list(assess(json.load(args.inventory)))
    if args.csv:
        writer = csv.DictWriter(sys.stdout, fieldnames=list(report[0]))
        writer.writeheader()
        writer.writerows(report)
    else:
        print(json.dumps(report, indent=2))
