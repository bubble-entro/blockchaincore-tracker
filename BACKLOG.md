# Master GitHub Issue Backlog

This backlog maps every task from [`Blockchain-core.pdf`](../Blockchain-core.pdf) and the active workspace components into structured GitHub Issues that can be synced directly via [`scripts/sync-github-issues.sh`](./scripts/sync-github-issues.sh).

---

## Backlog Summary Table

| Issue ID | Track | Title | PDF Status | Current Status | Milestone | Target Component(s) |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **CB-01** | `TRK-01` | Precompile primary security | Completed | `Completed` | `M1` | `../besu-26.10`, `../RustEVM` |
| **CB-02** | `TRK-01` | Customize Transaction pipeline | Completed | `Completed` | `M1` | `../besu-26.10`, `../RustEVM` |
| **CB-03** | `TRK-01` | Make customized processor part to extension point | Completed | `Completed` | `M2` | `../besu-26.10` |
| **CB-04** | `TRK-01` | Define Governance system | In progress | `In progress` | `M3` | `../besu-26.10`, `../GovDashboard`, `../blockchain-config-helm` |
| **CB-05** | `TRK-01` | Detail of each role, description, limitation | In progress | `In progress` | `M2` | `../besu-26.10`, `../blockchain-config-helm` |
| **CB-06** | `TRK-01` | FeeGrant Ledger (Optional) | Not started | `Not started` | `M4` | `../besu-26.10`, `../firefly` |
| **CB-07** | `TRK-01` | Besu 26.11 JDK 25 Verification & RustEVM Differential Parity | In progress | `In progress` | `M2` | `../besu-26.10`, `../RustEVM` |
| **GC-01** | `TRK-02` | Review and revise the equation | Completed | `Completed` | `M1` | `../carbon-gas` |
| **GC-02** | `TRK-02` | Testing (Carbon-Gas & On-Chain Precompile Validation) | Not started | `Not started` | `M3` | `../carbon-gas`, `../besu-26.10`, `../RustEVM` |
| **PM-01** | `TRK-03` | Role and bundle in package | Completed | `Completed` | `M1` | `../carbon-gas`, `../blockchain-config-helm/partner-node` |
| **PM-02** | `TRK-03` | Detail ของสิ่งที่ได้ในแต่ละ package (Package Deliverables) | In progress | `In progress` | `M2` | `../carbon-gas`, `../blockchain-config-helm/partner-node` |
| **PM-03** | `TRK-03` | Pricing Model (Commercial Rate Card & ROI Sign-off) | Not started | `Not started` | `M3` | `../carbon-gas` |
| **DO-01** | `TRK-04` | Design Architecture with full essential kubernetes service | In progress | `In progress` | `M2` | `../blockchain-config-helm`, `../node-kube`, `../node-k3s` |
| **DO-02** | `TRK-04` | GithubAction workflow | Not started | `Not started` | `M3` | `../besu-26.10`, `../RustEVM`, `../blockchain-config-helm`, `../node-kube`, `../node-k3s` |
| **FF-01** | `TRK-05` | FireFly & FireFly-UI Private-Chain Bootstrap on Chain ID 235 | Completed | `Completed` | `M2` | `../firefly`, `../firefly-ui`, `../scripts` |
| **FF-02** | `TRK-05` | Enterprise Individual Analytics, Token Pool Accounting & BatchPin Audit Workflows | In progress | `In progress` | `M2` | `../firefly`, `../firefly-ui` |

---

## Active & Upcoming Issue Specifications

### `CB-04`: Define Governance system
- **Labels:** `track:core-blockchain`, `repo:besu-26.10`, `status:in-progress`
- **Deliverables:**
  1. Specify governance model for `Ownable` precompiles (`0x1001`–`0x1006`) seeded with owner `0xf17f52151EbEF6C7334FAD080c5704D77216b732`.
  2. Document QBFT validator contract (`0x0000000000000000000000000000000000001007`) voting workflow for adding/removing partner validators.
  3. Define authentication and transaction-signing architecture (Web3Signer / multisig) for `../GovDashboard` beyond its current local read-only snapshot preview.

