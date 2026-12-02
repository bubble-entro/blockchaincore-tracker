# Loaffinity / NXN Blockchain Project Management Tracker

Central GitHub-based project management repository tracking the end-to-end engineering, business economics, deployment topology, partner packaging, and enterprise analytics platform for the **Loaffinity / NXN Private Blockchain Ecosystem** (`Chain ID: 235`, QBFT Consensus).

Baseline Reference: [`Blockchain-core.pdf`](../Blockchain-core.pdf)

---

## Executive Track Summary

| Track ID | Track Name | Primary Scope & Workspace Paths | Baseline Progress (`Blockchain-core.pdf`) | Current Verified Status | Track Document |
| :--- | :--- | :--- | :---: | :---: | :--- |
| **TRK-01** | **Core-Blockchain & Dual-Client Execution** | Custom Besu 26.11 (`../besu-26.10`) with 6 stateful precompiles (`0x1001`–`0x1006`) & transaction pipeline hooks, plus alternate Rust execution client (`../RustEVM` using Reth 2.11.0 + REVM) sharing identical chain config | `75%` | **80% (Active)** | [`tracks/01-core-blockchain.md`](./tracks/01-core-blockchain.md) |
| **TRK-02** | **GasFee & Carbon Adaptation** | Carbon-based gas fee mathematical model, PCR lifecycle accounting, and on-chain parameter alignment (`../carbon-gas`) | `75%` | **75% (Testing Pending)** | [`tracks/02-gasfee-carbon-adaptation.md`](./tracks/02-gasfee-carbon-adaptation.md) |
| **TRK-03** | **Pricing Model & Partner Node Packaging** | Commercial tier/bundle pricing (`../carbon-gas/PARTNERNODE.md`) and partner node config, onboarding protocol & installer (`../blockchain-config-helm/partner-node`, `../blockchain-config-helm/partner-installer`) | `75%` | **80% (In Review)** | [`tracks/03-pricing-and-partner-node.md`](./tracks/03-pricing-and-partner-node.md) |
| **TRK-04** | **DevOps, GitOps & Kubernetes Deployments** | Multi-node network config & AKS target (`../blockchain-config-helm`), individual K8s Helm deployment (`../node-kube`), and on-prem k3s single-node production appliance (`../node-k3s`) | `25%` | **60% (In Progress)** | [`tracks/04-devops-and-deployments.md`](./tracks/04-devops-and-deployments.md) |
| **TRK-05** | **Enterprise Data Platform, Analytics, Accounting & Audit** | Hyperledger FireFly SuperNode (`../firefly`) and FireFly UI (`../firefly-ui`) integrated with Chain ID 235 for enterprise individual analytics, token pool accounting, and BatchPin audit trails | *New Extension Track* | **70% (Operational Local Stack)** | [`tracks/05-enterprise-data-firefly.md`](./tracks/05-enterprise-data-firefly.md) |

---

## Workspace Component & Repository Map

