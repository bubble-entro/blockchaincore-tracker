# Loaffinity / NXN Ecosystem Architecture

This document connects every repository and deployment solution in the workspace into one coherent system architecture across **Execution Clients**, **Network & Deployment Topologies**, **Business & Carbon-Gas Economics**, **Partner Onboarding**, and **Enterprise Data / Audit (FireFly)**.

---

## 1. End-to-End Layered Architecture

```mermaid
flowchart TB
    subgraph BusinessLayer["1. Business Terms & Carbon-Gas Economics (../carbon-gas)"]
        CGFormula["Carbon-Gas Formula<br/>gas_price = OP + CarbonFee<br/>OP * (1 + SCR_decimal)"]
        PCRModel["PCR Lifecycle Accounting<br/>Dynamic Execution vs Base Power (~68.96 NXN/yr)<br/>& Embodied Emissions"]
        PricingTiers["Partner & Infra Pricing<br/>Access-Only | Business (BONSAI) | Enterprise (BONSAI+FOREST)"]
    end

    subgraph ExecutionLayer["2. Dual-Client EVM Execution Core (Chain ID: 235, Prague, 30M Gas)"]
        subgraph BesuCore["Primary Client: ../besu-26.10 (v26.11-ext)"]
            BesuHooks["10 Narrow Upstream Java Hooks<br/>Validator, Processor, TxPool, EstimateGas, NXN RPC"]
            BesuPrecompiles["16 Standalone Custom Classes<br/>0x1001 NativeMinter | 0x1002 AddressRegistry<br/>0x1003 GasPrice | 0x1004 RevenueRatio<br/>0x1005 TreasuryRegistry | 0x1006 GasFeeGrant"]
        end

        subgraph RustCore["Alternate Client: ../RustEVM (Reth 2.11.0 + REVM)"]
            RethNode["Reth Node SDK + Custom Pool Validator"]
            RevmPrecompiles["REVM Stateful Precompiles & Settlement<br/>0x1001–0x1006 Same Genesis & Storage Slots"]
        end
    end

    subgraph DeploymentLayer["3. Config, Orchestration & Individual Deployment Solutions"]
        HelmCore["../blockchain-config-helm<br/>Multi-Node QBFT Config (genesis.json, TOMLs)<br/>Docker Compose (17 svcs) & Azure AKS Target"]
        NodeKube["../node-kube<br/>Individual K8s Deployment (Docker Desktop / Standard K8s)<br/>Besu + Blockscout + 3x Postgres + Monitoring + Traefik"]
        NodeK3s["../node-k3s<br/>Individual On-Prem k3s Production Appliance<br/>Besu + MetalLB + Traefik TLS + Vault + Web3Signer<br/>+ MinIO + Loki + Alloy + ArgoCD + Blockscout"]
        PartnerNode["../blockchain-config-helm/partner-node & partner-installer<br/>Self-Hosted Partner CLI (partner-node.sh / nodectl)<br/>--fullnode | --archievenode | --fullrpc | --archieverpc"]
    end

    subgraph DataPlatformLayer["4. Enterprise Data Platform: Analytics, Accounting & Audit"]
        FireFlyCore["../firefly (Hyperledger FireFly SuperNode)<br/>evmconnect + firefly-signer + dataexchange-https<br/>+ IPFS + PostgreSQL + BatchPin Contract"]
        FireFlyUI["../firefly-ui (:3101/ui)<br/>Individual Enterprise Analytics, Token Pool Accounting,<br/>Off-Chain/On-Chain Audit Trail & Compliance"]
        GovDash["../GovDashboard<br/>Block-Pinned Precompile Governance Snapshot UI"]
    end

    CGFormula --> BesuPrecompiles
    CGFormula --> RevmPrecompiles
    PricingTiers --> PartnerNode
    PricingTiers --> HelmCore

    BesuCore --> HelmCore
    BesuCore --> NodeKube
    BesuCore --> NodeK3s
    BesuCore --> PartnerNode
    RustCore -. "Identical Genesis & Precompile Spec" .-> HelmCore

    HelmCore --> FireFlyCore
    NodeKube --> FireFlyCore
    NodeK3s --> FireFlyCore
    FireFlyCore --> FireFlyUI
    BesuCore --> GovDash
    RustCore --> GovDash
```

---

## 2. Shared Chain Specification (`Chain ID: 235`)

Both [`../besu-26.10`](../besu-26.10) and [`../RustEVM`](../RustEVM) target the same core chain specification defined in [`../blockchain-config-helm/config/genesis.json`](../blockchain-config-helm/config/genesis.json):

| Parameter | Canonical Value | Notes |
| :--- | :--- | :--- |
| **Chain ID** | `235` (`0xeb`) | Shared across Besu, RustEVM, Blockscout, and FireFly |
| **Consensus (Production)** | `QBFT` (`blockperiodseconds = 3`, `xemptyblockperiodseconds = 45`) | Contract-based validator selection at `0x0000000000000000000000000000000000001007` (4 initial validators) |
| **Consensus (Local Dev / RustEVM)** | Reth local dev engine (`3s` active / `45s` idle heartbeat) | Matches production block cadence for single-node dev & parity testing |
| **Block Gas Limit** | `30,000,000` | Matches corrected carbon-gas benchmark assumptions |
| **EVM Hardforks** | `Frontier` → `London` at block `0`; `Shanghai`, `Cancun`, `Prague` at time `0` | Includes EIP-4788, EIP-2935, EIP-7002, EIP-7251 system contracts |
| **Default Precompile Owner** | `0xf17f52151EbEF6C7334FAD080c5704D77216b732` | Pre-seeded in slots `0` (`initialized = 1`) and `1` (`owner`) across `0x1001`–`0x1006` |

