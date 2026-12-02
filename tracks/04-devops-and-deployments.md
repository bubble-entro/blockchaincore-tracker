# Track 04: DevOps, GitOps & Kubernetes Deployment Solutions (`blockchain-config-helm`, `node-kube`, `node-k3s`)

- **Track ID:** `TRK-04`
- **PDF Baseline Track:** `DevOps` — *"Design workflow for GitOps and Kubernetes of Blockchain Development lifecycle"*
- **PDF Baseline Progress:** `25%`
- **Current Verified Progress:** `60%`
- **Primary Workspace Paths:**
  - Multi-Node Network Config & AKS Blueprint: [`../../blockchain-config-helm`](../../blockchain-config-helm) (`AZURE-DEPLOYMENT.md`, `Chart.yaml`, `values.yaml`, `docker-compose.yaml`)
  - Individual Kubernetes Deployment (Docker Desktop / Standard K8s): [`../../node-kube`](../../node-kube) (`Chart.yaml`, `values.yaml`, `values-docker-desktop.yaml`, `start-node.sh`, `setup-ingress.sh`)
  - Individual On-Prem k3s Production Deployment: [`../../node-k3s`](../../node-k3s) (`Chart.yaml`, `values.yaml`, `onprem-values.yaml.example`, `start-node.sh`, `metallb/`)

---

## 1. Deployment Solutions Architecture

### 1.1 Core Network Config & Multi-Node Helm (`../blockchain-config-helm`)
- Owns the canonical chain configuration (`config/genesis.json`, `config/conf_bootValidator.toml`, `config/conf_validator.toml`, `config/conf_rpc.toml`, `config/conf_explorer.toml`, `config/static-nodes.json`).
- Provides the 17-service consortium Docker Compose environment (4 QBFT validators + 1 Forest explorer node + Blockscout frontend/backend/indexer/stats/visualizer/sig-provider/sc-verifier + 2 PostgreSQL databases + Prometheus/Grafana/Alertmanager).
- Defines the enterprise Azure AKS target architecture ([`../../blockchain-config-helm/AZURE-DEPLOYMENT.md`](../../blockchain-config-helm/AZURE-DEPLOYMENT.md)) using `StatefulSet` Besu workloads backed by **Azure Managed Disks (`managed-premium` Premium SSD)**, Pod-Node affinity, Azure Database for PostgreSQL Flexible Server, Azure Key Vault CSI, and Azure Container Registry.

### 1.2 Individual Kubernetes Deployment (`../node-kube`)
- Converts the single-node Besu + Blockscout + observability stack into a self-contained **Helm chart** targeting local Kubernetes (`docker-desktop` or any single-node K8s cluster).
- **Three deployment modes via `./start-node.sh`**:
  - `./start-node.sh --node`: Besu single-node validator/RPC only (`config/genesis-single-node.json`, `config/conf_init-single-node.toml`).
  - `./start-node.sh --full`: Besu + Blockscout databases, backend/indexer, frontend UI, stats, visualizer, sig-provider, and smart-contract-verifier.
  - `./start-node.sh`: Full 15-service stack including `reward-db`, Adminer, Prometheus, Grafana, and Alertmanager.
- **Persistent Ingress & Secret Hygiene**:
  - `./setup-ingress.sh` installs a shared Traefik controller in `node-kube-ingress` routing `explorer.localhost`, `api.localhost`, `stats.localhost`, `visualizer.localhost`, `signatures.localhost`, and `grafana.localhost`.
  - `./create-secrets.sh` parses `.env` files strictly as data (never sourced in bash) and creates Kubernetes Secrets directly without persisting credentials in Helm values.

### 1.3 Individual On-Premises k3s Production Appliance (`../node-k3s`)
- Implements Option 2 from `../carbon-gas/Revise Architecture2.html` as a hardened, production-grade **on-prem k3s Helm stack**:
  - **Blockchain Core**: Single `node1` `StatefulSet` (bootnode, QBFT validator, HTTP/WS RPC) backed by persistent local NVMe (`local-path` or Longhorn `StorageClass` with `Retain` policy; never `emptyDir` or NFS/Blob).
  - **Networking & Edge Security**: MetalLB L2 LAN VIP (`metallb/`) for TCP+UDP `30303` P2P peering with partner CIDR allowlists (`network.partnerCIDRs`) and private Traefik TLS ingress restricted to the authenticated edge reverse proxy (`rpc.proxyCIDRs`).
  - **Key Management & Signing**: HashiCorp **Vault** (TLS-secured) and Consensys **Web3Signer** (isolated transaction signer restricted via `web3signer-client: "true"` NetworkPolicy).
  - **Observability, Storage & GitOps**: Persistent **Prometheus**, **Grafana**, **Loki**, **Grafana Alloy** (pod log collector), **MinIO** (S3-compatible object storage), and pinned official **ArgoCD** chart for GitOps lifecycle management.
  - **Explorer Dashboard**: Full **Blockscout** stack (`explorer`, `api`, `stats`, `visualizer`, `signatures`) served over HTTPS.

---

## 2. Task Breakdown (`Blockchain-core.pdf` + Individual K8s/k3s Deliverables)

| Task ID | Task Name (`Blockchain-core.pdf`) | Status | Target Repo / Artifacts | Verification & Acceptance Notes |
| :--- | :--- | :---: | :--- | :--- |
| **DO-01** | **Design Architecture with full essential kubernetes service** | **In Progress** | `../blockchain-config-helm/AZURE-DEPLOYMENT.md`, `../node-kube`, `../node-k3s` | Individual K8s (`../node-kube`) and on-prem k3s (`../node-k3s` with MetalLB, Traefik TLS, Vault, Web3Signer, MinIO, Loki, Alloy, ArgoCD, Prometheus, Grafana, Blockscout) charts are implemented. Remaining work: align multi-node `../blockchain-config-helm/templates` with `StatefulSet` + Premium SSD (`managed-premium`) per `AZURE-DEPLOYMENT.md` and validate multi-arch (`amd64`/`arm64`) image digests. |
| **DO-02** | **GithubAction workflow** | **Not Started** | `.github/workflows/`, `../besu-26.10`, `../RustEVM`, `../blockchain-config-helm`, `../node-kube`, `../node-k3s` | Build GitHub Actions workflows for: (1) `besu-26.10` JDK 25 Gradle test + Docker image build & `verify-besu-image-provenance.sh`, (2) `RustEVM` Cargo fmt/clippy/test & container build, (3) `helm lint` and `helm template` validation across `blockchain-config-helm`, `node-kube`, and `node-k3s`, and (4) `partner-node` / `partner-installer` smoke tests. |

---

## 3. Verification Commands

```bash
# Validate node-kube Helm chart
helm lint ../node-kube

# Validate node-k3s Helm chart (with example on-prem values)
helm lint ../node-k3s -f ../node-k3s/onprem-values.yaml.example --set services.minio.image=minio/minio:RELEASE.2025-01-20T14-49-07Z

# Validate blockchain-config-helm chart
helm lint ../blockchain-config-helm
```
