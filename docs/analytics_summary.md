# Task 4: Aggregate Analytics, P.L. 119-83 Policy Lenses & Hygiene Summary (2018–2026)

- **Run date:** `2026-12-12`
- **JSON exports generated in `/data/analytics/`:** `cohort_maturity.json`, `branch_and_offices.json`, `interagency_crossover.json`, `pricing_types.json`, `pl119_83_lenses.json`, `methodology_audit.json`
- **Privacy / Integrity Compliance:** Strictly aggregate outputs only (zero individual firm rankings, scores, or compliance labels). Negative modifications preserved; IDVs kept separate from contracts/orders.

## 1. Required Hygiene & Integrity Audits

### 1A. Pre-2018 DoD Phase II Carryover & Lag-Safe Conversion Lag

- **Pre-2018 DoD Phase II carryover in `976` matched Phase II firms:** **455** (46.62%) also held a pre-2018 DoD Phase II award (`1983–2017`).
- **Pre-2018 DoD Phase II carryover in `147` matched Phase I-only firms:** **40** (27.21%) actually held a pre-2018 DoD Phase II award.
- **Pre-2018 DoD Phase II carryover across entire cohort:** 997 / 3,559 Phase II firms (28.01%); 194 / 2,065 Phase I-only firms (9.39%).
- **Lag-safe pair accounting (among `976` matched Phase II firms):**
  - Pairs with `Phase III signedDate >= earliest 2018–2026 Phase II date`: **696** (excluded **280** firms where Phase III `signedDate` preceded their first 2018–2026 Phase II).
  - Clean new-cohort pairs (no pre-2018 Phase II carryover AND effective Phase III start date >= earliest 2018–2026 Phase II date): **438** firms (excluded **538** firms: 455 pre-2018 Phase II carryovers + 83 additional firms with pre-existing Phase III start dates).
  - **Median lag (clean no-carryover cohort, earliest Phase II -> earliest Phase III):** **23.7 months** (IQR: 11.9–39.9 months); most-recent prior Phase II -> earliest Phase III: **12.4 months**.
  - **Median lag (all `Phase III signedDate >= Phase II` pairs incl. carryovers):** earliest Phase II -> earliest Phase III = **21.2 months**; most-recent prior Phase II -> earliest Phase III = **10.5 months**.

### 1B. Audit of the 143 Net-Negative Obligation Contracts

- **Net-positive contracts (`> $0`):** 5,366 contracts totaling **$21,693,907,707.71**
- **Net-zero contracts (`= $0`):** 290 contracts
- **Net-negative contracts (`< $0`):** 143 contracts totaling **-$13,251,219.56**
  - All **143** come from Track B FPDS negative de-obligation modifications; **87** (`60.84%`) have 100% negative transactions in 2018–2026 (`fpds_neg_mod_count == fpds_tx_count`), and **29** of the **30** also matched in Track A explicitly report a pre-2018 `award_base_action_date` (de-obligation closeouts on prior-era contracts; `0` show an FPDS 2018–2026 `signedDate < 2018-01-01` because Track B queried `SIGNED_DATE >= 2018-01-01`).
- **Combined Net Federal Obligations (Contracts/Orders):** **$21,680,656,488.15** (IDV headers kept separate: **$66,426,752.23** across 521 IDVs, only 13 non-zero).

### 1C. Manual Verification of the 3 `ambiguous_multi_phase_desc` Rows Inside `description-matched` Only

| PIID | Agency | Net Federal Obligations | Earliest Date | Description |
|---|---|---:|---|---|
| `NNC15CA06C` | National Aeronautics and Space Administration (NASA) | $913,619.35 | 2015-03-26 | THE DEVELOPMENT OF CRITICAL COMPONENTS FOR 600W IODINE HALL PROPULSION SYSTEM IS A SBIR PHASE III FOLLOW-ON TO WORK COMPLETED UNDER SBIR PHASE I CONTRACT NNX12CD99P AND SBIR PHASE II CONTRACT NNX13CC82C. IGF::OT::IGF |
| `W519TC25C0031` | Department of Defense (DoD/DoW) | $2,631,352.83 | 2025-05-30 | GLOBAL FORCE INFORMATION MANAGEMENT REQUIREMENT FOR VISUALIZATION ENGINEERING SERVICES AWARDED AS A PHASE III SBIR CONTRACT AS AN EXTENSION OF WORK ORIGINALLY PERFORMED UNDER PHASE I CONTRACT FA8649-20P-0649. |
| `W909MY23C0012` | Department of Defense (DoD/DoW) | $6,462,348.00 | 2023-09-21 | THE SBIR PHASE III REQUIRES THE CONTRACTOR DESIGN, TEST AND DELIVER NANO-LED DISPLAY FABRICATION FOR AUGMENTED REALITY CONTACT LENS BY USING WAFER TO WAFER BONDING TECHNOLOGY WHICH HAS BEEN DEVELOPED IN PHASE II. |

