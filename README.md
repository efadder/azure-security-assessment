# Cloud Security Posture Management

**Did yesterday’s change fix one control while another regressed?**

![Sample outcomes](preview.svg)

Compare two Azure Resource Graph snapshots across App Service, Key Vault and Storage. An indexed join separates regressions from ongoing findings, evidence gaps and confirmed fixes. A resource disappearing from inventory does not close a finding.

## Decision experiment

**Can a missing inventory record look like a fix?** The checkout site stays on the critical list throughout. If both exports omit it, the inventory itself needs review. Only a visible, compliant setting clears the check.

| Checkout site | Decision | Evidence |
|---|---|---|
| Observed regression | HOLD | Regression |
| Missing today | REVIEW | Missing evidence |
| Missing both days | REVIEW | Missing from both exports |
| Verified setting | CLEAR | Meets baseline |

Run [experiment.py](experiment.py) to reproduce the table using only the included sample. The [contract tests](test_contract.py) compare its output with this page.

## Try it offline

Download or clone this repository. From the repository root, run the following with Python 3.11+ using only the standard library. The sample is fictional. No credentials or cloud account are needed.

```sh
python run.py --check
python experiment.py
python -m unittest discover -v
python run.py
```

Open `local/index.html` in a browser. Filter by outcome, search the evidence and expand a decision to see its owner and next action.

[Example input](examples/input.json) · [Machine-readable output](examples/result.json) · [Decision logic](engine.py) · [Edge cases](test_engine.py)

## What the sample shows

| Subject | Decision | Evidence |
|---|---|---|
| site-checkout · httpsOnly | HOLD | Regression |
| storage-reports · allowBlobPublicAccess | CLEAR | Meets baseline |
| storage-reports · minimumTlsVersion | CLEAR | Meets baseline |
| storage-reports · supportsHttpsTrafficOnly | CLEAR | Meets baseline |
| vault-demo · enablePurgeProtection | CLEAR | Remediated |
| vault-demo · enableRbacAuthorization | REVIEW | Missing evidence |

**Change one assumption.** Remove the checkout site from the current export. The regression becomes an evidence gap. Restore it with HTTPS enabled to verify the control.

## Review boundaries

Resource IDs in both exports, critical lists and ownership records are trimmed and lowercased. Conflicting owner keys stop the run.

Run the read-only query in an authorized scope twice, collect every page, and place the two arrays under previous and current. Export selected fields only. Six management-plane checks do not establish effective data access or connectivity. No cloud changes are made.

Pass a local JSON file as the first argument to substitute a snapshot. Keep private inputs outside Git. Output files are overwritten in `local/` unless you specify `--out DIR`. The SHA-256 identifies input bytes, without authenticating their origin. Treat exported HTML and JSON as sensitive whenever the source is sensitive. Only consume fresh results from a completed run.

`--require-clear` returns 1 if any decision needs review or a hold. Invalid input, a reference mismatch or an I/O error returns 2. A clear decision applies only to the named check. This repository ships no scheduled jobs.

## Reproduction notes

`python run.py --check` compares the input digest, ordered decisions, owners, evidence, actions and metrics with [the saved report](examples/result.json) and checks [expected statuses](examples/expected.json). It writes no report. A match means the example was reproduced, including any holds. The loader rejects duplicate JSON keys and non-finite numbers.

Use `python run.py --benchmark` to time 51 local evaluations. The timing excludes file access and rendering.

[Resource Graph query](snapshot.kql) · [Azure Resource Graph](https://learn.microsoft.com/azure/governance/resource-graph/overview)

[Earlier exercises and documentation](FOUNDATIONS.md) · [All ten projects](https://github.com/efadder/security-architecture-library/blob/main/PORTFOLIO.md)
