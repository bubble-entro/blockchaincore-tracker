# Track 01: Core-Blockchain & Dual-Client Execution (`besu-26.10` + `RustEVM`)

- **Track ID:** `TRK-01`
- **PDF Baseline Track:** `Core-Blockchain` — *"Besu with customize stateful precompile and transaction pipeline"*
- **PDF Baseline Progress:** `75%`
- **Current Verified Progress:** `80%`
- **Primary Repositories:**
  - Latest Besu Core: [`../../besu-26.10`](../../besu-26.10) (branch `v26.11-ext`, upstream `corp-ais/besu-core`, based on `refs/tags/26.11.0`)
  - Active Besu 26.9 Reference: [`../../besu`](../../besu) (branch `v26.9-ext`)
  - Alternate Rust Chain: [`../../RustEVM`](../../RustEVM) (branch `precompile`, remote `bubcoco/rev-chain`, Reth `2.11.0` + REVM)
  - Governance Snapshot UI: [`../../GovDashboard`](../../GovDashboard)
  - External Validation Suites: [`../../smartcontract`](../../smartcontract)

---

## 1. Scope & Architecture Summary

### 1.1 Primary Client: Custom Hyperledger Besu (`../besu-26.10`)
`../besu-26.10` is the latest blockchain core development line, porting the custom NXN extension layer onto **Besu 26.11.0** (`v26.11-ext`).
- **Zero `.gradle` build modifications**: All custom code lives in existing Besu modules (`datatypes`, `evm`, `ethereum/core`, `ethereum/api`, `ethereum/referencetests`).
- **16 Standalone Production Classes**:
  - `CustomPrecompileAddresses.java` (`0x1001`–`0x1006`)
  - 6 Stateful Precompiled Contracts: `NativeMinterPrecompiledContract`, `AddressRegistryPrecompiledContract`, `GasPricePrecompiledContract`, `RevenueRatioPrecompiledContract`, `TreasuryRegistryPrecompiledContract`, `GasFeeGrantPrecompiledContract`
  - Storage & state helpers: `GasFeeGrantStorage`, `GasPriceStateReader`
  - Mainnet pipeline helpers: `CustomPrecompileRegistrar`, `FeeGrantCandidateMarker`, `FeeGrantResolver`, `FeeGrantSettlementHelper`, `FeeGrantFailurePolicy`
  - JSON-RPC preflight: `NxnJsonRpcMethods`, `NxnCheckFeeGrant` (`nxn_checkFeeGrant`)
- **10 Narrow Upstream Hook Files**:
  1. `MainnetPrecompiledContractRegistries.java` — Registers `0x1001`–`0x1006` across all hardforks (`frontier` through `futureEips`).
  2. `MainnetTransactionValidator.java` — Relaxes upfront sender gas-balance check when `FeeGrantCandidateMarker` is active while still enforcing `tx.value <= sender.balance`.
  3. `MainnetTransactionProcessor.java` — Resolves grants, debits/refunds the actual gas payer, updates grant period/total budgets, and branches before `TopLevelTransactionSupport.creditCoinbase(...)` when 4-way `RevenueRatio` distribution is active.
  4. `TransactionInvalidReason.java` — Defines `FEE_GRANT_*` rejection reasons.
  5. `TransactionPool.java` — Enforces dynamic minimum gas price floor from `GasPrice` (`0x1003` slots `2` & `3`) with CLI `--min-gas-price` fallback.
  6. `ProcessingResultTransactionSelector.java` — Classifies transient vs. permanent fee-grant failures via `FeeGrantFailurePolicy`.
  7. `AbstractEstimateGas.java` — Bypasses zero-balance gas upper bound when sender has an active `FeeGrantCandidateMarker`.
  8. `RpcApis.java`, `RpcMethod.java`, `JsonRpcMethodsFactory.java` — Exposes the `NXN` RPC namespace and `nxn_checkFeeGrant`.

### 1.2 Alternate Chain: RustEVM (`../RustEVM` — Reth 2.11.0 + REVM)
`../RustEVM` provides an alternate EVM execution client built on **Reth 2.11.0** (`Rust 1.96.0`) and **REVM**, configured with the exact same network identity and precompile layout:
- **Chain Config (`../RustEVM/config/genesis.json`)**: `chainId: 235`, `30,000,000` gas limit, Prague fork active at genesis, and preallocated accounts `0x1001`–`0x1006` seeded with owner `0xf17f52151EbEF6C7334FAD080c5704D77216b732` in slots `0` (`initialized = 1`) and `1` (`owner`).
- **Rust Precompiles & Hooks (`../RustEVM/src/`)**: Implements all 6 stateful precompiles (`0x1001`–`0x1006`), custom transaction sponsorship settlement, 4-way revenue distribution, and transaction pool admission checks for grant candidates and the `GasPrice` floor.
- **Block Production**: Uses Reth's local development engine (`3s` when transactions are pending, `45s` empty-block heartbeat when idle) matching the QBFT cadence.