### `CB-05`: Detail of each role, description, limitation
- **Labels:** `track:core-blockchain`, `repo:besu-26.10`, `repo:blockchain-config-helm`, `status:in-progress`
- **Deliverables:**
  1. On-chain actors (`owner`, `granter`, `grantee`, `coinbase`, `provider`, `treasury`) and exact precompile capability/limitation boundaries from `../besu-26.10/CUSTOMIZED-BESU.md`.
  2. Infrastructure node roles (`bootValidator`, `validator`, `rpc`, `explorer`) and partner profiles (`--fullnode`, `--archievenode`, `--fullrpc`, `--archieverpc`).

### `CB-07`: Besu 26.11 JDK 25 Verification & RustEVM Differential Parity
- **Labels:** `track:core-blockchain`, `repo:besu-26.10`, `repo:RustEVM`, `status:in-progress`
- **Deliverables:**
  1. Execute Gradle compilation and test suites (`:evm:test`, `:ethereum:core:test`, `:ethereum:api:test`, `:ethereum:referencetests:referenceTests`) on `../besu-26.10` (`v26.11-ext`) using JDK 25.
  2. Run `../smartcontract/scripts/test-all-combined.ts` against both `../besu-26.10` and `../RustEVM` (`reth 2.11.0`) to confirm identical state roots, gas usage, and receipts.

### `GC-02`: Testing (Carbon-Gas & On-Chain Precompile Validation)
- **Labels:** `track:gasfee-carbon`, `repo:carbon-gas`, `repo:besu-26.10`, `status:not-started`
- **Deliverables:**
  1. Configure `GasPrice` (`0x1003`) with deployed Chain ID 235 parameters (`4` validators, `3s` block time, `OP = 100 Gwei`, dynamic carbon increment `0.000499900 Gwei` → `100,000,499,900 wei`).
  2. Configure `RevenueRatio` (`0x1004`) and `TreasuryRegistry` (`0x1005`) to route the carbon/treasury and provider shares on registered target contracts.
  3. Record benchmark test outputs and verify against `../carbon-gas/report_model_reference.py`.

### `PM-02` & `PM-03`: Package Deliverables & Commercial Pricing Model
- **Labels:** `track:pricing-partner-node`, `repo:carbon-gas`, `repo:partner-node`
- **Deliverables:**
  1. Complete Thai/English package deliverable matrices (`Detail ของสิ่งที่ได้ในแต่ละ package`) across `Access-Only`, `Business (BONSAI)`, and `Enterprise (BONSAI + FOREST)`.
  2. Lock final commercial pricing and ROI payback tables in `../carbon-gas/PARTNERNODE.md` and `../carbon-gas/blockchain_node_calculator_corrected.html`.

### `DO-01` & `DO-02`: Kubernetes Services Architecture & GitHub Actions CI/CD
- **Labels:** `track:devops-deployment`, `repo:blockchain-config-helm`, `repo:node-kube`, `repo:node-k3s`
- **Deliverables:**
  1. Complete verification of `../node-kube` (local K8s), `../node-k3s` (on-prem k3s with MetalLB, Traefik TLS, Vault, Web3Signer, MinIO, Loki, Alloy, ArgoCD), and `../blockchain-config-helm` (multi-node AKS with Premium SSD `StatefulSet`).
  2. Add GitHub Actions workflows for automated builds, unit/reference tests, Helm chart linting, and `partner-node` smoke tests.

### `FF-02`: Enterprise Individual Analytics, Token Pool Accounting & BatchPin Audit Workflows
- **Labels:** `track:enterprise-data-firefly`, `repo:firefly`, `status:in-progress`
- **Deliverables:**
  1. Validate end-to-end enterprise accounting and audit flows on `../firefly` (`:5000`) and `../firefly-ui` (`:3101/ui`) over Chain ID 235.
  2. Document operational runbooks for participant token pool reconciliation (`../scripts/firefly-register-token-pools.sh`) and `BatchPin` audit proof verification (`../scripts/verify.sh`).
