# Track 03: Pricing Model & Partner Node Packaging (`carbon-gas` + `blockchain-config-helm/partner-node`)

- **Track ID:** `TRK-03`
- **PDF Baseline Track:** `Pricing Model` — *"Tier, Role and bundle pricing for partner sale"*
- **PDF Baseline Progress:** `75%`
- **Current Verified Progress:** `80%`
- **Primary Workspace Paths:**
  - Business Terms & Tier Pricing: [`../../carbon-gas/PARTNERNODE.md`](../../carbon-gas/PARTNERNODE.md), [`../../carbon-gas/INFRABLOCKCHAIN.md`](../../carbon-gas/INFRABLOCKCHAIN.md), [`../../carbon-gas/CORRECT-PRICE.md`](../../carbon-gas/CORRECT-PRICE.md), [`../../carbon-gas/Partner Nodes2.pdf`](../../carbon-gas/Partner Nodes2.pdf)
  - Calculators & Pricing UI: [`../../carbon-gas/blockchain_node_calculator_corrected.html`](../../carbon-gas/blockchain_node_calculator_corrected.html), [`../../carbon-gas/blockchain_node_pricing_tiers_improved.html`](../../carbon-gas/blockchain_node_pricing_tiers_improved.html), [`../../carbon-gas/blockchain_node_pricing_tiers_improved_th.html`](../../carbon-gas/blockchain_node_pricing_tiers_improved_th.html)
  - Partner Node Config & CLI: [`../../blockchain-config-helm/partner-node`](../../blockchain-config-helm/partner-node) (`partner-node.sh`, `PROTOCOL.md`, `IMPLEMENTATION.md`, `smoke-tests.sh`)
  - Signed Partner Host Installer: [`../../blockchain-config-helm/partner-installer`](../../blockchain-config-helm/partner-installer) (`build-network-package.sh`, `install.sh`, `nodectl`)

---

## 1. Commercial Package Structure & Pricing Baseline (`THB 36 = USD 1`)

Per [`../../carbon-gas/PARTNERNODE.md`](../../carbon-gas/PARTNERNODE.md) and [`../../carbon-gas/Partner Nodes2.pdf`](../../carbon-gas/Partner Nodes2.pdf), partner participation is structured into **one access-only option** and **two hosted node tiers** (separating raw infrastructure run-rate from all-in managed service packages):

### 1.1 Partner Participation Tiers

| Tier / Package | Node Footprint & Storage Mode | One-Time Setup Fee | Raw Infra Base (Monthly) | Self-Hosted Azure Planning (Monthly / 24-Mo) | Managed Package Price (Monthly / 24-Mo incl. Setup) | Validator Revenue Eligibility |
| :--- | :--- | ---: | ---: | ---: | ---: | :---: |
| **Access-Only (Tier 1)** | No node deployed; participant address added to permission/access list | `THB 1,500` | `THB 0` | `THB 0` | `THB 0/mo` (or `THB 500–1,000/mo` managed access; `THB 1,500–25,500` / 24 mo) | No (`0 THB`) |
| **Business (Tier 2 — Validator Base)** | `1 x validator` (`BONSAI`, `FULL`, `256–512 GiB` Premium SSD, `D2ds_v5`/`D4s_v5`) | `THB 12,000` | `THB 6,120` | Low: `THB 5,400` (`USD 150`)<br/>Baseline: `THB 6,840` (`USD 190`) | `THB 13,620/mo`<br/>(`THB 175,440` Yr 1 / `THB 338,880` 24-Mo) | Yes (1/N validator share + `RevenueRatio` coinbase share) |
| **Enterprise (Tier 3 — Archive + RPC Single Package Ref)** | `1 x archive + RPC` (`FOREST`, `FULL`, `500 GB–2 TiB` Premium SSD, `D4s_v5`) | `THB 12,000` | `THB 7,020` | Low: `THB 12,600` (`USD 350`)<br/>Baseline: `THB 17,280` (`USD 480`) | `THB 15,520/mo`<br/>(`THB 198,240` Yr 1) | If paired with validator |
| **Enterprise Bundle (Validator + Archive/RPC)** | `1 x validator` (`BONSAI`) + `1 x archive/RPC` (`FOREST`) (`1.25–2.5 TiB` total SSD) | `THB 24,000` | `THB 13,140` | Low: `THB 18,000` (`USD 500`)<br/>Baseline: `THB 24,120` (`USD 670`) | `THB 29,140/mo`<br/>(`THB 723,360` 24-Mo incl. setup) | Yes (Full validator yield + dedicated enterprise RPC & historical state) |

