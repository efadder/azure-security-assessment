"""Can a missing inventory record look like a fix?"""
from engine import evaluate
from run import ROOT, parse_input


def compare():
    data = parse_input((ROOT / "examples/input.json").read_bytes())
    current = data["current"]
    site = current[0]
    fixed = site | {"properties": {"httpsOnly": True}}
    for label, previous, now in [
        ("Observed regression", data["previous"], current),
        ("Missing today", data["previous"], current[1:]),
        ("Missing both days", data["previous"][1:], current[1:]),
        ("Verified setting", data["previous"], [fixed, *current[1:]]),
    ]:
        rows = evaluate(data | {"previous": previous, "current": now})
        row = next(r for r in rows if r["subject"].startswith("site-checkout "))
        yield label, row["status"].upper(), row["evidence"]


def table():
    lines = ["| Checkout site | Decision | Evidence |", "|---|---|---|"]
    for row in compare():
        lines.append("| " + " | ".join(map(str, row)) + " |")
    return "\n".join(lines)


if __name__ == "__main__":
    print(table())
