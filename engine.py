"""Compare two normalized Azure Resource Graph exports by stable resource ID."""
from report import decision

RULES = {
    "microsoft.web/sites": {"httpsOnly": (True,)},
    "microsoft.keyvault/vaults": {"enablePurgeProtection": (True,), "enableRbacAuthorization": (True,)},
    "microsoft.storage/storageaccounts": {"supportsHttpsTrafficOnly": (True,),
                                          "minimumTlsVersion": ("TLS1_2", "TLS1_3"),
                                          "allowBlobPublicAccess": (False,)},
}


def snapshot(rows):
    result, seen = {}, set()
    for row in rows:
        key = row["id"].strip().lower()
        if not key or key in seen:
            raise ValueError("Duplicate or blank resource ID")
        seen.add(key)
        for field, expected in RULES[row["type"].lower()].items():
            value = (row.get("properties") or {}).get(field)
            state = "unknown" if type(value) is not type(expected[0]) or value == "" else (
                "pass" if value in expected else "fail")
            result[key, field] = state, value
    return result


def evaluate(data):
    before, after = snapshot(data["previous"]), snapshot(data["current"])
    results = []
    for key, field in sorted(set(before) | set(after)):
        old, _ = before.get((key, field), ("absent", None))
        new, value = after.get((key, field), ("absent", None))
        if new == "pass":
            outcome, change = "clear", "Remediated" if old == "fail" else "Meets baseline"
            action = "Retain the snapshot with the change record."
        elif new == "fail":
            outcome = "hold" if old == "pass" or key in data["critical"] else "review"
            change = "Regression" if old == "pass" else "Baseline deviation"
            action = "Validate client impact in staging and plan a scoped correction."
        else:
            outcome, change = "review", "Missing evidence"
            action = "Reconcile inventory coverage and inspect the resource-specific setting."
        results.append(decision(outcome, key + " · " + field, change, action,
                                data["owners"].get(key, "Unassigned"), previous=old,
                                current=new, observed=value, critical=key in data["critical"]))
    return results
