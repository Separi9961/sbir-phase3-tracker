# Open Questions & Data Quality Log

Logged from Task 1 raw inspection of `data/raw/award_data_no_abstract_2026-12-12.csv` (219,784 total rows; 105,822 DoD rows).

## 1. Agency & Phase Taxonomy
- **`Department of War` vs. `Department of Defense`:** All defense rows in the `2026-12-12` SBIR.gov snapshot use `Agency = "Department of Defense"` (105,822 rows; `"Department of War"` = 0 rows). Downstream pipelines (especially USAspending/FPDS joins) must still check for and preserve both names.
- **`Phase II – Direct to Phase II` grouping:** The `Phase` column contains an en-dash (`U+2013`) value `"Phase II – Direct to Phase II"` (2,608 DoD SBIR rows; 0 STTR). Open question: for Phase I -> Phase II -> Phase III transition metrics, should Direct to Phase II awards be reported separately from traditional Phase II awards (since they have no prerequisite Phase I)?
- **No Phase III in SBIR.gov bulk awards:** Confirming scope, 0 Phase III rows exist in this bulk CSV.

## 2. File Format, Schema & Missing Columns
- **UTF-8 BOM:** The CSV begins with UTF-8 BOM (`\xef\xbb\xbf`). Parsers must specify `utf-8-sig` and `dtype=str, keep_default_na=False` to preserve leading zeros in `Duns`/`Zip` and prevent literal `"NA"` values from coercing to `NaN`.
- **Mixed-case `Duns` column:** The column header is `Duns` (not `DUNS`).
- **Whitespace-only strings:** Several columns contain spaces instead of empty strings (in DoD rows: `RI POC Name` = 94,405; `Contact Name` = 80,486; `PI Name` = 877; `Address2` = 322).
- **Columns not present in SBIR.gov no-abstract CSV:** There is no `CAGE` code column, no `Parent UEI` column, and no separate `PIID` column beyond `Contract` (and `Contract` is blank on 23,589 DoD rows, 22.29%).

## 3. Identifier (`UEI` & `Duns`) Quirks
- **Pre-2018 missing identifiers:** Across all 105,822 DoD rows (1983–2026), 12,407 rows (11.72%) have `Duns` only (no `UEI`) and 11,353 rows (10.73%) have neither `UEI` nor `Duns`. Within 2018–2026 (26,203 rows), 26,196 (99.97%) have a 12-character `UEI`, 7 (0.03%) have `Duns` only, and 0 have neither.
- **Short `Duns` values (< 9 characters):** Among populated DoD `Duns` values, 1,254 are shorter than 9 characters (`8`: 1,055; `7`: 111; `6`: 9; `2`: 33; `1`: 46). Examples include 1–2 digit values (`'2'`, `'3'`, `'79'`, `'93'`) alongside plausible stripped-leading-zero values (`'94841665'`, `'1407733'`). Open question: should 6–8 digit numeric `Duns` be left-zero-padded to 9 digits during DUNS-to-UEI resolution, while 1–2 digit values are flagged as invalid/unresolved?
- **Non-digit `Duns` values:** 114 populated DoD `Duns` values contain non-digit characters, including hyphenated values (e.g., `'11-525-14'`: 66 rows; `'00-218-69'`: 10 rows) and 9-character alphanumeric strings (e.g., `'RD9KLGSLJ'`: 5 rows; `'FF69FMFKB'`: 2 rows, resembling truncated UEIs). Open question: how should these 114 rows be normalized or classified as unresolved?

## 4. Field Blanks, Dates & Award Amounts
- **Blank `Branch` (283 DoD rows, 0.27%):** Need to determine whether these belong to DoD-wide/OSD or can be inferred from `Solicitation Number` / `Topic Code` if branch-level reporting is required.
- **High blank rates on contract & solicitation metadata (DoD rows):** `Contract` = 23,589 (22.29%), `Proposal Award Date` = 36,727 (34.71%), `Contract End Date` = 41,961 (39.65%), `Solicitation Number` = 39,018 (36.87%), `Topic Code` = 36,677 (34.66%). Need to check if blank `Contract` rows are concentrated in older years or include 2018–2026 records.
- **Zero `Award Amount` rows:** 1,011 DoD rows have `Award Amount = 0.0000` (all in `Award Year` 1999–2005). No negative `Award Amount` values exist in DoD SBIR.gov rows.
- **2026 partial year count:** Only 155 DoD awards appear for `Award Year = 2026` as of `2026-12-12`, likely reflecting reporting lag into SBIR.gov.

