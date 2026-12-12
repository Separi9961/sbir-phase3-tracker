# Phase III Ingestion, Deduplication & UEI Matching Audit (2018–2026)

- **Run date:** `2026-12-12`
- **Locked DoD SBIR/STTR cohort:** `data/processed/dod_sbir_entities_2018_2026.parquet` (**5,624** unique UEIs: **3,559** Phase II firms, **2,065** Phase I-only firms)
- **Matched awards output:** `data/processed/matched_phase3_awards_2018_2026.parquet` (**6,320** records)
- **Firm rollup output:** `data/processed/firm_phase3_rollup_2018_2026.parquet` (**5,624** cohort UEIs)

> **Scope Note on FPDS `SR3` Cohort Querying:** Per the >25,000-row guardrail (`RESEARCH:SR3` 2018–2026 had `last_start = 36,030`, ~36,031–36,040 transactions nationally), FPDS `SR3` was queried via 141 `VENDOR_UEI` `OR`-batches across all **5,624** locked DoD SBIR UEIs (`data/raw/fpds_sr3_cohort_2018_2026_2026-12-12.jsonl`). Track A (USAspending `'Phase III'`, all federal agencies) and FPDS `ST3` (all agencies/firms) remain full-universe pulls.

## 1. Pipeline Stage & Row Accounting (Dropped = 0)

| Pipeline Stage | Count | Share / Notes |
|---|---:|---|
| **Track A — USAspending Raw CSV (`keywords=['Phase III']`, all agencies)** | **2,790** | Raw cached CSV (`usaspending_phase3_all_agencies_2026-12-12.csv`) |
| Track A Excluded: explicit Phase I/II `research_code` (`SR2`=39, `SR1`=7, `ST2`=2, `ST1`=2) | 50 | Verified non-Phase-III false positives |
| Track A Excluded: blank `research_code` failing strict `SBIR/STTR + Phase III` desc | 661 | Non-SBIR/non-Phase-III description hits |
| Track A Retained Phase III awards (`SR3/ST3` or strict desc) | 2,079 | Includes 90 flagged `ambiguous_multi_phase_desc` |
| **Track B — FPDS `ST3` (all agencies, 2018–2026, refreshed `<IDV>`)** | **3,922** | Transactions (`0` `unknown` record kinds remaining) |
| **Track B — FPDS `SR3` (cohort 5,624 UEIs, 2018–2026)** | **26,357** | Transactions (`0` anomalous research codes, `0` out-of-range dates) |
| Track B Exact duplicate transactions removed | 827 | Deduplicated on `(agency, piid, parent_piid, mod, tx, research)` |
| **Track B Deduplicated Award-Level Records** | **6,557** | Composite key `(agency_id, piid, parent_piid_or_NONE)` |
| **Merged Phase III Pool (Track A ∪ Track B)** | **7,094** | Overlap (both tracks): 1,542; Track A only: 537; Track B only: 5,015 |
| **Primary Matched — DoD Phase II Cohort UEIs** | **5,812** | Across **976 / 3,559** Phase II firms (27.42%) |
| **Primary Matched — DoD Phase I-only Cohort UEIs** | **508** | Across **147 / 2,065** Phase I-only firms (7.12%) |
| Secondary Audit Only — `ultimateParentUEI` match (excluded from primary) | 8 | Potential M&A / subsidiary relationships |
| Unmatched External Firms (from Track A + FPDS `ST3`) | 766 | Non-cohort recipients |
| Silently Dropped Rows | **0** | Full accounting verified |

## 2. IDV vs. Contract/Order Verification & Net Federal Obligations

- **Empirical FPDS `<IDV>` / `<OtherTransactionIDV>` transaction audit (Track B):** 2,501 IDV transactions found; **56** carried non-zero `obligatedAmount` (sum = $66,426,752.23).
- **Primary-matched breakdown by vehicle class:** **5,799** contracts/delivery orders (`<award>` / `<OtherTransactionAward>`) vs. **521** IDV base vehicles (`is_idv=True`).
- **Net Federal Obligations (Primary Matched Contracts/Orders, excl. IDV headers):** **$21,680,656,488.15** (IDV headers separately: $66,426,752.23).
- **Negative de-obligation modifications preserved:** **1,544** negative FPDS transaction modifications across **1,098** matched contracts/orders; **143** matched contracts/orders have net negative obligations.