> All 3 (`100%`) are legitimate Phase III contracts explicitly citing predecessor Phase I/II awards as background.

## 2. Cohort Maturity & Pathway Comparison (`cohort_maturity.json`)

| First Phase II Year | Maturity Band | Phase II Firms | Converted Firms | Conversion Rate | Phase III Contracts | Net Federal Obligations | Median Clean Lag (Mo) |
|---:|---|---:|---:|---:|---:|---:|---:|
| 2018 | 2018–2021 Mature | 550 | 263 | 47.82% | 2,120 | $8,662,661,145.94 | 35.8 |
| 2019 | 2018–2021 Mature | 527 | 202 | 38.33% | 1,434 | $4,847,445,637.19 | 21.7 |
| 2020 | 2018–2021 Mature | 596 | 192 | 32.21% | 849 | $3,384,465,404.66 | 26.5 |
| 2021 | 2018–2021 Mature | 418 | 96 | 22.97% | 265 | $913,082,569.11 | 30.2 |
| 2022 | 2022–2023 Developing | 452 | 90 | 19.91% | 234 | $959,241,480.23 | 24.2 |
| 2023 | 2022–2023 Developing | 327 | 64 | 19.57% | 186 | $972,459,160.32 | 19.2 |
| 2024 | 2024–2025 Early | 354 | 46 | 12.99% | 195 | $533,702,240.60 | 18.1 |
| 2025 | 2024–2025 Early | 326 | 23 | 7.06% | 45 | $150,465,079.12 | 7.2 |
| 2026 | 2026 Incomplete/Lapse | 9 | 0 | 0.00% | 0 | $0.00 | — |

| Maturity Band | Phase II Firms | Converted Firms | Conversion Rate | Phase III Contracts | Net Federal Obligations | Median Clean Lag (Mo) |
|---|---:|---:|---:|---:|---:|---:|
| 2018–2021 Mature | 2,091 | 753 | 36.01% | 4,668 | $17,807,654,756.90 | 26.0 |
| 2022–2023 Developing | 779 | 154 | 19.77% | 420 | $1,931,700,640.55 | 21.4 |
| 2024–2025 Early | 680 | 69 | 10.15% | 240 | $684,167,319.72 | 11.8 |
| 2026 Incomplete/Lapse | 9 | 0 | 0.00% | 0 | $0.00 | — |

### Standard Phase II vs. Direct-to-Phase-II (D2P2)

| Pathway | Phase II Firms | Converted Firms | Conversion Rate | Phase III Contracts | Net Federal Obligations | Median Clean Lag (Mo) |
|---|---:|---:|---:|---:|---:|---:|
| Standard Phase II Only | 2,018 | 481 | 23.84% | 2,355 | $11,267,566,998.99 | 24.9 |
| Direct-to-Phase-II Only | 692 | 104 | 15.03% | 520 | $1,398,337,990.15 | 18.9 |
| Both Standard & D2P2 | 849 | 391 | 46.05% | 2,453 | $7,757,617,728.03 | 25.0 |
| Any Direct-to-Phase-II (Combined) | 1,541 | 495 | 32.12% | 2,973 | $9,155,955,718.18 | 22.9 |

## 3. Originating DoD Branch & Top Contracting Offices (`branch_and_offices.json`)

Note: Primary Phase II Branch attribution is used (921 of 3,559 Phase II firms hold Phase II awards across >1 Branch).

