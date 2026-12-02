# Track 02: GasFee & Carbon Adaptation (`carbon-gas`)

- **Track ID:** `TRK-02`
- **PDF Baseline Track:** `GasFee and Carbon adaption` — *"Revise the gas fee formula and adapt to core-blockchain"*
- **PDF Baseline Progress:** `75%`
- **Current Verified Progress:** `75%`
- **Primary Workspace Path:** [`../../carbon-gas`](../../carbon-gas)
- **Key Artifacts:**
  - [`../../carbon-gas/CORRECTED_CARBON_GAS_REPORT.md`](../../carbon-gas/CORRECTED_CARBON_GAS_REPORT.md) — Primary human-readable corrected reference
  - [`../../carbon-gas/report_model_reference.py`](../../carbon-gas/report_model_reference.py) — Executable source of truth for all regenerated tables
  - [`../../carbon-gas/CARBON_GAS_MODEL_TRACE.md`](../../carbon-gas/CARBON_GAS_MODEL_TRACE.md) — Audit trace of original PDF errors and corrections
  - [`../../carbon-gas/IMPLEMENTED_CHAIN_SETTINGS.md`](../../carbon-gas/IMPLEMENTED_CHAIN_SETTINGS.md) — Mapping between deployed Chain ID 235 parameters and the carbon-gas formula
  - [`../../carbon-gas/conclude.md`](../../carbon-gas/conclude.md) — Evolution of the gas price, power, and PCR carbon equations

---

## 1. Canonical Mathematical Model & Chain Alignment

### 1.1 Canonical Gas Price Formula
To prevent unit-mixing errors present in earlier report drafts, the canonical gas price equation is locked as:

```text
gas_price_gwei = operation_fee_rate_gwei + carbon_fee_rate_gwei
```

Or in equivalent multiplier (`SCR`) form:

```text
gas_price_gwei = operation_fee_rate_gwei * (1 + SCR_decimal)
where SCR_decimal = carbon_fee_rate_gwei / operation_fee_rate_gwei
```

- **Operational Fee Rate (`operation_fee_rate_gwei`)**: Normalized per-gas rate derived from monthly infrastructure/O&M cost divided by expected monthly gas throughput:
  ```text
  operation_fee_rate_gwei = (monthly_operating_cost_nxn / expected_monthly_gas_used) * 1e9
  ```
- **Dynamic Execution Carbon Fee Rate (`carbon_fee_rate_gwei`)**: Charged per unit of gas executed across active validators:
  ```text
  carbon_fee_rate_gwei =
    validator_count * k_w_per_gas * block_time_seconds
    * emission_factor_kgco2_per_kwh * NXN_per_kgCO2
    / (3600 * 1000) * 1e9
  ```

### 1.2 Separation of Dynamic Execution Carbon vs. Base-Power & Embodied Carbon (PCR Standard)
Following `PCR_Blockchain.pdf` and `CORRECTED_CARBON_GAS_REPORT.md`:
1. **Dynamic Execution Carbon (`k' * gas`)**: Paid by transaction senders/merchants via `carbon_fee_rate_gwei` and routed to the Carbon Fund / validators via `RevenueRatio` (`0x1004`) and `TreasuryRegistry` (`0x1005`).
2. **Always-On Base Power (`l * c' + h * c''`)**: Approximately **`68.962 NXN/year` per validator** (`~275.848 NXN/year` for 4 validators; `~1,103.392 NXN/year` for 16 validators). Treated as a validator/node obligation unless governance explicitly adopts a throughput-amortized surcharge.
3. **Embodied Lifecycle Emissions**: Server manufacturing carbon amortized over hardware lifespan, tracked at the node/infrastructure level.

### 1.3 Adaptation to Deployed Chain ID 235 (`../blockchain-config-helm`)

| Parameter | Original PDF Benchmark | Deployed Chain ID 235 Value | Impact on Carbon-Gas Adaptation |
| :--- | :---: | :---: | :--- |
| **Active Validators (`validator_count`)** | `16` | **`4`** (`0x1007` validator contract) | Current operational carbon increment is `0.000499900 Gwei` (4 validators, 3s block) vs. `0.003332667 Gwei` (16 validators, 5s block) |
| **Block Period (`block_time_seconds`)** | `5 s` | **`3 s`** (`45 s` empty block period) | Scales per-block execution energy linearly by `3/5` |
| **Block Gas Limit** | `30,000,000` | **`30,000,000`** | Matches corrected full-block benchmark tables |
| **Node CLI `min-gas-price`** | Assumed CLI floor | **`0`** | Economic floor is enforced dynamically on-chain via `GasPrice` precompile (`0x1003`) in `TransactionPool`, not static CLI flags |
| **Currency Symbol** | `NXN` | Backend `NXN` / Frontend `BESU` | Explorer frontend env (`common-frontend.env`) must be aligned to `NXN` |

---

## 2. Task Breakdown (`Blockchain-core.pdf`)

| Task ID | Task Name (`Blockchain-core.pdf`) | Status | Target Repo / Artifacts | Verification & Acceptance Notes |
| :--- | :--- | :---: | :--- | :--- |
| **GC-01** | **Review and revise the equation** | **Completed** | `../carbon-gas/CORRECTED_CARBON_GAS_REPORT.md`, `../carbon-gas/report_model_reference.py`, `../carbon-gas/conclude.md` | All unit inconsistencies resolved: (1) Low-tier annual cloud cost fixed to `THB 63,504` (`USD 147 * 36 * 12`), (2) Table 3.1 block-time series aligned with Table 3.2 one-validator baseline (`0.0002082917 Gwei` at 5s), (3) Loyalty `With MPF -> Burn` (`247,552 gas`) and yearly NXN demand tables regenerated via `report_model_reference.py`, (4) Base-power obligation clarified as `~68.962 NXN/year` per validator. |
| **GC-02** | **Testing** | **Not Started** | `../smartcontract/scripts`, `../besu-26.10`, `../RustEVM`, `../carbon-gas/Blockchain-Core & Precompile Benchmark, Test.pdf` | Configure `GasPrice` (`0x1003`) to `100.000499900 Gwei` (`100_000_499_900 wei` for 4 validators / 3s block) and `RevenueRatio` (`0x1004`) + `TreasuryRegistry` (`0x1005`) on live Chain ID 235; run transaction admission, underpriced rejection, and 4-way settlement verification scripts (`test-gas-price.ts`, `test-revenue-ratio.ts`, `test-all-combined.ts`). |

---

## 3. Verification Commands

```bash
# Regenerate and verify all corrected Carbon-Gas tables
python3 ../carbon-gas/report_model_reference.py

# Run on-chain GasPrice & RevenueRatio integration tests
cd ../smartcontract
npx tsx scripts/init-precompile.ts
npx tsx scripts/test-all-precompiles.ts
npx tsx scripts/test-all-combined.ts
```
