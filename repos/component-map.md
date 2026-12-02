# Workspace Component & Repository Registry

This registry catalogs all repositories and directories tracked by `blockchain-tracking`, their role in the Loaffinity / NXN ecosystem, key configuration files, and how they interoperate.

---

## 1. `../besu-26.10` — Latest Blockchain Core Development

- **Path:** [`../../besu-26.10`](../../besu-26.10)
- **Git Remotes:**
  - `upstream`: `https://github.com/corp-ais/besu-core.git`
  - `origin`: `https://github.com/besu-eth/besu.git`
- **Active Branch:** `v26.11-ext` (ported from `../besu` `v26.9-ext` onto upstream tag `26.11.0`)
- **Toolchain:** Java 25 (JDK 25), Gradle
- **Role:** Authoritative Java execution client and consensus reference for Chain ID 235.
- **Key Documentation & Source Files:**
  - [`../../besu-26.10/CUSTOMIZED-BESU.md`](../../besu-26.10/CUSTOMIZED-BESU.md) — Complete behavioral specification of the 6 stateful precompiles (`0x1001`–`0x1006`) and pipeline hooks.
  - [`../../besu-26.10/CUSTOMIZED-26.11-ext.md`](../../besu-26.10/CUSTOMIZED-26.11-ext.md) — 26.9 -> 26.11 migration matrix and verification checklist.
  - [`../../besu-26.10/docs/custom/UPSTREAM_PATCH_POINTS.md`](../../besu-26.10/docs/custom/UPSTREAM_PATCH_POINTS.md) — Ownership map of the 10 narrow upstream Java hooks.
  - `datatypes/.../CustomPrecompileAddresses.java` — Canonical `0x1001`–`0x1006` address constants.
  - `evm/.../precompile/*PrecompiledContract.java` — Stateful precompile implementations with mandatory `rawInput.copy()`, direct-call recipient guard, and `isStatic` check.
  - `ethereum/core/.../mainnet/{CustomPrecompileRegistrar,FeeGrantCandidateMarker,FeeGrantResolver,FeeGrantSettlementHelper,FeeGrantFailurePolicy}.java` — Core fee-grant and 4-way revenue settlement helpers.

---

## 2. `../RustEVM` — Alternate Reth + REVM Chain

- **Path:** [`../../RustEVM`](../../RustEVM)
- **Git Remote:** `https://github.com/bubcoco/rev-chain.git`
- **Active Branch:** `precompile`
- **Toolchain:** Rust `1.96.0`, Reth `2.11.0`, REVM
- **Role:** Alternate high-performance Rust EVM execution node sharing the exact same genesis parameters (`chainId: 235`, 30M gas limit, Prague fork) and stateful precompile surface (`0x1001`–`0x1006`) as `../besu-26.10`.
- **Key Files:**
  - [`../../RustEVM/README.md`](../../RustEVM/README.md) — Build, Docker Compose, and runtime documentation.
  - [`../../RustEVM/config/genesis.json`](../../RustEVM/config/genesis.json) — Reth-compatible genesis with `terminalTotalDifficultyPassed: true` and preallocated precompile owner `0xf17f52151EbEF6C7334FAD080c5704D77216b732`.
  - [`../../RustEVM/src/`](../../RustEVM/src) — Rust implementations of `NativeMinter`, `AddressRegistry`, `GasPrice`, `RevenueRatio`, `TreasuryRegistry`, `GasFeeGrant`, pool admission hooks, and settlement logic.
  - [`../../RustEVM/start-node.sh`](../../RustEVM/start-node.sh) & [`../../RustEVM/reset.sh`](../../RustEVM/reset.sh) — Lifecycle scripts.

---

## 3. `../blockchain-config-helm` — Network Configuration & Multi-Node Orchestration

