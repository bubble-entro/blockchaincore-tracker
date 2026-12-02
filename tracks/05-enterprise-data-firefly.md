# Track 05: Enterprise Data Platform — Analytics, Accounting & Audit (`firefly` + `firefly-ui`)

- **Track ID:** `TRK-05`
- **Track Scope:** Private-chain enterprise data platform for individual participant analytics, token pool accounting, and cryptographic audit trails on Chain ID 235
- **Current Verified Progress:** `70%`
- **Primary Workspace Paths:**
  - Hyperledger FireFly Core & Compose Stack: [`../../firefly`](../../firefly) (`docker-compose.firefly.yaml`, `config/`, `manifest.json`)
  - FireFly Enterprise UI: [`../../firefly-ui`](../../firefly-ui) (`script.md`, `package.json`, `src/`)
  - Orchestration & Registration Scripts: [`../../scripts`](../../scripts) (`firefly-up.sh`, `deploy-batchpin.mjs`, `firefly-register-contracts.sh`, `firefly-register-identities.sh`, `firefly-register-token-pools.sh`, `seed-dlm.sh`, `verify-dlm.mjs`)

---

## 1. Purpose & Enterprise Capabilities

While **Blockscout** (in `../blockchain-config-helm`, `../node-kube`, and `../node-k3s`) serves as the network-wide public/consortium block explorer, **Hyperledger FireFly (`../firefly`)** and **FireFly UI (`../firefly-ui`)** provide the **Enterprise Individual Data Platform** for private-chain participants:

1. **Enterprise Individual Analytics**:
   - Per-organization / per-namespace visibility into blockchain transactions, contract events, off-chain messages, and operation lifecycles.
   - Real-time activity timelines, histograms, and delivery statuses via FireFly UI (`http://127.0.0.1:3101/ui`).
2. **Token Pool & Loyalty Accounting**:
   - Standardized indexing and accounting of ERC-20 / ERC-721 / loyalty point token pools via `../scripts/firefly-register-token-pools.sh`.
   - Tracks mint, burn, transfer, approval, and pocket/balance movements with deterministic link to on-chain transaction receipts and `NativeMinter` (`0x1001`) / `GasFeeGrant` (`0x1006`) operations.
3. **Immutable Enterprise Audit & Compliance (`BatchPin`)**:
   - Deploys and binds the FireFly `BatchPin` contract on Chain ID 235 (`../scripts/deploy-batchpin.mjs`).
   - Anchors off-chain private enterprise documents, invoices, carbon credit retirements, and multi-party workflows (`dataexchange-https` + `ipfs`) to on-chain transaction hashes with full signer provenance (`firefly-signer`).

---

## 2. Architecture & Service Stack (`../firefly/docker-compose.firefly.yaml`)

| Service | Image / Component | Port / Endpoint | Role in Enterprise Data Platform |
| :--- | :--- | :--- | :--- |
| `chain-ready` | `curlimages/curl:8.17.0` | Internal check | Verifies `eth_chainId == 0xeb` (`235`) and non-empty `BatchPin` bytecode before starting connectors |
| `firefly-signer` | `ghcr.io/hyperledger-firefly/signer:v1.2.1` | `:8545` (internal) | Dedicated secp256k1 transaction signer backed by `./secrets` |
| `evmconnect` | `ghcr.io/hyperledger-firefly/evmconnect:v1.5.1` | `:5008` (internal) | Connects FireFly Core to Besu/Reth JSON-RPC, manages transaction submission, receipt confirmation, and event streams |
| `dataexchange-https` | `ghcr.io/hyperledger-firefly/dataexchange-https:v1.4.0` | `:3000` (internal) | Mutual-TLS private off-chain data transfer between enterprise nodes |
| `ipfs` | `ipfs/kubo:v0.43.2` | `:5001` / `:8080` | Content-addressed storage for broadcast payloads and batch pin manifests |
| `postgres` | `postgres:18.7-alpine3.23` | `:5432` (internal) | FireFly Core relational database for indexed events, token pools, operations, and audit trails |
| `firefly-core` | `ghcr.io/hyperledger-firefly/firefly` | `http://127.0.0.1:5000` | Core enterprise orchestration engine & REST/WebSocket API |
| `firefly-ui` | [`../../firefly-ui`](../../firefly-ui) (Node/React) | `http://127.0.0.1:3101/ui` | Enterprise dashboard for individual analytics, accounting, and audit inspection |

---

## 3. Task Breakdown

| Task ID | Task Name | Status | Target Repo / Artifacts | Verification & Acceptance Notes |
| :--- | :--- | :---: | :--- | :--- |
| **FF-01** | **FireFly Private-Chain Stack & Automated Bootstrap on Chain ID 235** | **Completed** | `../firefly/docker-compose.firefly.yaml`, `../scripts/firefly-up.sh`, `../scripts/deploy-batchpin.mjs` | Automated startup verifies Chain ID 235, deploys/verifies `BatchPin`, renders FireFly/EVMConnect/Signer configs, registers contracts/identities/token pools, and seeds DLM test data (`../scripts/seed-dlm.sh`). |
| **FF-02** | **Enterprise Individual Analytics, Token Accounting & Audit Workflows** | **In Progress** | `../firefly-ui`, `../scripts/firefly-register-token-pools.mjs`, `../scripts/verify-dlm.mjs` | Document and validate standard enterprise accounting & audit playbooks: (1) Token pool mint/burn/transfer reconciliation, (2) Custom contract interface & event listener registration for loyalty/settlement contracts, and (3) Exporting verifiable audit proofs linking off-chain records to Chain ID 235 transactions. |
| **FF-03** | **Production Packaging & Partner Enterprise Integration** | **Not Started** | `../firefly`, `../node-k3s`, `../blockchain-config-helm/partner-node` | Provide optional Helm/Compose add-on profile so Enterprise Tier partners (`--fullrpc` / `--archieverpc`) can attach their own dedicated FireFly node + UI for private accounting and audit. |

---

## 4. Verification & Startup Commands

```bash
# 1. Start local Chain ID 235 node and bootstrap FireFly stack
docker compose -f ../blockchain-config-helm/docker-compose-local.yaml up -d besu-node
../scripts/firefly-up.sh

# 2. Register token pools and verify seeded enterprise data
../scripts/firefly-register-token-pools.sh
../scripts/verify.sh

# 3. Launch FireFly UI on http://127.0.0.1:3101/ui
cd ../firefly-ui
npm run start:firefly
```
