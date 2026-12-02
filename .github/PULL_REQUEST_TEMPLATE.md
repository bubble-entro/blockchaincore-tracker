## Summary

- **Track:** `TRK-01 Core-Blockchain` | `TRK-02 GasFee & Carbon` | `TRK-03 Pricing & Partner Node` | `TRK-04 DevOps & Deployments` | `TRK-05 FireFly Data Platform`
- **Task ID(s):** `CB-XX` / `GC-XX` / `PM-XX` / `DO-XX` / `FF-XX`
- **Target Workspace Component(s):**
  - [ ] `../besu-26.10` (Besu 26.11-ext)
  - [ ] `../RustEVM` (Reth 2.11.0 + REVM)
  - [ ] `../blockchain-config-helm`
  - [ ] `../blockchain-config-helm/partner-node` or `partner-installer`
  - [ ] `../node-kube`
  - [ ] `../node-k3s`
  - [ ] `../carbon-gas`
  - [ ] `../firefly` / `../firefly-ui`
  - [ ] `./blockchain-tracking` (Project Tracker Docs / Data)

## Changes Made

-

## Verification & Guardrail Checklist

- [ ] Updated `data/project-tracker.json` and ran `python3 ./scripts/generate-report.py --check`
- [ ] If touching precompiles (`0x1001`–`0x1006`): verified `rawInput.copy()`, direct-call recipient guard (`DELEGATECALL`/`CALLCODE` rejection), `STATICCALL` protection, and Besu ↔ RustEVM parity
- [ ] If touching `carbon-gas`: verified arithmetic via `python3 ../carbon-gas/report_model_reference.py`
- [ ] If touching Helm / K8s (`blockchain-config-helm`, `node-kube`, `node-k3s`): verified `StatefulSet` block/NVMe storage (no `emptyDir` or Blob CSI for Besu) and secret externalization