## 5. USAspending `/api/v2/recipient/children/{duns}/` Endpoint Verification (Task 2)
Tested on `2026-12-12` against `https://api.usaspending.gov/api/v2/recipient/children/{duns}/` for 2 known sanity-control DUNS and the 7 unresolved DUNS-only rows in 2018–2026 DoD:

| Role | Queried DUNS | Company (SBIR.gov) | HTTP Status | Raw API Result Summary |
|---|---|---|---|---|
| Control 1 | `602959579` | `DIVERSIFIED TECHNOLOGIES, INC.` | `200` | `[{"recipient_id":"76a5d4ec-f84c-85f2-ed8f-714e138b0586-C","name":"DIVERSIFIED TECHNOLOGIES, INC.","duns":"602959579","uei":"ZNG4WKWT2YM4","amount":2216662.26,"state_province":"MA"}]` (matches SBIR.gov UEI `ZNG4WKWT2YM4`) |
| Control 2 | `082191198` | `ARETE ASSOCIATES` | `200` | Returns an array of multiple related recipients; first element `{"recipient_id":"bf13ccef-a441-98ef-cc56-749373b4aed4-C","name":"ARETE ASSOCIATES","duns":"082191198","uei":"DMKEXJ8NQ4C5","amount":25146990.68,"state_province":"CA"}` (matches SBIR.gov UEI `DMKEXJ8NQ4C5`), followed by sibling/child objects (`duns: "795134477"`, `"011691201"`, etc.) |
| Unresolved 1 | `105137159` | `PIXM, INC.` | `200` | `[{"recipient_id":"8938afd6-5da4-e74a-8a83-3a36c010d394-C","name":"PIXM INC","duns":"105137159","uei":"R7GKAL4LXKD9","amount":0,"state_province":"NY"}]` |
| Unresolved 2 | `078488412` | `ORIONS DIGITAL SYSTEMS, INC.` | `200` | `[{"recipient_id":"994cdc37-6a83-2c0b-53c2-90fe94a827e8-C","name":"ORIONS DIGITAL SYSTEMS, INC.","duns":"078488412","uei":"KHKVM139X4V1","amount":0,"state_province":"WA"}]` |
| Unresolved 3 | `072118817` | `Awake Security, Inc` | `200` | `[{"recipient_id":"204d3685-bb82-8c7d-5069-ba38f15e9493-C","name":"AWAKE SECURITY, INC","duns":"072118817","uei":"W1T1WE6JG5M3","amount":0,"state_province":"CA"}]` |
| Unresolved 4 | `080504281` | `Plugnix, LLC` | `200` | `[{"recipient_id":"d59a3bfc-5262-452e-10f4-cebed7f2d1bb-C","name":"PLUGNIX, LLC","duns":"080504281","uei":"R71NAXMFE1H5","amount":0,"state_province":"MD"}]` |
| Unresolved 5 | `081329049` | `PARALLEL DOMAIN INC.` | `400` | `{"detail":"Recipient not found: '081329049'."}` |
| Unresolved 6 | `080674123` | `PROTECTIVE INNOVATIONS, LLC` | `400` | `{"detail":"Recipient not found: '080674123'."}` |
| Unresolved 7 | `081021992` | `FeatureX, Inc.` | `400` | `{"detail":"Recipient not found: '081021992'."}` |

- **Key implementation takeaway:** The `/api/v2/recipient/children/{duns}/` endpoint returns a JSON **array** that can include multiple sibling/child entities (as seen on `082191198`). Any future DUNS-to-UEI lookup using this endpoint must match `item["duns"] == queried_duns` rather than taking element `[0]` unconditionally, and must handle HTTP `400` `Recipient not found`.
- **Non-standard UEI check (`Qunnect LLC`):** Observed one `UEI` in 2018–2026 DoD (`080969063000` on `Qunnect LLC`) consisting of 12 digits (`9-digit DUNS + "000"`) rather than a SAM.gov alphanumeric UEI. Need to verify during USAspending Phase III matching whether this ID appears in SAM/USAspending or if `QUNNECT, INC` (`L3CWM857W9L9`) is the active UEI.