- **Path:** [`../../blockchain-config-helm`](../../blockchain-config-helm)
- **Git Remote:** `https://github.com/corp-ais/blockchain-config-helm.git`
- **Active Branch:** `fork-sim`
- **Role:** Central source of truth for network genesis, node role TOML configurations, multi-node Docker Compose simulation, and Azure AKS deployment architecture.
- **Key Files:**
  - [`../../blockchain-config-helm/README.md`](../../blockchain-config-helm/README.md) — 17-service network & Blockscout architecture overview.
  - [`../../blockchain-config-helm/AZURE-DEPLOYMENT.md`](../../blockchain-config-helm/AZURE-DEPLOYMENT.md) — Production AKS architecture (StatefulSets, Premium SSD `managed-premium`, Key Vault CSI, Managed PostgreSQL).
  - [`../../blockchain-config-helm/config/genesis.json`](../../blockchain-config-helm/config/genesis.json) — Chain ID 235 QBFT genesis with 4 validators at `0x1007` and precompile allocations at `0x1001`–`0x1006`.
  - `config/conf_bootValidator.toml`, `config/conf_validator.toml`, `config/conf_rpc.toml`, `config/conf_explorer.toml` — Node role profiles.
  - `docker-compose.yaml`, `docker-compose-local.yaml`, `docker-compose-candidate.yaml` — Multi-node and single-node Compose environments.

---

## 4. `../blockchain-config-helm/partner-node` & `partner-installer` — Partner Config & Installer

- **Paths:**
  - [`../../blockchain-config-helm/partner-node`](../../blockchain-config-helm/partner-node)
  - [`../../blockchain-config-helm/partner-installer`](../../blockchain-config-helm/partner-installer)
- **Role:** Turnkey partner node configuration, key generation, P2P peering, QBFT validator admission request generation, and signed host installation.
- **Key Files:**
  - [`../../blockchain-config-helm/partner-node/README.md`](../../blockchain-config-helm/partner-node/README.md) — Partner quickstart and command reference.
  - [`../../blockchain-config-helm/partner-node/PROTOCOL.md`](../../blockchain-config-helm/partner-node/PROTOCOL.md) — Formal onboarding and QBFT admission protocol specification.
  - [`../../blockchain-config-helm/partner-node/IMPLEMENTATION.md`](../../blockchain-config-helm/partner-node/IMPLEMENTATION.md) — Implementation summary and smoke test matrix (`13/14` passing).
  - [`../../blockchain-config-helm/partner-node/partner-node.sh`](../../blockchain-config-helm/partner-node/partner-node.sh) — CLI supporting `--fullnode`, `--archievenode`, `--fullrpc`, and `--archieverpc`.
  - [`../../blockchain-config-helm/partner-installer/README.md`](../../blockchain-config-helm/partner-installer/README.md) — Signed package builder (`build-network-package.sh`), Linux host installer (`install.sh`), and `nodectl` (`status`, `rewards`, `upgrade`).

---

## 5. `../node-kube` — Individual Kubernetes Deployment Solution

- **Path:** [`../../node-kube`](../../node-kube)
- **Role:** Helm chart packaging an individual single-node Besu QBFT validator/RPC + Blockscout explorer + 3x PostgreSQL + Prometheus/Grafana/Alertmanager stack for Docker Desktop Kubernetes or standard single-node Kubernetes clusters.
- **Key Files:**
  - [`../../node-kube/README.md`](../../node-kube/README.md) — Complete setup, secret creation, Traefik ingress (`*.localhost`), and port-forwarding guide.
  - [`../../node-kube/Chart.yaml`](../../node-kube/Chart.yaml), [`../../node-kube/values.yaml`](../../node-kube/values.yaml), [`../../node-kube/values-docker-desktop.yaml`](../../node-kube/values-docker-desktop.yaml) — Helm chart and ARM/Docker Desktop overrides.
  - [`../../node-kube/start-node.sh`](../../node-kube/start-node.sh), [`../../node-kube/create-secrets.sh`](../../node-kube/create-secrets.sh), [`../../node-kube/setup-ingress.sh`](../../node-kube/setup-ingress.sh), [`../../node-kube/reset-node.sh`](../../node-kube/reset-node.sh) — Operational lifecycle scripts.

---

## 6. `../node-k3s` — Individual On-Prem k3s Production Solution

