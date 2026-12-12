# SBIR.gov Bulk Awards Raw Data Profile

- **Source file:** `data/raw/award_data_no_abstract_2026-12-12.csv`
- **Download date:** `2026-12-12`
- **File size:** 87.35 MiB (91.59 MB) (91,593,302 bytes)
- **Format:** CSV (RFC 4180 comma-separated, double-quote escaped)
- **Encoding:** UTF-8 with BOM (utf-8-sig)
- **Line endings:** LF (\n)
- **Total rows:** 219,784
- **Total columns:** 41

## 1. All Column Names (41 Columns)

| # | Column Name |
|---:|---|
| 1 | `Company` |
| 2 | `Award Title` |
| 3 | `Agency` |
| 4 | `Branch` |
| 5 | `Phase` |
| 6 | `Program` |
| 7 | `Agency Tracking Number` |
| 8 | `Contract` |
| 9 | `Proposal Award Date` |
| 10 | `Contract End Date` |
| 11 | `Solicitation Number` |
| 12 | `Solicitation Year` |
| 13 | `Solicitation Close Date` |
| 14 | `Proposal Receipt Date` |
| 15 | `Date of Notification` |
| 16 | `Topic Code` |
| 17 | `Award Year` |
| 18 | `Award Amount` |
| 19 | `UEI` |
| 20 | `Duns` |
| 21 | `HUBZone Owned` |
| 22 | `Socially and Economically Disadvantaged` |
| 23 | `Woman Owned` |
| 24 | `Number Employees` |
| 25 | `Company Website` |
| 26 | `Address1` |
| 27 | `Address2` |
| 28 | `City` |
| 29 | `State` |
| 30 | `Zip` |
| 31 | `Contact Name` |
| 32 | `Contact Title` |
| 33 | `Contact Phone` |
| 34 | `Contact Email` |
| 35 | `PI Name` |
| 36 | `PI Title` |
| 37 | `PI Phone` |
| 38 | `PI Email` |
| 39 | `RI Name` |
| 40 | `RI POC Name` |
| 41 | `RI POC Phone` |

## 2. Agency Distribution & DoW/DoD Identification

Checked `Agency` for both `"Department of Defense"` (105,822 rows) and `"Department of War"` (0 rows). In this snapshot, all defense records use `"Department of Defense"`.

| Agency | Row Count | Share of Total |
|---|---:|---:|
| Department of Defense | 105,822 | 48.15% |
| Department of Health and Human Services | 49,834 | 22.67% |
| National Aeronautics and Space Administration | 19,485 | 8.87% |
| Department of Energy | 16,611 | 7.56% |
| National Science Foundation | 15,691 | 7.14% |
| Department of Agriculture | 4,212 | 1.92% |
| Environmental Protection Agency | 2,060 | 0.94% |
| Department of Commerce | 1,916 | 0.87% |
| Department of Education | 1,456 | 0.66% |
| Department of Transportation | 1,324 | 0.60% |
| Department of Homeland Security | 1,190 | 0.54% |
| Nuclear Regulatory Commission | 168 | 0.08% |
| Department of the Interior | 15 | 0.01% |
| **Total** | **219,784** | **100.00%** |

## 3. Filtering Accounting (DoW/DoD Phase I & Phase II)

| Filter Stage | Row Count | Share of Prior Stage |
|---|---:|---:|
| Raw SBIR.gov bulk file (all agencies) | 219,784 | 100.00% |
| Non-DoW/DoD agencies (excluded) | 113,962 | 51.85% |
| DoW/DoD total (`Agency` in DoD/DoW) | 105,822 | 48.15% |
| DoW/DoD excluded phases (not Phase I / Phase II / Direct to Phase II) | 0 | 0.00% |
| **DoW/DoD Phase I & Phase II (analysis scope)** | **105,822** | **100.00%** |

> **Note on `Phase` values:** Within DoW/DoD, `Phase` takes three exact string values: `"Phase I"`, `"Phase II"`, and `"Phase II – Direct to Phase II"` (with en-dash U+2013). No Phase III or other phase values appear in the SBIR.gov bulk awards file.

## 4. DoW/DoD Phase I & Phase II: Counts by Phase and Program (SBIR vs. STTR)

| Phase | SBIR | STTR | Total | Share of DoD |
|---|---:|---:|---:|---:|
| Phase I | 61,871 | 8,016 | 69,887 | 66.04% |
| Phase II | 29,771 | 3,556 | 33,327 | 31.49% |
| Phase II – Direct to Phase II | 2,608 | 0 | 2,608 | 2.46% |
| *Subtotal: All Phase II (incl. Direct to Phase II)* | *32,379* | *3,556* | *35,935* | *33.96%* |
| **Total** | **94,250** | **11,572** | **105,822** | **100.00%** |