## 6. Phase III Data Source & Schema Probe Findings (Task 3A)
- **USAspending Search & Detail JSON lack `research_code`:** Neither `/api/v2/search/spending_by_award/` nor `/api/v2/awards/{generated_internal_id}/` (`latest_transaction_contract_data`) exposes the FPDS `research` / `research_code` (`SR3`/`ST3`) field. By contrast, USAspending's bulk download CSV (`/api/v2/download/awards/`, `Contracts_PrimeAwardSummaries_*.csv`) **does** include both `research_code` (`SR1`, `SR2`, `SR3`, `ST2`, etc.) and `research` (`SMALL BUSINESS INNOVATION RESEARCH PROGRAM PHASE III ACTION`, etc.).
- **USAspending `keywords` filter OR semantics & false positives:** Passing `keywords: ["SBIR", "Phase III"]` to `spending_by_award` applies logical OR (13,593 DoD contract hits vs 1,519 for `["Phase III"]` alone). First 10 hits under `["SBIR", "Phase III"]` were heavily Phase I/II contracts (`SBIR PHASE I AWARD`, `BASE YEAR SBIR SEQUENTIAL PHASE II`, etc.). Furthermore, keyword searches miss Phase III awards whose descriptions omit `"SBIR"`/`"Phase III"`, while `keywords: ["SBIR"]` in the 1-month download sample returned 94 `SR1/SR2/SR3/ST2` rows plus 6 rows with blank `research_code`. Need to verify whether USAspending's download/bulk API supports filtering directly without `keywords` (e.g., full DoD FY2018–2026 prime awards or FPDS ATOM `RESEARCH:SR3` + `RESEARCH:ST3`).
- **FPDS ATOM feed is live and exposes `RESEARCH:SR3` / `RESEARCH:ST3` directly:** `https://www.fpds.gov/ezsearch/FEEDS/ATOM?s=FPDS&FEEDNAME=PUBLIC&VERSION=1.5.3&q=RESEARCH:SR3` (>= 84,201 records across all agencies/years) and `RESEARCH:ST3` (>= 7,161 records) both returned HTTP `200`. Note: Entry 1 of `RESEARCH:SR3` (`0001`, Executive Office of the President, `THE GALE GROUP INC`, `"HARD COPY AND ON-LINE SUBSCRIPTION..."`) shows that even `SR3` in FPDS can contain misclassified legacy/non-DoD records; filtering by DoD (`departmentID="9700"` / `agencyID="9700"` or `CONTRACTING_AGENCY_ID` / `DEPARTMENT_ID:9700`) and action date is essential.
- **USAspending vs. FPDS for DoD OTAs (`-9-`):** None of the 3 tested `-9-` OTAs (`FA2401-25-9-0013`, `FA8614-23-9-0008`, `FA8650-19-9-9331`) appeared in USAspending `/api/v2/search/spending_by_award/` across any of the 6 award categories (`contracts`, `idvs`, `grants`, `loans`, `direct_payments`, `other_financial_assistance`), whereas the `-C-` control (`FA868424CB013`) did appear under `contracts`. All 3 `-9-` OTAs **did** appear in the FPDS Public ATOM feed when queried by **unhyphenated** `PIID:` (`6`, `8`, and `9` entries respectively; `0` entries when queried with hyphens), stored under `<ns1:OtherTransactionAward>` XML elements rather than `<ns1:award>`. Open question: do Phase III DoD OTAs exist in FPDS under `<OtherTransactionAward>`, and does `RESEARCH:SR3` / `RESEARCH:ST3` in FPDS return `<OtherTransactionAward>` records or only FAR `<award>` records?
- **USAspending `toptier_agencies` naming:** As of `2026-12-12`, `/api/v2/references/toptier_agencies/` lists `"Department of Defense"` (`toptier_code: "097"`, `abbreviation: "DOD"`) and no `"Department of War"` entry.

## 7. Task 3B Guardrail & FPDS `SR3` Slicing Findings (2026-12-12)
- **Track A (`data/raw/usaspending_phase3_all_agencies_2026-12-12.csv`):**
  - Total rows downloaded (`keywords: ["Phase III"]`, all agencies, FY2018–FY2026): **2,790** (`1,714` DoD `awarding_agency_code == "097"`, `1,076` non-DoD federal agencies).
  - `research_code` breakdown: `SR3` = `1,737`, `(blank)` = `850`, `ST3` = `153`, `SR2` = `39`, `SR1` = `7`, `ST2` = `2`, `ST1` = `2`.
  - Classification counts: `is_fpds_coded_usaspending` = `1,890`; `is_strict_desc_match` = `1,878` (`100` flagged `ambiguous_multi_phase_desc`); both = `1,670`; either = `2,098`.