## 3. Confidence Tier Breakdown & `description-matched` Spot-Check

| Confidence Tier | All Primary Matched (incl. IDVs) | Share | Contracts/Orders Only | Net Federal Obligations (Contracts/Orders) |
|---|---:|---:|---:|---:|
| `both` | 1,413 | 22.36% | 1,258 | $4,507,999,134.07 |
| `FPDS-coded` | 4,766 | 75.41% | 4,431 | $16,868,298,505.94 |
| `description-matched` | 141 | 2.23% | 110 | $304,358,848.14 |
| **Total** | **6,320** | **100.00%** | **5,799** | **$21,680,656,488.15** |

- **Multi-phase description ambiguity flag (`ambiguous_multi_phase_desc`):** 84 of 6,320 matched awards (3 within `description-matched` only) also mention `Phase I` or `Phase II` in their text.

### 5 Random Sample Descriptions from `description-matched` Only

| PIID | Agency | UEI | Ambiguous Flag | Description |
|---|---|---|---|---|
| `FA857123C0045` | Department of Defense | `YSC7Q9EN6JD5` | `False` | SBIR PHASE III REQUIREMENT ARISING UNDER AF221-D010, AI FOR THE DEPOT: USING ETAR FOR DIGITAL HEALTH RECORDS |
| `FA930424C5001` | Department of Defense | `CMZ6LMJZAMS3` | `False` | POINTLESS PROJECT SOFTWARE SMALL BUSINESS INNOVATIVE RESEARCH SBIR PHASE III |
| `FA857126C0015` | Department of Defense | `KHWVC5G6RNJ1` | `False` | THIS IS A SBIR PHASE III REQUIREMENT UNDER SBIR TOPIC AF193-D001, VIRTUAL PAINTER TRAINING, GETTING INSTRUCTORS TO LEAD THE VIRTUAL REALITY PAINTER TRAINING SYSTEM. |
| `0004` | Department of Defense | `DXQNDRLMNY25` | `False` | HIGH MOBILITY MULTIPURPOSE WHEELED VEHICLE LIGHTWEIGHT COMPONENTS FOR UNITED STATES SPECIAL OPERATIONS COMMAND GROUND MOBILITY VEHICLES UNDER THE SMALL BUSINESS INNOVATION RESEARCH PHASE III PROGRAM. REMANUFACTURE ENGINE |
| `FA302025F0087` | Department of Defense | `LKSQDN67ZLL6` | `False` | SBIR PHASE III IDIQ THAT WILL PROVIDE VIRTUAL REALITY CONTENT CREATION, TRAINING AND ASSESSMENT TOOL FOR THE DOD AS WELL AS RAPID CONTENT CREATION, PLAYBACK AND ANALYTICS. |

## 4. DoD vs. Interagency Crossover & OTA (`-9-`) Breakdown (Primary Matched Contracts/Orders)

| Segment | Contract/Order Count | Share | Net Federal Obligations |
|---|---:|---:|---:|
| DoD / DoW (`097` / `9700`) | 4,465 | 77.00% | $14,676,514,384.46 |
| Interagency Crossover (Non-DoD) | 1,334 | 23.00% | $7,004,142,103.69 |
| **Total** | **5,799** | **100.00%** | **$21,680,656,488.15** |

- **OTA Phase III count:** **0** matched contracts/orders flagged as OTA (FPDS `<OtherTransactionAward>` kind: 0; 13-char DoD PIID with 9th char `'9'`: 0; combined Net Federal Obligations = **$0.00**).
- **Interagency top agencies (by contract/order count):** NATIONAL AERONAUTICS AND SPACE ADMINISTRATION: 408, GENERAL SERVICES ADMINISTRATION: 280, National Aeronautics and Space Administration: 211, General Services Administration: 168, HOMELAND SECURITY, DEPARTMENT OF: 119