---

## 3. Stateful Precompile Architecture (`0x1001`–`0x1006`)

| Address | Name | Primary Purpose | Besu (`../besu-26.10`) | RustEVM (`../RustEVM`) |
| :--- | :--- | :--- | :--- | :--- |
| `0x0000000000000000000000000000000000001001` | **NativeMinter** | Owner-gated native coin minting & total minted supply tracking (slot `2`) | `NativeMinterPrecompiledContract.java` | `src/precompiles/native_minter.rs` |
| `0x0000000000000000000000000000000000001002` | **AddressRegistry** | Owner-managed address allowlist & 32-byte metadata discovery | `AddressRegistryPrecompiledContract.java` | `src/precompiles/address_registry.rs` |
| `0x0000000000000000000000000000000000001003` | **GasPrice** | Dynamic network-wide minimum gas price floor (slot `2` status, slot `3` floor) enforced at tx pool admission | `GasPricePrecompiledContract.java` + `GasPriceStateReader.java` | `src/precompiles/gas_price.rs` + pool validator |
| `0x0000000000000000000000000000000000001004` | **RevenueRatio** | Per-contract opt-in 4-way gas fee distribution (`sender`, `coinbase`, `provider`, `treasury` summing to `100`) | `RevenueRatioPrecompiledContract.java` + `FeeGrantSettlementHelper.java` | `src/precompiles/revenue_ratio.rs` + settlement hook |
| `0x0000000000000000000000000000000000001005` | **TreasuryRegistry** | Global payout destination registry (`treasuryAt` slot `2`, `providerAt` slot `3`) | `TreasuryRegistryPrecompiledContract.java` | `src/precompiles/treasury_registry.rs` |
| `0x0000000000000000000000000000000000001006` | **GasFeeGrant** | Scoped & wildcard gas fee sponsorship with period/total budgets, expiry, granter min-balance guard (slot `4`), zero-balance `eth_estimateGas`, and `nxn_checkFeeGrant` | `GasFeeGrantPrecompiledContract.java` + `FeeGrantResolver.java` | `src/precompiles/gas_fee_grant.rs` + tx processor hooks |

---

## 4. Deployment Solutions Comparison

| Solution | Workspace Path | Target Environment | Key Characteristics |
| :--- | :--- | :--- | :--- |
| **Multi-Node Consortium & AKS** | [`../blockchain-config-helm`](../blockchain-config-helm) | Consortium Docker Compose (17 services) & Azure AKS | 4 QBFT validators + 1 Forest explorer node + Full Blockscout stack + Prometheus/Grafana/Alertmanager; AKS blueprint uses StatefulSets + Premium SSD + Key Vault + Managed PostgreSQL |
| **Individual Kubernetes Node** | [`../node-kube`](../node-kube) | Docker Desktop Kubernetes / Standard single-node K8s | Helm chart with `--node` (Besu only), `--full` (Besu + Blockscout), or all 15 services; shared Traefik ingress (`*.localhost`) and Secret rendering (`create-secrets.sh`) |
| **Individual On-Prem k3s Appliance** | [`../node-k3s`](../node-k3s) | On-Premises Production k3s Server(s) | Hardened single-node QBFT validator/RPC on local NVMe (`local-path`/Longhorn), MetalLB L2 VIP (`30303` TCP/UDP), private Traefik TLS, HashiCorp Vault, Consensys Web3Signer, MinIO, Loki, Alloy, ArgoCD, Prometheus/Grafana, and Blockscout |
| **Partner Node Package & Installer** | [`../blockchain-config-helm/partner-node`](../blockchain-config-helm/partner-node) & [`../blockchain-config-helm/partner-installer`](../blockchain-config-helm/partner-installer) | Partner-Hosted Cloud VM or On-Prem Host | `partner-node.sh` (`--fullnode`, `--archievenode`, `--fullrpc`, `--archieverpc`) with local key generation & QBFT admission workflow; `partner-installer` adds OpenSSL-signed network packages and `nodectl` lifecycle/upgrade/rewards management |

---

## 5. Enterprise Data Platform (`../firefly` & `../firefly-ui`)

For enterprise participants requiring **individual analytics, accounting, and auditability** on the private chain:

- **Hyperledger FireFly Core (`../firefly`)**: Orchestrates on-chain and off-chain enterprise workflows over Chain ID 235 using:
  - `evmconnect` (`ghcr.io/hyperledger-firefly/evmconnect:v1.5.1`) connected to the Besu/Reth JSON-RPC endpoint
  - `firefly-signer` (`ghcr.io/hyperledger-firefly/signer:v1.2.1`) for isolated transaction signing
  - `dataexchange-https` (`v1.4.0`) and `ipfs` (`kubo:v0.43.2`) for private off-chain payload exchange and content-addressed pinning
  - `postgres` (`postgres:18.7-alpine3.23`) for indexed enterprise events, messages, operations, and token transfers
  - `BatchPin` smart contract deployed on Chain ID 235 via `../scripts/deploy-batchpin.mjs`
- **FireFly UI (`../firefly-ui`)**: Served at `http://127.0.0.1:3101/ui` (`npm run start:firefly`), providing:
  - **Individual Enterprise Analytics**: Activity timelines, message/transaction throughput, contract listener events, and network topology per organization/namespace
  - **Token Pool Accounting**: Mint, burn, transfer, and balance tracking across registered ERC-20 / loyalty token pools (`../scripts/firefly-register-token-pools.sh`)
  - **Audit & Compliance**: Cryptographic verification linking off-chain enterprise documents/messages to on-chain `BatchPin` transaction hashes, timestamps, and signer identities