| Primary DoD Branch | Phase II Firms | Converted Firms | Conversion Rate | Phase III Contracts | Net Federal Obligations | Median Clean Lag (Mo) |
|---|---:|---:|---:|---:|---:|---:|
| Air Force | 1,919 | 559 | 29.13% | 3,059 | $11,812,374,559.54 | 21.4 |
| Navy | 541 | 187 | 34.57% | 1,338 | $5,470,703,365.48 | 32.5 |
| Army | 417 | 97 | 23.26% | 478 | $1,858,976,981.46 | 31.0 |
| Defense Advanced Research Projects Agency | 211 | 31 | 14.69% | 170 | $433,806,111.07 | 34.8 |
| Defense Health Agency | 122 | 18 | 14.75% | 39 | $106,699,553.06 | 24.6 |
| Missile Defense Agency | 91 | 30 | 32.97% | 86 | $348,316,366.35 | 35.7 |
| Special Operations Command | 77 | 11 | 14.29% | 26 | $137,457,554.93 | 52.6 |
| Defense Logistics Agency | 76 | 24 | 31.58% | 92 | $203,219,342.95 | 28.1 |
| Office for Chemical and Biological Defense | 26 | 4 | 15.38% | 6 | $7,287,923.30 | 46.7 |
| Defense Threat Reduction Agency | 22 | 8 | 36.36% | 23 | $27,752,931.09 | 22.0 |
| Office of the Secretary of Defense | 17 | 1 | 5.88% | 1 | $58,350.00 | 44.7 |
| Space Development Agency | 15 | 2 | 13.33% | 5 | $414,836.00 | 3.4 |
| Defense Microelectronics Activity | 10 | 0 | 0.00% | 0 | $0.00 | — |
| National Geospatial-Intelligence Agency | 8 | 2 | 25.00% | 3 | $8,342,187.26 | — |
| Strategic Capabilities Office | 7 | 2 | 28.57% | 2 | $8,112,654.68 | — |

### Top 15 DoD Phase III Contracting Offices (by Contract Count)

| Rank | Office ID | Contracting Office Name | Contracts | Unique Firms | Net Federal Obligations |
|---:|---|---|---:|---:|---:|
| 1 | `N68335` | NAVAIR WARFARE CTR AIRCRAFT DIV | 350 | 104 | $1,628,557,625.47 |
| 2 | `FA8771` | FA8771  AFLCMC GBK | 261 | 10 | $280,971,733.10 |
| 3 | `N66604` | NUWC DIV NEWPORT | 164 | 4 | $87,384,329.87 |
| 4 | `FA8571` | FA8571  MAINT CONTRACTING AFSC PZIM | 150 | 38 | $154,536,457.12 |
| 5 | `FA7014` | FA7014  AFDW PK | 137 | 25 | $288,768,172.56 |
| 6 | `FA8650` | FA8650  USAF AFMC AFRL PZL AFRL/PZL | 134 | 83 | $1,161,980,286.49 |
| 7 | `N00024` | NAVSEA HQ | 90 | 30 | $1,897,580,224.44 |
| 8 | `FA8750` | FA8750  AFRL RIK | 71 | 19 | $502,874,199.57 |
| 9 | `FA2280` | FA2280  AFRL/RGKA | 67 | 25 | $161,851,272.13 |
| 10 | `N00164` | NSWC CRANE | 67 | 6 | $112,527,718.34 |
| 11 | `N00014` | OFFICE OF NAVAL RESEARCH | 66 | 41 | $325,777,033.60 |
| 12 | `W911NF` | W6QK ACC-APG DURHAM | 59 | 26 | $181,892,520.35 |
| 13 | `SP4701` | DCSO PHILADELPHIA | 57 | 30 | $143,253,316.45 |
| 14 | `W911QX` | W6QK ACC-APG ADELPHI | 50 | 23 | $154,285,502.67 |
| 15 | `FA8629` | FA8629 AFLCMC WISK SOF/PR | 50 | 6 | $23,474,151.63 |

### Top 15 DoD Phase III Contracting Offices (by Net Federal Obligations)