### 1.2 Partner Node Technical Modes (`../blockchain-config-helm/partner-node`)

`partner-node.sh` supports four technical profiles under `blockchain-config-helm/partner-node/config/profiles/`:

| CLI Flag | Consensus / Validation | JSON-RPC | Storage Engine | Target Package / Use Case |
| :--- | :---: | :---: | :---: | :--- |
| `--fullnode` | Validates blocks | Disabled | `BONSAI` | **Business Tier** dedicated validator |
| `--fullrpc` | Validates blocks | Enabled (Safe APIs: `ETH,NET,WEB3`) | `BONSAI` | **Business Tier** validator + local application RPC |
| `--archievenode` | Validates blocks | Disabled | `FOREST` | Full historical state retention without public RPC |
| `--archieverpc` | Validates blocks | Enabled (Full APIs for indexing/analytics) | `FOREST` | **Enterprise Tier** archive + analytics / FireFly / Blockscout RPC |

In addition, [`../../blockchain-config-helm/partner-installer`](../../blockchain-config-helm/partner-installer) provides an operator-signed host installer (`build-network-package.sh`, `install.sh`, `nodectl`) with OpenSSL SHA-256 manifest/allowlist verification, scheduled `nodectl upgrade` with automatic rollback, and `nodectl rewards` inspection.

---

## 2. Task Breakdown (`Blockchain-core.pdf`)

| Task ID | Task Name (`Blockchain-core.pdf`) | Status | Target Repo / Artifacts | Verification & Acceptance Notes |
| :--- | :--- | :---: | :--- | :--- |
| **PM-01** | **Role and bundle in package** | **Completed** | `../carbon-gas/PARTNERNODE.md`, `../blockchain-config-helm/partner-node` | Roles (`Access-Only`, `Business Validator`, `Enterprise Validator + Archive/RPC`) and technical profiles (`--fullnode`, `--fullrpc`, `--archievenode`, `--archieverpc`) are defined and aligned with Azure Premium SSD sizing. |
| **PM-02** | **Detail ของสิ่งที่ได้ในแต่ละ package (Package Deliverables)** | **In Progress** | `../carbon-gas/PARTNERNODE.md`, `../carbon-gas/blockchain_node_pricing_tiers_improved_th.html`, `../blockchain-config-helm/partner-node/PROTOCOL.md` | Document exact commercial deliverables per tier: (1) Network package (`genesis.json`, signed `manifest.json`, `allowlist.json`), (2) Installer & CLI (`partner-node.sh` / `nodectl`), (3) QBFT validator admission voting SLA, (4) Managed vs. self-hosted operational responsibilities (monitoring, upgrades, backup/restore), and (5) Optional FireFly / Blockscout integration entitlements. |
| **PM-03** | **Pricing Model** | **Not Started** | `../carbon-gas/CORRECT-PRICE.md`, `../carbon-gas/blockchain_node_calculator_corrected.html` | Finalize commercial rate card, partner ROI/payback schedule across Table 6.3 gas-price benchmarks (`25`–`500 Gwei` at `7.80%` and `14.43%` block utilization), and executive sign-off for partner sales deck. |

---

## 3. Verification Commands

```bash
# Run partner-node CLI acceptance smoke tests (13/14 local checks)
cd ../blockchain-config-helm/partner-node
bash ./smoke-tests.sh

# Run partner-installer mocked lifecycle & signature verification smoke tests
cd ../blockchain-config-helm/partner-installer
bash ./tests/smoke.sh
```
