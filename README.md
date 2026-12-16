# Azure Security Assessment

Review Azure storage, web app and vault settings from offline inventory snapshots. Includes Azure CLI export steps and evidence reports.

**Question** · Which settings require attention, and which ones could we simply not observe?

```sh
python assess.py sample.json
python assess.py sample.json --csv
python -m unittest -v
```

Python 3.10+ with no dependencies. The sample yields **4 passes, 2 reviews and 1 unknown**. A missing value never counts as a pass. The tool does not contact Azure.

## Collect a snapshot

Use a read-only account in an authorized subscription. Check the active subscription in Azure CLI first. Keep exports in a private folder outside this repository. This example requires Bash and jq.

```bash
set -euo pipefail
umask 077
az account show --query '{name:name,id:id}'
mkdir -p local
az storage account list --query '[].{kind:`"storage"`,name:name,https:enableHttpsTrafficOnly,tls:minimumTlsVersion,blob:allowBlobPublicAccess}' -o json >local/storage.json
az webapp list --query '[].{kind:`"web"`,name:name,https:httpsOnly}' -o json >local/web.json
az keyvault list --query '[].{kind:`"vault"`,name:name,purge:properties.enablePurgeProtection,rbac:properties.enableRbacAuthorization,public:properties.publicNetworkAccess}' -o json >local/vault.json
jq -s 'add' local/{storage,web,vault}.json >local/inventory.json
python assess.py local/inventory.json --csv >local/report.csv
```

## How to use the results

| Review | Evidence to request before remediation |
|---|---|
| Transport | Confirm legacy client usage and test TLS compatibility in staging. |
| Blob access | Inspect container ACLs. Account permission alone does not establish public exposure. |
| Vault | Verify network paths, recovery ownership and effective permissions before changing access models. |

The baseline prefers private vaults and Azure RBAC. Alternative controls can be valid. Confirm unknowns with a resource-specific read. Compare the inventory count with your expected scope. This covers selected management-plane settings only, excluding data-plane access, slots and effective firewall reachability. CSV values are intended for a data parser. Import identifiers as text.

[Storage settings](https://learn.microsoft.com/azure/storage/common/transport-layer-security-configure-minimum-version) · [CLI reference](https://learn.microsoft.com/cli/azure/storage/account) · [Key Vault](https://learn.microsoft.com/azure/key-vault/general/best-practices)

---
[João Melo](https://github.com/efadder) · [Security portfolio](https://github.com/efadder/security-architecture-library/blob/main/PORTFOLIO.md)