| Rank | Office ID | Contracting Office Name | Contracts | Unique Firms | Net Federal Obligations |
|---:|---|---|---:|---:|---:|
| 1 | `N00024` | NAVSEA HQ | 90 | 30 | $1,897,580,224.44 |
| 2 | `N68335` | NAVAIR WARFARE CTR AIRCRAFT DIV | 350 | 104 | $1,628,557,625.47 |
| 3 | `FA8650` | FA8650  USAF AFMC AFRL PZL AFRL/PZL | 134 | 83 | $1,161,980,286.49 |
| 4 | `FA8750` | FA8750  AFRL RIK | 71 | 19 | $502,874,199.57 |
| 5 | `H92408` | HQ USSOCOM | 23 | 6 | $470,049,623.04 |
| 6 | `N00014` | OFFICE OF NAVAL RESEARCH | 66 | 41 | $325,777,033.60 |
| 7 | `FA8806` | FA8806 BATTLE MNGMNT C3 SSC/BCK | 7 | 4 | $301,829,535.19 |
| 8 | `FA8730` | FA8730  KESSEL RUN AFLCMC/HBBK | 44 | 26 | $297,140,143.38 |
| 9 | `FA7014` | FA7014  AFDW PK | 137 | 25 | $288,768,172.56 |
| 10 | `FA8771` | FA8771  AFLCMC GBK | 261 | 10 | $280,971,733.10 |
| 11 | `W900KK` | W6QK ACC-APG-ORLANDO | 29 | 14 | $275,605,407.69 |
| 12 | `N00421` | NAVAL AIR WARFARE CENTER AIR DIV | 16 | 5 | $245,042,742.48 |
| 13 | `FA8612` | FA8612  AFLCMC C3BM C3 | 15 | 7 | $243,053,867.11 |
| 14 | `FA9453` | FA9453  AFRL RJZ | 36 | 24 | $210,899,565.29 |
| 15 | `N00039` | NAVAL INFORMATION WARFARE SYSTEMS | 47 | 20 | $208,406,697.44 |

## 4. Canonicalized Agencies & Interagency Crossover (`interagency_crossover.json`)

| Canonical Federal Agency | DoD? | Contracts | Unique Firms | Net Federal Obligations |
|---|---|---:|---:|---:|
| Department of Defense (DoD/DoW) | Yes | 4,465 | 905 | $14,676,514,384.46 |
| National Aeronautics and Space Administration (NASA) | No | 619 | 205 | $664,877,154.35 |
| General Services Administration (GSA) | No | 448 | 86 | $4,799,821,399.06 |
| Department of Homeland Security (DHS) | No | 155 | 56 | $1,275,940,020.36 |
| Department of Commerce | No | 25 | 19 | $25,282,443.98 |
| Department of the Interior | No | 19 | 15 | $17,261,374.29 |
| National Archives and Records Administration (NARA) | No | 13 | 1 | $21,438,808.57 |
| Department of Veterans Affairs | No | 10 | 7 | $72,964,549.89 |
| Department of Transportation | No | 8 | 6 | $2,680,766.13 |
| Department of the Treasury | No | 8 | 6 | $38,352,252.93 |
| Department of Energy | No | 7 | 7 | $7,571,791.03 |
| Department of Health and Human Services | No | 5 | 3 | $14,860,969.86 |
| Department of Agriculture | No | 4 | 3 | $21,096,499.66 |
| Department of Housing and Urban Development | No | 4 | 1 | $1,066,500.00 |
| Department of Justice | No | 4 | 4 | $12,360,431.87 |
| Department of Education | No | 2 | 2 | $27,077,664.21 |
| Department of State | No | 1 | 1 | $809,925.00 |
| Small Business Administration | No | 1 | 1 | $228,865.75 |
| Social Security Administration | No | 1 | 1 | $450,686.75 |

### Originating DoD Branch -> Top Civilian Receiving Agencies (Top 15 Pairs by Contract Count)

| Originating DoD Branch | Receiving Civilian Agency | Contracts | Unique Firms | Net Federal Obligations |
|---|---|---:|---:|---:|
| Air Force | General Services Administration (GSA) | 320 | 61 | $4,031,326,492.17 |
| Air Force | National Aeronautics and Space Administration (NASA) | 301 | 96 | $466,632,328.66 |
| Navy | National Aeronautics and Space Administration (NASA) | 152 | 46 | $120,035,506.24 |
| Air Force | Department of Homeland Security (DHS) | 129 | 37 | $1,193,658,427.58 |
| Defense Advanced Research Projects Agency | General Services Administration (GSA) | 67 | 4 | $311,327,231.49 |
| Army | National Aeronautics and Space Administration (NASA) | 52 | 28 | $29,134,428.23 |
| Defense Advanced Research Projects Agency | National Aeronautics and Space Administration (NASA) | 49 | 9 | $30,353,247.64 |
| Navy | General Services Administration (GSA) | 40 | 12 | $344,474,574.56 |
| Missile Defense Agency | National Aeronautics and Space Administration (NASA) | 28 | 11 | $9,969,518.95 |
| Air Force | All Other Civilian Agencies | 21 | 11 | $77,977,356.68 |
| Air Force | Department of Commerce | 13 | 10 | $22,345,759.20 |
| Air Force | National Archives and Records Administration (NARA) | 13 | 1 | $21,438,808.57 |
| Defense Health Agency | National Aeronautics and Space Administration (NASA) | 11 | 3 | $4,664,411.00 |
| Defense Logistics Agency | National Aeronautics and Space Administration (NASA) | 9 | 2 | $449,464.63 |
| Air Force | Department of the Interior | 8 | 6 | $15,907,447.82 |