---

## 2. Task Breakdown (`Blockchain-core.pdf` + Dual-Client Extensions)

| Task ID | Task Name (`Blockchain-core.pdf`) | Status | Target Repo / Artifacts | Verification & Acceptance Notes |
| :--- | :--- | :---: | :--- | :--- |
| **CB-01** | **Precompile primary security** | **Completed** | `../besu-26.10`, `../besu`, `../RustEVM` | Enforces `final Bytes input = rawInput.copy()` on line 1 of `computePrecompile` (preventing caller-memory aliasing & Bonsai `TrieLogLayer` corruption), direct-call recipient check (`messageFrame.getRecipientAddress().equals(...)` rejecting `DELEGATECALL`/`CALLCODE`), and `isStatic` write rejection across all 6 precompiles. Covered by `CustomPrecompileInputAliasingTest`. |
| **CB-02** | **Customize Transaction pipeline** | **Completed** | `../besu-26.10`, `../besu`, `../RustEVM` | Implements candidate admission (`FeeGrantCandidateMarker`), deterministic scoped-over-wildcard resolution (`FeeGrantResolver`), granter operational floor check (slot `4`), 4-way `RevenueRatio` settlement (`FeeGrantSettlementHelper`), `GasPrice` pool floor (`GasPriceStateReader`), zero-balance `eth_estimateGas`, and `nxn_checkFeeGrant`. |
| **CB-03** | **Make customized processor part to extension point** | **Completed** | `../besu-26.10`, `../besu` | Extracted into 16 standalone helper classes and 10 narrow upstream Java hooks with zero `.gradle` build modifications; ported cleanly to `besu-26.10` (`v26.11-ext`, commit `7a29dbd080`) beside `TopLevelTransactionSupport.creditCoinbase`. |
| **CB-04** | **Define Governance system** | **In Progress** | `../besu-26.10`, `../GovDashboard`, `../blockchain-config-helm` | Define end-to-end governance rules for precompile `Ownable` administration (`0x1001`–`0x1006`), QBFT validator contract (`0x1007`) voting, timelock/multisig policy for `RevenueRatio`/`GasPrice` updates, and transition `../GovDashboard` from read-only preview (verified against both Besu and `rust-evm:local`) to authenticated operator governance. |
| **CB-05** | **Detail of each role, description, limitation** | **In Progress** | `../besu-26.10/CUSTOMIZED-BESU.md`, `../blockchain-config-helm` | Document complete role & capability matrix covering: (a) On-chain roles (`owner`, `granter`, `grantee`, `provider`, `treasury`, `coinbase`), (b) Precompile runtime limitations (e.g., `eth_gasPrice` does not read `0x1003` floor; `0x1002` has no key enumeration; `wildcard` grants have fixed unlimited shape; scoped grants block wildcard fallback even after revocation), and (c) Node roles (`bootValidator`, `validator`, `rpc`, `explorer`). |
| **CB-06** | **FeeGrant Ledger (Optional)** | **Not Started** | `../besu-26.10`, `../firefly` | Optional audit ledger tracking per-transaction sponsored gas debits, granter rebates, and period resets (either via synthetic precompile logs/receipts or off-chain indexing in Blockscout / FireFly). |
| **CB-07** | **Besu 26.11 JDK 25 Build & RustEVM Differential Parity** | **In Progress** | `../besu-26.10`, `../RustEVM`, `../smartcontract` | Run full Gradle verification on `../besu-26.10` with JDK 25 (`:evm:test`, `:ethereum:core:test`, `:ethereum:api:test`, `:ethereum:referencetests:referenceTests`) and run `../smartcontract/scripts/test-all-combined.ts` against both `besu-26.10` and `RustEVM` to verify bit-for-bit state-root parity. |

---

## 3. Verification Commands

```bash
# 1. Besu 26.11 (requires JDK 25)
cd ../besu-26.10
./gradlew :evm:test :ethereum:core:test :ethereum:api:test
./gradlew :ethereum:core:test --tests "*CustomPrecompileInputAliasingTest*" --tests "*MainnetTransactionProcessorFeeGrantIntegrationTest*"
./gradlew :ethereum:referencetests:referenceTests

# 2. RustEVM (requires Rust 1.96.0)
cd ../RustEVM
cargo test
./start-node.sh

# 3. External Precompile & Fee-Grant Validation
cd ../smartcontract
npx tsx scripts/init-precompile.ts --name fee-grant
npx tsx scripts/test-feegrant-impact.ts
npx tsx scripts/test-all-precompiles.ts
```
