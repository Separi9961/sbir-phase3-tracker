# DoW/DoD SBIR/STTR Entity Resolution & Outlier Audit (2018–2026)

- **Raw input:** `data/raw/award_data_no_abstract_2026-12-12.csv` (219,784 rows)
- **Awards Parquet output:** `data/processed/dod_sbir_awards_2018_2026.parquet` (26,203 rows)
- **Entities Parquet output:** `data/processed/dod_sbir_entities_2018_2026.parquet` (5,624 unique UEIs)

## 1. Scope & Phase Normalization Accounting

| Pipeline Stage | Row Count | Share / Match Rate | Notes |
|---|---:|---:|---|
| Raw SBIR.gov bulk CSV (all agencies, 1983–2026) | 219,784 | 100.00% | Unmodified raw input |
| Excluded: non-DoW/DoD agencies | 113,962 | 51.85% | Outside defense scope |
| DoW/DoD total (1983–2026) | 105,822 | 48.15% | All use `Department of Defense` (`Department of War`: 0) |
| Excluded: pre-2018 DoW/DoD awards (1983–2017) | 79,619 | 75.24% | Outside primary 2018–2026 window |
| **Primary scope: DoW/DoD 2018–2026** | **26,203** | **24.76%** | **0 rows silently dropped** |

### Normalized `phase_group` Breakdown (2018–2026)

| `phase_group` | `is_direct_to_phase_2` | Row Count | Share of 2018–2026 |
|---|---|---:|---:|
| `Phase I` | `False` | 15,173 | 57.91% |
| `Phase II` | `False` | 8,484 | 32.38% |
| `Phase II` | `True` (`Phase II – Direct to Phase II`) | 2,546 | 9.72% |
| **Total** | | **26,203** | **100.00%** |

## 2. Internal DUNS-to-UEI Crosswalk & Resolution Accounting

### Internal Crosswalk Dictionary (Built from All 1983–2026 SBIR.gov Rows)

- Rows with both `UEI` and valid 9-digit normalized `Duns`: **148,398**
- Unique normalized 9-digit `Duns` in crosswalk: **15,061**
- Unambiguous 1-to-1 `Duns -> UEI` mappings: **15,048**
- Ambiguous `Duns` (mapped to >=2 distinct `UEI`s, excluded from guessing): **13**

### Resolution Accounting: Primary Window (2018–2026 DoW/DoD)

| Resolution Status | Row Count | Rate |
|---|---:|---:|
| Matched directly via `UEI` (`uei_direct`) | 26,196 | 99.97% |
| Internally cross-walked (`internally_crosswalked`) | 0 | 0.00% |
| **Total UEI-resolved** | **26,196** | **99.97%** |
| Ambiguous DUNS (`ambiguous_duns`) | 0 | 0.00% |
| Unresolved (`unresolved_duns_only`) | 7 | 0.03% |
| Dropped rows | 0 | 0.00% |
| **Total 2018–2026 awards** | **26,203** | **100.00%** |

### Unresolved 2018–2026 Rows After Internal Crosswalk (7 Rows)

| Company | Award Year | Phase | Duns | Branch |
|---|---:|---|---|---|
| PIXM, INC. | 2020 | Phase I | `105137159` | Air Force |
| ORIONS DIGITAL SYSTEMS, INC. | 2020 | Phase I | `078488412` | Air Force |
| Awake Security, Inc | 2020 | Phase I | `072118817` | Air Force |
| Plugnix, LLC | 2019 | Phase I | `080504281` | Air Force |
| PARALLEL DOMAIN INC. | 2019 | Phase I | `081329049` | Air Force |
| PROTECTIVE INNOVATIONS, LLC | 2019 | Phase I | `080674123` | Air Force |
| FeatureX, Inc. | 2018 | Phase I | `081021992` | National Geospatial-Intelligence Agency |

> **USAspending endpoint verification note:** Tested `/api/v2/recipient/children/{duns}/` directly on these 7 DUNS plus 2 sanity controls (`602959579`, `082191198`); 4 of the 7 returned HTTP 200 with a UEI and 3 returned HTTP 400 (`Recipient not found`). Raw results are logged in `docs/open_questions.md`; no external UEIs were merged into the internal crosswalk output yet.