## 5. Contract Pricing Types & Coverage (`pricing_types.json`)

| Pricing Family | Contracts | Share of Contracts | Net Federal Obligations | Share of Obligations |
|---|---:|---:|---:|---:|
| Firm-Fixed-Price | 3,773 | 65.06% | $9,633,459,656.36 | 44.43% |
| Cost-Plus | 1,569 | 27.06% | $9,044,012,501.19 | 41.71% |
| Time & Materials / Labor Hour | 119 | 2.05% | $1,909,610,657.74 | 8.81% |
| Other | 0 | 0.00% | $0.00 | 0.00% |
| Unreported/Missing | 338 | 5.83% | $1,093,573,672.86 | 5.04% |

| Source Track | Total Contracts | Pricing Reported | Missing (`nan`/Blank) | Coverage Rate |
|---|---:|---:|---:|---:|
| Track A Only (USAspending) | 126 | 126 | 0 | 100.00% |
| Track B Only (FPDS ATOM) | 4,333 | 3,995 | 338 | 92.20% |
| Both Track A & Track B | 1,340 | 1,340 | 0 | 100.00% |
| All Matched Contracts/Orders | 5,799 | 5,461 | 338 | 94.17% |

## 6. P.L. 119-83 Policy Lenses (`pl119_83_lenses.json`, Strictly Aggregate)

### 6A. Sec. 4 Proposal-Cap Exposure (Peak Annual DoD Phase I + D2P2 Awards)

| Peak Annual Phase I + D2P2 Bucket | Firms | Share of Cohort | Firms w/ Phase III | Total Phase I + D2P2 Awards | Share of Phase I/D2P2 | Phase III Contracts | Net Federal Obligations | Share of Phase III $ |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 3,858 | 68.60% | 512 | 5,416 | 30.58% | 1,962 | $6,112,394,406.87 | 28.19% |
| 2–3 | 1,165 | 20.71% | 359 | 5,457 | 30.81% | 1,826 | $8,333,578,227.53 | 38.44% |
| 4–5 | 195 | 3.47% | 109 | 2,196 | 12.40% | 707 | $2,112,362,526.23 | 9.74% |
| 6–10 | 71 | 1.26% | 48 | 1,639 | 9.25% | 484 | $2,049,567,322.26 | 9.45% |
| 11+ | 32 | 0.57% | 32 | 3,004 | 16.96% | 552 | $1,391,238,777.50 | 6.42% |
| 0 (Standard Phase II Only in 2018–2026) | 303 | 5.39% | 63 | 0 | 0.00% | 268 | $1,681,515,227.76 | 7.76% |

### 6B. Sec. 3 Strategic Breakthrough ($30M) Addressable Pool

- **Firms with >= 2 DoD Phase II awards in 2021–2025:** **1,302**
  - With **$0 observed Phase III Net Federal Obligations** (addressable pool): **770**
  - Already holding `> $0` Phase III Net Federal Obligations: **525**
  - Holding `< $0` net Phase III obligations (closeout de-obligations): **7**

| Primary DoD Branch (Addressable Pool) | Firms |
|---|---:|
| Air Force | 434 |
| Navy | 108 |
| Army | 82 |
| Defense Advanced Research Projects Agency | 42 |
| Defense Health Agency | 30 |
| Missile Defense Agency | 26 |
| Special Operations Command | 14 |
| Defense Logistics Agency | 11 |
| Office for Chemical and Biological Defense | 6 |
| Space Development Agency | 6 |
| National Geospatial-Intelligence Agency | 4 |
| Defense Threat Reduction Agency | 3 |
| Office of the Secretary of Defense | 3 |
| Strategic Capabilities Office | 1 |

| Top 15 U.S. States (Addressable Pool) | Firms |
|---|---:|
| California | 164 |
| Virginia | 66 |
| Texas | 55 |
| Florida | 40 |
| Ohio | 38 |
| New York | 38 |
| Massachusetts | 37 |
| Colorado | 36 |
| Maryland | 26 |
| Pennsylvania | 21 |
| North Carolina | 20 |
| Illinois | 18 |
| Arizona | 17 |
| Alabama | 16 |
| New Jersey | 15 |
