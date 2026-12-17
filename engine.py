"""Compare two normalized Azure Resource Graph exports by stable resource ID."""
from report import decision

RULES = {
    "microsoft.web/sites": {"httpsOnly": (True,)},
    "microsoft.keyvault/vaults": {"enablePurgeProtection": (True,), "enableRbacAuthorization": (True,)},
    "microsoft.storage/storageaccounts": {"supportsHttpsTrafficOnly": (True,),
                                          "minimumTlsVersion": ("TLS1_2", "TLS1_3"),
                                          "allowBlobPublicAccess": (False,)},
}


def resource_id(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Missing resource ID")
    return value.strip().lower()


def snapshot(rows):
    if not isinstance(rows, list):
        raise ValueError("Expected an array of inventory records")
    result, seen = {}, set()
    for row in rows:
        key = resource_id(row["id"])
        if key in seen:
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
    types = {}
    for rows in (data["previous"], data["current"]):
        for record in rows:
            key = resource_id(record["id"])
            kind = record["type"].lower()
            if types.setdefault(key, kind) != kind:
                raise ValueError("The same resource ID has conflicting types")
    if not isinstance(data["critical"], list):
        raise ValueError("Expected a list of critical IDs")
    critical = {resource_id(k) for k in data["critical"]}
    owners = {resource_id(k): v for k, v in data["owners"].items()}
    if len(owners) != len(data["owners"]):
        raise ValueError("Conflicting owner records")
    results = []
    covered = {key for key, _ in before.keys() | after.keys()}
    for key in critical - covered:
        results.append(decision("review", key + " · inventory", "Missing from both exports",
                                "Confirm scope and collection coverage before assessing controls.",
                                owners.get(key, "Unassigned"), critical=True))
    for key, field in before.keys() | after.keys():
        old, _ = before.get((key, field), ("absent", None))
        new, value = after.get((key, field), ("absent", None))
        if new == "pass":
            outcome, change = "clear", "Remediated" if old == "fail" else "Meets baseline"
            action = "Retain the snapshot with the change record."
        elif new == "fail":
            outcome = "hold" if old == "pass" or key in critical else "review"
            change = "Regression" if old == "pass" else "Baseline deviation"
            action = "Validate client impact in staging and plan a scoped correction."
        else:
            outcome, change = "review", "Missing evidence"
            action = "Reconcile inventory coverage and inspect the resource-specific setting."
        results.append(decision(outcome, key + " · " + field, change, action,
                                owners.get(key, "Unassigned"), previous=old,
                                current=new, observed=value, critical=key in critical))
    return sorted(results, key=lambda row: row["subject"])