### Secondary Window Check: 2015–2026 DoW/DoD

| Resolution Status (2015–2026) | Row Count | Rate |
|---|---:|---:|
| Matched directly via `UEI` (`uei_direct`) | 33,518 | 99.89% |
| Internally cross-walked (`internally_crosswalked`) | 0 | 0.00% |
| **Total UEI-resolved (2015–2026)** | **33,518** | **99.89%** |
| Ambiguous DUNS (`ambiguous_duns`) | 0 | 0.00% |
| Unresolved DUNS-only (`unresolved_duns_only`) | 35 | 0.10% |
| Unresolved invalid DUNS (`unresolved_invalid_duns`) | 0 | 0.00% |
| Unresolved neither UEI nor DUNS (`unresolved_no_id`) | 1 | 0.00% |
| **Total unresolved (2015–2026)** | **36** | **0.11%** |
| **Total 2015–2026 awards** | **33,554** | **100.00%** |

## 3. Firm-Level Deduplication & Name Drift Check (2018–2026)

- **Unique resolved `UEI`s:** **5,624** (covering 26,196 of 26,203 awards; 7 unresolved rows excluded from UEI grouping)
- **Unique `UEI`s with >= 2 distinct raw `Company` names (name drift/rebrands):** **0** (and >= 2 normalized names: **0**). SBIR.gov's bulk export appears to backfill each UEI's current profile `Company` name across all historical rows.
- **Distinct punctuation-normalized `Company` names shared by >= 2 distinct `UEI`s:** **3** names spanning **6** distinct `UEI`s.
- **Distinct suffix-stripped normalized `Company` names shared by >= 2 distinct `UEI`s:** **13** names spanning **26** distinct `UEI`s (reflecting entity-type transitions such as LLC to Inc., subsidiaries/divisions, or legacy/typo identifiers).

## 4. Award Amount Outlier Check (2018–2026)

- **Rows with `Award Amount` = 0:** **0** (0.00%)
- **Rows with `Award Amount` < 0:** **0**
- **Rows with missing/non-numeric `Award Amount`:** **0**

### Top 10 Largest `Award Amount` Rows (2018–2026 DoW/DoD)

| Rank | Company | Award Year | Phase | Branch | Contract | Award Amount |
|---:|---|---:|---|---|---|---:|
| 1 | UMBRA LAB, INC | 2025 | Phase II | Air Force | `FA2401-25-9-0013` | $59,999,818.00 |
| 2 | WILDSTAR LLC | 2024 | Phase II | Space Development Agency | `FA2401-24-9-0074` | $59,814,874.00 |
| 3 | HEDRON SPACE INC. | 2019 | Phase II | Air Force | `FA8650-19-9-9331` | $55,800,000.00 |
| 4 | PORTAL SPACE SYSTEMS INC. | 2025 | Phase II | Air Force | `FA2401-25-9-0018` | $45,000,269.00 |
| 5 | IDAHO SCIENTIFIC LLC | 2024 | Phase II | Air Force | `FA8684-24-C-B013` | $42,666,676.00 |
| 6 | SARCOS GROUP LC | 2023 | Phase II | Air Force | `FA8571-23-C-0042` | $38,608,886.00 |
| 7 | PIASECKI AIRCRAFT CORP | 2023 | Phase II – Direct to Phase II | Air Force | `FA8614-23-9-0007` | $37,385,502.00 |
| 8 | PISON TECHNOLOGY INC | 2019 | Phase II | Air Force | `FA8649-19-9-9028` | $34,900,000.00 |
| 9 | ARCHER AVIATION INC | 2023 | Phase II | Air Force | `FA8614-23-9-0008` | $32,076,934.00 |
| 10 | ELECTRA.AERO INC. | 2023 | Phase II – Direct to Phase II | Air Force | `FA8614-23-9-0006` | $30,000,000.00 |