## 5. Award-Year Range & Counts (2018–2026)

- **Minimum `Award Year`:** 1983
- **Maximum `Award Year`:** 2026
- **Missing / unparseable `Award Year` rows:** 0
- **Pre-2018 rows (1983–2017):** 79,619 (75.24%)
- **2018–2026 rows:** 26,203 (24.76%)

| Award Year | Row Count | Share of All DoD (1983–2026) | Share of 2018–2026 |
|---:|---:|---:|---:|
| 2018 | 2,287 | 2.16% | 8.73% |
| 2019 | 3,524 | 3.33% | 13.45% |
| 2020 | 3,852 | 3.64% | 14.70% |
| 2021 | 3,483 | 3.29% | 13.29% |
| 2022 | 3,340 | 3.16% | 12.75% |
| 2023 | 3,177 | 3.00% | 12.12% |
| 2024 | 3,441 | 3.25% | 13.13% |
| 2025 | 2,944 | 2.78% | 11.24% |
| 2026 | 155 | 0.15% | 0.59% |
| **2018–2026 Subtotal** | **26,203** | **24.76%** | **100.00%** |

## 6. Identifier Coverage (`UEI` and `Duns`)

Note: The raw column is named `Duns` (mixed case), not `DUNS`.

### All DoW/DoD Phase I & Phase II (1983–2026)

| Identifier Category | Row Count | Percentage |
|---|---:|---:|
| (a) UEI populated (total: 80,137 with UEI+Duns, 1,925 UEI-only) | 82,062 | 77.55% |
| (b) Duns only (UEI blank, Duns populated) | 12,407 | 11.72% |
| (c) Neither UEI nor Duns populated | 11,353 | 10.73% |
| **Total** | **105,822** | **100.00%** |

### Supplementary: 2018–2026 DoW/DoD Phase I & Phase II Window

| Identifier Category (2018–2026) | Row Count | Percentage |
|---|---:|---:|
| (a) UEI populated | 26,196 | 99.97% |
| (b) Duns only (UEI blank, Duns populated) | 7 | 0.03% |
| (c) Neither UEI nor Duns populated | 0 | 0.00% |
| **Total (2018–2026)** | **26,203** | **100.00%** |

- **UEI string lengths (populated):** {12: 82062} (non-alphanumeric count: 0)
- **Duns string lengths (populated):** {1: 46, 2: 33, 6: 9, 7: 111, 8: 1055, 9: 91290} (non-digit count: 114)

## 7. Top 10 `Branch` Values (DoW/DoD Phase I & Phase II)

Total unique non-blank `Branch` values: 15

| Rank | Branch | Row Count | Share of DoD |
|---:|---|---:|---:|
| 1 | Air Force | 35,612 | 33.65% |
| 2 | Navy | 27,887 | 26.35% |
| 3 | Army | 19,838 | 18.75% |
| 4 | Missile Defense Agency | 8,980 | 8.49% |
| 5 | Defense Advanced Research Projects Agency | 6,662 | 6.30% |
| 6 | Defense Health Agency | 1,341 | 1.27% |
| 7 | Defense Threat Reduction Agency | 1,098 | 1.04% |
| 8 | Special Operations Command | 1,064 | 1.01% |
| 9 | Office of the Secretary of Defense | 915 | 0.86% |
| 10 | Office for Chemical and Biological Defense | 885 | 0.84% |
| — | All other non-blank branches (5 values) | 1,257 | 1.19% |
| — | Blank `Branch` | 283 | 0.27% |
| **Total** | | **105,822** | **100.00%** |

## 8. Data Quality & Formatting Quirks Observed (DoW/DoD Scope)

- **`Award Amount`:** Invalid/non-numeric=0, Zero (`0.0000`)=1,011, Negative=0, Min=`0.00`, Max=`59,999,818.00`.
- **Whitespace-only strings:** Non-empty cells containing only spaces (e.g., `'  '`): `Address2`=322, `Contact Name`=80,486, `PI Name`=877, `RI POC Name`=94,405.
- **Short/anomalous `Duns` values:** While 91,290 populated `Duns` values have 9 digits, 1,254 populated `Duns` values have lengths < 9 (`8`: 1,055; `7`: 111; `6`: 9; `2`: 33; `1`: 46).
- **Key identifier / join column blanks (after stripping whitespace):** `Branch`=283 (0.27%), `Contract`=23,589 (22.29%), `Proposal Award Date`=36,727 (34.71%), `Contract End Date`=41,961 (39.65%), `Solicitation Number`=39,018 (36.87%), `Topic Code`=36,677 (34.66%), `UEI`=23,760 (22.45%), `Duns`=13,278 (12.55%).