- **Path:** [`../../node-k3s`](../../node-k3s)
- **Role:** Hardened on-premises k3s Helm chart (implementing Option 2 from `../carbon-gas/Revise Architecture2.html`) with a single Besu validator/RPC `StatefulSet` on local NVMe/Longhorn, MetalLB LAN VIP (`30303` TCP/UDP), private Traefik TLS ingress, HashiCorp Vault, Consensys Web3Signer, MinIO, Loki, Grafana Alloy, ArgoCD, Prometheus/Grafana, and Blockscout.
- **Key Files:**
  - [`../../node-k3s/README.md`](../../node-k3s/README.md) — Production k3s cluster preparation, MetalLB/firewall rules, NVMe storage requirements, TLS secret provisioning, and Web3Signer key setup.
  - [`../../node-k3s/Chart.yaml`](../../node-k3s/Chart.yaml), [`../../node-k3s/values.yaml`](../../node-k3s/values.yaml), [`../../node-k3s/onprem-values.yaml.example`](../../node-k3s/onprem-values.yaml.example) — Chart and on-prem site configuration template.
  - [`../../node-k3s/start-node.sh`](../../node-k3s/start-node.sh) & [`../../node-k3s/scripts/render-secrets.py`](../../node-k3s/scripts/render-secrets.py) — Secure secret rendering and Helm deployment launcher.

---

## 7. `../carbon-gas` — Business Terms, Carbon-Gas Model & FinOps Sizing

- **Path:** [`../../carbon-gas`](../../carbon-gas)
- **Role:** Authoritative source for the Carbon-based Gas Fee Model, PCR lifecycle carbon accounting, 24-month infrastructure cost estimation, and partner node commercial packaging.
- **Key Files:**
  - [`../../carbon-gas/CORRECTED_CARBON_GAS_REPORT.md`](../../carbon-gas/CORRECTED_CARBON_GAS_REPORT.md) — Primary corrected report and benchmark tables.
  - [`../../carbon-gas/report_model_reference.py`](../../carbon-gas/report_model_reference.py) — Executable Python reference model.
  - [`../../carbon-gas/CARBON_GAS_MODEL_TRACE.md`](../../carbon-gas/CARBON_GAS_MODEL_TRACE.md) — Detailed audit of original PDF discrepancies.
  - [`../../carbon-gas/IMPLEMENTED_CHAIN_SETTINGS.md`](../../carbon-gas/IMPLEMENTED_CHAIN_SETTINGS.md) — Alignment of Chain ID 235 (4 validators, 3s block time, 30M gas limit) with the carbon-gas formula.
  - [`../../carbon-gas/INFRABLOCKCHAIN.md`](../../carbon-gas/INFRABLOCKCHAIN.md) — 24-month cloud/SSD cost sizing across 4 stack variants.
  - [`../../carbon-gas/PARTNERNODE.md`](../../carbon-gas/PARTNERNODE.md) — Defensible partner tier pricing (`Access-Only`, `Business`, `Enterprise`).
  - [`../../carbon-gas/conclude.md`](../../carbon-gas/conclude.md) — Thai/English executive synthesis of equation evolution and PCR compliance.

---

## 8. `../firefly` & `../firefly-ui` — Enterprise Data Platform (Analytics, Accounting & Audit)

- **Paths:**
  - [`../../firefly`](../../firefly) (`https://github.com/hyperledger-firefly/firefly.git`)
  - [`../../firefly-ui`](../../firefly-ui) (`https://github.com/hyperledger/firefly-ui`)
  - [`../../scripts`](../../scripts) (Workspace FireFly automation scripts)
- **Role:** Private-chain enterprise data platform enabling individual organization analytics, token pool accounting, and cryptographic `BatchPin` auditability on Chain ID 235.
- **Key Files:**
  - [`../../firefly/docker-compose.firefly.yaml`](../../firefly/docker-compose.firefly.yaml) — Multi-container stack (`firefly-core`, `evmconnect`, `firefly-signer`, `dataexchange-https`, `ipfs`, `postgres`, `chain-ready`).
  - [`../../firefly-ui/script.md`](../../firefly-ui/script.md) — Quickstart commands to launch the chain, FireFly backend, token pool registration, and FireFly UI (`http://127.0.0.1:3101/ui`).
  - `../../scripts/firefly-up.sh`, `../../scripts/deploy-batchpin.mjs`, `../../scripts/firefly-register-contracts.sh`, `../../scripts/firefly-register-identities.sh`, `../../scripts/firefly-register-token-pools.sh`, `../../scripts/seed-dlm.sh`, `../../scripts/verify.sh` — End-to-end provisioning and verification scripts.
