# Project Roadmap & Release Milestones

This roadmap aligns the tracks and tasks from [`Blockchain-core.pdf`](../Blockchain-core.pdf) with the active repositories in the workspace.

---

## Milestone Overview

```mermaid
gantt
    title Loaffinity / NXN Blockchain Delivery Roadmap
    dateFormat  YYYY-MM-DD
    section M1: Core & Carbon Foundation
    Precompile Security & Tx Pipeline (Besu 26.9/26.11) :done, m1a, 2026-08-01, 2026-10-31
    Carbon-Gas Equation Revision & PCR Alignment        :done, m1b, 2026-09-01, 2026-11-15
    Partner Node CLI & Roles (partner-node.sh)          :done, m1c, 2026-09-15, 2026-10-15
    section M2: Dual-Client & Individual K8s
    Besu 26.11 Port (besu-26.10 v26.11-ext)             :active, m2a, 2026-11-01, 2026-12-15
    RustEVM (Reth 2.11 + REVM) Precompile Port          :active, m2b, 2026-11-01, 2026-12-20
    Individual Deployments (node-kube & node-k3s)       :active, m2c, 2026-11-10, 2026-12-20
    FireFly & FireFly-UI Enterprise Data Platform       :active, m2d, 2026-11-20, 2026-12-25
    section M3: Validation, Pricing & CI/CD
    Carbon-Gas & Precompile E2E On-Chain Testing        :m3a, 2026-12-05, 2027-01-10
    Governance System & Role/Package Specification      :m3b, 2026-12-05, 2027-01-15
    Commercial Pricing Model Sign-off                   :m3c, 2026-12-10, 2027-01-15
    GitHub Actions CI/CD & GitOps Workflows             :m3d, 2026-12-10, 2027-01-20
    section M4: Production Rollout & Optional Ledger
    Shadow/Mixed-Client Parity & AKS/On-Prem Cutover    :m4a, 2027-01-15, 2027-02-15
    FeeGrant Ledger & Enterprise Audit Reporting        :m4b, 2027-01-20, 2027-02-28
```

---

## Milestone Gates & Deliverables

### Milestone 1: Protocol & Economic Foundation *(Completed)*
- **Core-Blockchain**:
  - [x] Precompile primary security (`rawInput.copy()`, `DELEGATECALL`/`CALLCODE` rejection, `STATICCALL` protection).
  - [x] Customized transaction pipeline (`GasFeeGrant` resolution/settlement, `RevenueRatio` 4-way split, `GasPrice` pool floor).
  - [x] Standalone extension-point architecture (16 custom classes, 10 upstream hooks, zero `.gradle` edits).
- **GasFee & Carbon Adaptation**:
  - [x] Revised canonical equation (`gas_price_gwei = OP_gwei + carbon_fee_gwei = OP_gwei * (1 + SCR_decimal)`) and corrected benchmark tables (`../carbon-gas/CORRECTED_CARBON_GAS_REPORT.md`).
- **Pricing Model & Partner Node**:
  - [x] Partner role and bundle structure (`Access-Only`, `Business`, `Enterprise`) and `partner-node.sh` 4-mode CLI.

### Milestone 2: Dual-Client Core, Individual K8s/k3s & FireFly Data Platform *(In Progress — Current Focus)*
- **Core-Blockchain (`../besu-26.10` & `../RustEVM`)**:
  - [x] Port custom extension layer to Besu `26.11.0` (`v26.11-ext` in `../besu-26.10`).
  - [x] Implement alternate Reth `2.11.0` + REVM execution chain (`../RustEVM`) with identical genesis (`chainId: 235`) and precompiles `0x1001`–`0x1006`.
  - [ ] Complete JDK 25 Gradle compile/test verification on `../besu-26.10` and Besu ↔ RustEVM differential parity tests.
  - [ ] Finalize Governance system definition and Role/Limitation specifications.
- **DevOps & Individual Deployments (`../blockchain-config-helm`, `../node-kube`, `../node-k3s`)**:
  - [x] Deliver `../node-kube` Helm chart for local/individual Kubernetes deployment.
  - [x] Deliver `../node-k3s` hardened on-prem k3s Helm chart with MetalLB, Traefik TLS, Vault, Web3Signer, MinIO, Loki, Alloy, ArgoCD, and Blockscout.
  - [ ] Complete production readiness verification across multi-node AKS (`AZURE-DEPLOYMENT.md`) and single-node k3s (`../node-k3s`).
- **Enterprise Data Platform (`../firefly` & `../firefly-ui`)**:
  - [x] Stand up Hyperledger FireFly + FireFly UI connected to Chain ID 235 with automated `BatchPin`, contract, identity, and token pool registration (`../scripts/firefly-*.sh`).
  - [ ] Standardize enterprise individual analytics, token accounting, and audit workflows in FireFly UI.

### Milestone 3: E2E Economic Testing, Commercial Pricing Sign-off & GitHub Actions CI/CD *(Next Gate)*
- **GasFee & Carbon Adaptation**:
  - [ ] Execute on-chain parameter & load testing for `GasPrice` (`0x1003`) and `RevenueRatio` (`0x1004`) under the 4-validator / 3s block configuration (`0.000499900 Gwei` dynamic carbon increment).
- **Pricing Model**:
  - [ ] Complete detailed package deliverables (`Detail ของสิ่งที่ได้ในแต่ละ package`) and lock the commercial `Pricing Model` for partner sales.
- **DevOps**:
  - [ ] Implement GitHub Actions workflows for automated builds, tests, image provenance checks, and Helm chart validation.

### Milestone 4: Optional Extensions & Production Governance *(Planned)*
- **Core-Blockchain & Enterprise Audit**:
  - [ ] Evaluate and implement `FeeGrant Ledger (Optional)` (either on-chain event/storage ledger or indexed via FireFly/Blockscout for enterprise sponsorship accounting).
  - [ ] Transition `GovDashboard` from local read-only preview to authenticated governance workflow with Web3Signer/multisig integration.