| Component / Directory | Role in Ecosystem | Git Remote / Upstream | Active Branch / Baseline | Detailed Registry |
| :--- | :--- | :--- | :--- | :--- |
| [`../besu-26.10`](../besu-26.10) | **Latest Blockchain Core Development** — Custom Hyperledger Besu `26.11.0` candidate with 16 standalone precompile/settlement classes and 10 narrow upstream Java hooks | `corp-ais/besu-core` (`upstream`) / `besu-eth/besu` (`origin`) | `v26.11-ext` (ported from `v26.9-ext` in `../besu`) | [`repos/component-map.md`](./repos/component-map.md#1-besu-2610-latest-blockchain-core) |
| [`../RustEVM`](../RustEVM) | **Alternate EVM Execution Chain (Reth + REVM)** — Reth `2.11.0` + REVM node configured with identical `chainId: 235`, 30M gas limit, Prague fork, and Rust ports of all 6 stateful precompiles (`0x1001`–`0x1006`) | `bubcoco/rev-chain` | `precompile` | [`repos/component-map.md`](./repos/component-map.md#2-rustevm-alternate-reth--revm-chain) |
| [`../blockchain-config-helm`](../blockchain-config-helm) | **Core Network Config & Helm Topology** — Canonical `genesis.json`, QBFT validator/RPC/explorer TOML profiles, 17-service Docker Compose stack, and Azure AKS deployment blueprint | `corp-ais/blockchain-config-helm` | `fork-sim` | [`repos/component-map.md`](./repos/component-map.md#3-blockchain-config-helm-network-configuration) |
| [`../blockchain-config-helm/partner-node`](../blockchain-config-helm/partner-node) | **Partner Node Config & Installer** — Self-contained partner onboarding CLI (`partner-node.sh`), 4 operational modes (`--fullnode`, `--archievenode`, `--fullrpc`, `--archieverpc`), QBFT admission protocol, plus signed `partner-installer` (`nodectl`) | `corp-ais/blockchain-config-helm` | `fork-sim` | [`repos/component-map.md`](./repos/component-map.md#4-blockchain-config-helmpartner-node-partner-installer) |
| [`../node-kube`](../node-kube) | **Individual Kubernetes Deployment Solution (Local / K8s)** — Helm chart converting the single-node Besu + Blockscout + 3x Postgres + Prometheus/Grafana + Traefik ingress stack (`--node`, `--full`, all 15 services) | Local workspace solution | Helm chart (`node-kube`) | [`repos/component-map.md`](./repos/component-map.md#5-node-kube-individual-kubernetes-deployment) |
| [`../node-k3s`](../node-k3s) | **Individual k3s Deployment Solution (On-Prem Production)** — Hardened single-node k3s Helm appliance with MetalLB L2 VIP, private Traefik TLS, Vault, Web3Signer, MinIO, Loki, Alloy, ArgoCD, Prometheus/Grafana, and Blockscout dashboard | Local workspace solution | Helm chart (`node-k3s`) | [`repos/component-map.md`](./repos/component-map.md#6-node-k3s-individual-on-prem-k3s-deployment) |
| [`../carbon-gas`](../carbon-gas) | **Business Terms, Carbon-Gas Economics & FinOps Sizing** — Corrected carbon-based gas fee equations, PCR lifecycle model, 24-month infrastructure cost sizing (`INFRABLOCKCHAIN.md`), and partner tier pricing (`PARTNERNODE.md`) | Local workspace bundle | Reference scripts & reports | [`repos/component-map.md`](./repos/component-map.md#7-carbon-gas-business-terms--economics) |
| [`../firefly`](../firefly) & [`../firefly-ui`](../firefly-ui) | **Enterprise Data Platform (Analytics, Accounting & Audit)** — Hyperledger FireFly core + EVMConnect + Signer + DataExchange + IPFS + Postgres and React UI (`:3101/ui`) for private-chain individual analytics, token pool accounting, and BatchPin auditability | `hyperledger-firefly/firefly` & `hyperledger/firefly-ui` | `main` (with workspace `docker-compose.firefly.yaml` & `../scripts/firefly-*.sh`) | [`repos/component-map.md`](./repos/component-map.md#8-firefly--firefly-ui-enterprise-analytics--audit-platform) |

---

## Baseline Task Board (`Blockchain-core.pdf` + Ecosystem Extensions)

### 1. Core-Blockchain (`../besu-26.10` & `../RustEVM`)
- [x] **CB-01: Precompile primary security** — Enforce `rawInput.copy()` caller-memory aliasing protection, direct-call recipient guard (reject `DELEGATECALL`/`CALLCODE`), and `STATICCALL` write protection across `0x1001`–`0x1006`.
- [x] **CB-02: Customize Transaction pipeline** — Implement `FeeGrantCandidateMarker`, `FeeGrantResolver`, `FeeGrantSettlementHelper`, `FeeGrantFailurePolicy`, `GasPriceStateReader`, zero-balance `eth_estimateGas` bypass, and `nxn_checkFeeGrant` RPC.
- [x] **CB-03: Make customized processor part to extension point** — Extract 16 standalone custom Java classes with zero `.gradle` build edits and 10 narrow upstream hooks; port to `besu-26.10` (`v26.11-ext`) alongside `TopLevelTransactionSupport.creditCoinbase`.
- [ ] **CB-04: Define Governance system** *(In Progress)* — Define on-chain/off-chain governance model for `Ownable` precompile administration (`0x1001`–`0x1006`), QBFT validator contract (`0x1007`), and `GovDashboard` read/write operational controls.
- [ ] **CB-05: Detail of each role, description, limitation** *(In Progress)* — Consolidate precompile owner/granter/grantee/treasury/provider role permissions, runtime constraints, and node role matrices (`bootValidator`, `validator`, `rpc`, `explorer`).
- [ ] **CB-06: FeeGrant Ledger (Optional)** *(Not Started)* — Design and evaluate structured ledger/event indexing for sponsored gas debits, rebates, and period budget resets.
- [ ] **CB-07: Besu 26.11 JDK 25 Verification & RustEVM Differential Parity** *(In Progress)* — Compile/test `besu-26.10` (`v26.11-ext`) under JDK 25 and execute differential state-root parity suites between `besu-26.10` and `RustEVM` (Reth/REVM).

### 2. GasFee and Carbon Adaptation (`../carbon-gas`)
- [x] **GC-01: Review and revise the equation** — Establish canonical formula `gas_price_gwei = operation_fee_rate_gwei + carbon_fee_rate_gwei = OP_gwei * (1 + SCR_decimal)`, separate dynamic execution carbon (`0.000499900 Gwei` at 4 validators / 3s block) from base-power (`~68.962 NXN/year/validator`) and embodied emissions, and publish [`report_model_reference.py`](../carbon-gas/report_model_reference.py).
- [ ] **GC-02: Testing** *(Not Started)* — Execute end-to-end on-chain validation of `GasPrice` (`0x1003`), `RevenueRatio` (`0x1004`), and `TreasuryRegistry` (`0x1005`) using `../smartcontract/scripts` against deployed Chain ID 235 parameters.

### 3. Pricing Model & Partner Node (`../carbon-gas` & `../blockchain-config-helm/partner-node`)
- [x] **PM-01: Role and bundle in package** — Define Access-Only (Tier 1), Business Validator (`BONSAI`), and Enterprise Validator + Archive/RPC (`BONSAI` + `FOREST`) bundles plus `partner-node.sh` modes (`--fullnode`, `--archievenode`, `--fullrpc`, `--archieverpc`).
- [ ] **PM-02: Detail ของสิ่งที่ได้ในแต่ละ package (Package Deliverables)** *(In Progress)* — Finalize SLA, VM/SSD sizing (`256 GiB`–`2 TiB` Premium SSD), self-hosted vs. managed service boundaries, and partner onboarding deliverables.
- [ ] **PM-03: Pricing Model** *(Not Started / Final Sign-off)* — Lock commercial pricing tables, 24-month TCO/ROI calculator baselines, and partner contract schedules.

### 4. DevOps & Deployment Solutions (`../blockchain-config-helm`, `../node-kube`, `../node-k3s`)
- [ ] **DO-01: Design Architecture with full essential Kubernetes service** *(In Progress)* — Complete AKS target design (`AZURE-DEPLOYMENT.md`), local Kubernetes Helm stack (`../node-kube`), and hardened on-prem k3s single-node production stack (`../node-k3s` with MetalLB, Traefik TLS, Vault, Web3Signer, MinIO, Loki, Alloy, ArgoCD).
- [ ] **DO-02: GithubAction workflow** *(Not Started)* — Implement GitHub Actions CI/CD pipelines for Besu 26.11 image build/provenance, RustEVM cargo test/clippy, Helm chart linting (`blockchain-config-helm`, `node-kube`, `node-k3s`), and `partner-node` smoke tests.

### 5. Enterprise Data Platform: Analytics, Accounting & Audit (`../firefly` & `../firefly-ui`)
- [x] **FF-01: Private Chain FireFly Stack & Contract Bootstrap** — Configure `docker-compose.firefly.yaml` (`evmconnect`, `firefly-signer`, `dataexchange-https`, `ipfs`, `postgres`) and automated Chain ID 235 bootstrap scripts (`../scripts/firefly-up.sh`, `deploy-batchpin.mjs`, `seed-dlm.sh`).
- [ ] **FF-02: Enterprise Individual Analytics, Accounting & Audit Workflows** *(In Progress)* — Standardize FireFly UI (`:3101/ui`) and API views for enterprise participant transaction analytics, ERC-20/loyalty token pool accounting, BatchPin immutable audit verification, and fee-grant/revenue-split reconciliation.

---

## Repository Structure

```text
blockchain-tracking/
├── README.md                                  # Executive project dashboard & master task board
├── ROADMAP.md                                 # Phased milestone roadmap & release gates
├── ARCHITECTURE.md                            # End-to-end system & deployment architecture
├── BACKLOG.md                                 # Full issue backlog with IDs, owners, labels & dependencies
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── config.yml                         # Issue template chooser config
│   │   ├── 01-core-blockchain-task.yml        # Besu 26.10 / RustEVM / Precompile issue form
│   │   ├── 02-gasfee-carbon-task.yml          # Carbon-Gas model & economic validation form
│   │   ├── 03-pricing-partner-node-task.yml   # Partner packaging, pricing & installer form
│   │   ├── 04-devops-deployment-task.yml      # Helm / k3s / node-kube / CI-CD form
│   │   └── 05-firefly-data-platform-task.yml  # FireFly analytics, accounting & audit form
│   ├── PULL_REQUEST_TEMPLATE.md               # Cross-repo PR checklist & verification gate
│   ├── labels.yml                             # Canonical GitHub labels for tracks, repos & status
│   └── workflows/
│       └── validate-tracker.yml               # GitHub Actions workflow validating tracker JSON & docs
├── tracks/
│   ├── 01-core-blockchain.md                  # Track 1: Besu 26.10 + RustEVM (Reth/REVM)
│   ├── 02-gasfee-carbon-adaptation.md         # Track 2: Carbon-Gas fee formula & testing
│   ├── 03-pricing-and-partner-node.md         # Track 3: Commercial pricing & partner-node installer
│   ├── 04-devops-and-deployments.md           # Track 4: blockchain-config-helm, node-kube, node-k3s
│   └── 05-enterprise-data-firefly.md          # Track 5: FireFly & FireFly UI analytics/accounting/audit
├── repos/
│   └── component-map.md                       # Deep-dive inventory of all workspace directories & configs
├── data/
│   └── project-tracker.json                   # Machine-readable source of truth (tracks, tasks, repos, milestones)
└── scripts/
    ├── generate-report.py                     # CLI to inspect status, verify workspace paths & regenerate summaries
    └── sync-github-issues.sh                  # Idempotent gh CLI script to create labels, milestones & issues on GitHub
```

---

## Quick Usage

### 1. Inspect Project Status & Verify Workspace Paths
```bash
python3 ./scripts/generate-report.py
```

### 2. Sync Labels, Milestones & Issues to a GitHub Repository
Once you connect a remote GitHub repository (`git remote add origin <url>`) and authenticate `gh`:
```bash
# Dry-run (prints gh commands without executing)
bash ./scripts/sync-github-issues.sh --dry-run

# Live sync to GitHub Issues & Milestones
GH_REPO="bubble-entro/blockchaincore-tracker" bash ./scripts/sync-github-issues.sh --apply
```