- **Track B `ST3` (`data/raw/fpds_st3_2018_2026_2026-12-12.jsonl`):**
  - Pulled all **3,922** `RESEARCH:ST3 SIGNED_DATE:[2018/01/01,2026/12/31]` transactions (`393` pages, `last_start = 3,920`; `3,037` DoD `9700`).
  - **XML `<IDV>` discovery:** `291` of the `3,922` `ST3` transactions (across 74 pages) are `<ns1:IDV>` (Indefinite Delivery Vehicle) records using `contractID/IDVID/PIID` rather than `<ns1:award>`. `parse_fpds_entry()` has been updated to parse `<IDV>` and `<OtherTransactionIDV>` plus `typeOfContractPricing`; the 74 IDV pages in `ST3` should be re-parsed/refreshed into a clean raw file before final matching.
- **Track B `SR3` Guardrail Triggered (> 25,000 transactions):**
  - `RESEARCH:SR3 SIGNED_DATE:[2018/01/01,2026/12/31]` reported `last_start = 36,030` (~36,031–36,040 transactions across ~3,604 pages), exceeding the 25,000-transaction guardrail. Halted before paginating `SR3`.
  - **Yearly `SIGNED_DATE` slices (`RESEARCH:SR3 SIGNED_DATE:[YYYY/01/01,YYYY/12/31]`):**
    - 2018: `last_start = 2,600` (~2,601–2,610)
    - 2019: `last_start = 2,590` (~2,591–2,600)
    - 2020: `last_start = 3,390` (~3,391–3,400)
    - 2021: `last_start = 3,720` (~3,721–3,730)
    - 2022: `last_start = 4,120` (~4,121–4,130)
    - 2023: `last_start = 4,670` (~4,671–4,680)
    - 2024: `last_start = 5,120` (~5,121–5,130)
    - 2025: `last_start = 5,210` (~5,211–5,220)
    - 2026: `last_start = 4,580` (~4,581–4,590)
  - **DoD-only filter (`DEPARTMENT_ID:9700`):** `RESEARCH:SR3 DEPARTMENT_ID:9700 SIGNED_DATE:[2018/01/01,2026/12/31]` reported `last_start = 23,810` (~23,811–23,820 DoD transactions; `CONTRACTING_AGENCY_ID:9700` returned 0).
  - **`VENDOR_UEI` filter & `OR`-batching:** `VENDOR_UEI:<uei>` works (`UEI:<uei>` returns 0). Batching 40 UEIs with `OR` (`RESEARCH:SR3 SIGNED_DATE:[2018/01/01,2026/12/31] (VENDOR_UEI:... OR ...)`) works cleanly (`URL_LEN = 1,461`). Across all `5,624` DoD SBIR UEIs, 40-UEI batches require **141 initial queries** (+ pagination only on batches with >10 hits), capturing both DoD and interagency `SR3` awards for our cohort, whereas pulling the 9 yearly slices (~3,604 pages) captures the full national `SR3` universe (matched + unmatched external firms).

## 8. Task 3B Matching & Structural Coverage Findings (2026-12-12)
- **Why OTA Phase III count = 0 in `SR3`/`ST3` + USAspending:** Verified on `FA24012590013` (`<ns1:OtherTransactionAward>`) that FPDS OTA XML records do **not** include a `<competition><research>` (`SR1`/`SR2`/`SR3`/`ST3`) element (only `<isFederallyFundedResearchAndDevelopmentCorp>`), and OTAs are absent from USAspending. Therefore, Phase III OTAs cannot be discovered via `RESEARCH:SR3/ST3` or USAspending; if OTA Phase III tracking is needed later, FPDS must be queried by `VENDOR_UEI` without `RESEARCH:SR3` and filtered on `<OtherTransactionAward>` description text.
- **13 IDV-only cohort firms & 13 non-zero civilian IDVs:** `matched_phase3_awards_2018_2026.parquet` spans `1,136` unique cohort UEIs (`1,123` with >= 1 contract/delivery order + `13` with IDV base vehicles only). Across all `521` matched IDVs, `508` carry `$0.00` obligations and `13` civilian IDVs (`10` GSA, `2` NASA, `1` Commerce) carry non-zero `obligatedAmount` summing to `$66,426,752.23` (kept separated from the `$21,680,656,488.15` contracts/orders total in `firm_phase3_rollup_2018_2026.parquet`).
- **Agency name casing across Track A vs. Track B:** FPDS stores uppercase agency names (e.g., `NATIONAL AERONAUTICS AND SPACE ADMINISTRATION`), whereas USAspending stores title-case (`National Aeronautics and Space Administration`). Downstream dashboard aggregations should normalize `awarding_agency_display` (or group by agency code).
- **8 `ultimateParentUEI`-only matches:** Logged as secondary audit only (excluded from primary `6,320` matched awards); review later if corporate M&A attribution is desired.



