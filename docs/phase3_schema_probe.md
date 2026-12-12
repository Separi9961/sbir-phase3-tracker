# Phase III Data Source & Schema Verification Probe (Task 3A)

Run date: `2026-12-12`

## 1. FPDS Public ATOM Feed Reachability & XML Schema

### Query: `RESEARCH:SR3`
- **URL:** `https://www.fpds.gov/ezsearch/FEEDS/ATOM?s=FPDS&FEEDNAME=PUBLIC&VERSION=1.5.3&q=RESEARCH:SR3`
- **HTTP Status:** `200` (Reachable, succeeded)
- **Entries on page 1:** 10
- **Reported pagination / total records:** >= 84,201 (last offset 84,200, up to 84,210)

| Semantic Field | Observed XML Tag Path | Sample Attributes / Text (Entry 1) |
|---|---|---|
| — | `entry/content/award/awardID/awardContractID/PIID` | `0001`  |
| — | `entry/content/award/awardID/awardContractID/agencyID` | `1100` {"name": "EXECUTIVE OFFICE OF THE PRESIDENT"} |
| — | `entry/content/award/awardID/referencedIDVID/PIID` | `OASCOOB9001`  |
| — | `entry/content/award/awardID/referencedIDVID/agencyID` | `1100` {"name": "EXECUTIVE OFFICE OF THE PRESIDENT"} |
| — | `entry/content/award/competition/research` | `SR3` {"description": "SMALL BUSINESS INNOVATION RESEARCH PROGRAM PHASE III ACTION"} |
| — | `entry/content/award/contractData/descriptionOfContractRequirement` | `HARD COPY AND ON-LINE SUBSCRIPTION OR BOOK SERVICES FROM GALE GROUP`  |
| — | `entry/content/award/dollarValues/obligatedAmount` | `5264.24`  |
| — | `entry/content/award/purchaserInformation/contractingOfficeAgencyID` | `1100` {"name": "EXECUTIVE OFFICE OF THE PRESIDENT", "departmentID": "1100", "departmentName": "EXECUTIVE OFFICE OF THE PRESIDENT"} |
| — | `entry/content/award/purchaserInformation/contractingOfficeID` | `EOPOA` {"name": "EXECUTIVE OFFICE OF THE PRESIDENT", "country": "USA"} |
| — | `entry/content/award/relevantContractDates/signedDate` | `2009-06-03 00:00:00`  |
| — | `entry/content/award/totalDollarValues/totalObligatedAmount` | `4470.75`  |
| — | `entry/content/award/vendor/contractingOfficerBusinessSizeDetermination` | `O` {"description": "OTHER THAN SMALL BUSINESS"} |
| — | `entry/content/award/vendor/contractorName` | `GALE GROUP, INC., THE`  |
| — | `entry/content/award/vendor/vendorHeader/vendorName` | `THE GALE GROUP INC`  |
| — | `entry/content/award/vendor/vendorSiteDetails/entityIdentifiers/vendorUEIInformation/UEI` | `MEJJK73EDQN8`  |
| — | `entry/content/award/vendor/vendorSiteDetails/entityIdentifiers/vendorUEIInformation/UEILegalBusinessName` | `THE GALE GROUP INC`  |
| — | `entry/content/award/vendor/vendorSiteDetails/entityIdentifiers/vendorUEIInformation/ultimateParentUEI` | `CCSHDQ6QMAD8`  |
| — | `entry/content/award/vendor/vendorSiteDetails/entityIdentifiers/vendorUEIInformation/ultimateParentUEIName` | `OMERS PRIVATE EQUITY INC`  |
| — | `entry/content/award/vendor/vendorSiteDetails/vendorBusinessTypes/federalGovernment/isFederallyFundedResearchAndDevelopmentCorp` | `false`  |

### Query: `RESEARCH:ST3`
- **URL:** `https://www.fpds.gov/ezsearch/FEEDS/ATOM?s=FPDS&FEEDNAME=PUBLIC&VERSION=1.5.3&q=RESEARCH:ST3`
- **HTTP Status:** `200` (Reachable, succeeded)
- **Entries on page 1:** 10
- **Reported pagination / total records:** >= 7,161 (last offset 7,160, up to 7,170)

| Semantic Field | Observed XML Tag Path | Sample Attributes / Text (Entry 1) |
|---|---|---|
| — | `entry/content/award/awardID/awardContractID/PIID` | `0001`  |
| — | `entry/content/award/awardID/awardContractID/agencyID` | `9700` {"name": "DEPT OF DEFENSE"} |
| — | `entry/content/award/awardID/referencedIDVID/PIID` | `H9222218D0004`  |
| — | `entry/content/award/awardID/referencedIDVID/agencyID` | `9700` {"name": "DEPT OF DEFENSE"} |
| — | `entry/content/award/competition/research` | `ST3` {"description": "SMALL TECHNOLOGY TRANSFER RESEARCH PROGRAM PHASE III"} |
| — | `entry/content/award/contractData/descriptionOfContractRequirement` | `ADVANCED TACTICAL FACIAL RECOGNITION R&D`  |
| — | `entry/content/award/contractData/listOfTreasuryAccounts/treasuryAccount/treasuryAccountSymbol/agencyIdentifier` | `97`  |
| — | `entry/content/award/dollarValues/obligatedAmount` | `158000.00`  |
| — | `entry/content/award/purchaserInformation/contractingOfficeAgencyID` | `97ZS` {"name": "U.S. SPECIAL OPERATIONS COMMAND (USSOCOM)", "departmentID": "9700", "departmentName": "DEPT OF DEFENSE"} |
| — | `entry/content/award/purchaserInformation/contractingOfficeID` | `H92222` {"name": "HQUSSOCOM", "country": "USA"} |
| — | `entry/content/award/purchaserInformation/fundingRequestingAgencyID` | `97ZS` {"name": "U.S. SPECIAL OPERATIONS COMMAND (USSOCOM)", "departmentID": "9700", "departmentName": "DEPT OF DEFENSE"} |
| — | `entry/content/award/relevantContractDates/signedDate` | `2017-12-08 00:00:00`  |
| — | `entry/content/award/totalDollarValues/totalObligatedAmount` | `184311.00`  |
| — | `entry/content/award/vendor/contractingOfficerBusinessSizeDetermination` | `S` {"description": "SMALL BUSINESS"} |
| — | `entry/content/award/vendor/vendorHeader/vendorName` | `SECURE PLANET, INC.`  |
| — | `entry/content/award/vendor/vendorSiteDetails/entityIdentifiers/vendorUEIInformation/UEI` | `N1GBJLDK8LN8`  |
| — | `entry/content/award/vendor/vendorSiteDetails/entityIdentifiers/vendorUEIInformation/UEILegalBusinessName` | `SECURE PLANET, INC.`  |
| — | `entry/content/award/vendor/vendorSiteDetails/entityIdentifiers/vendorUEIInformation/ultimateParentUEI` | `N1GBJLDK8LN8`  |
| — | `entry/content/award/vendor/vendorSiteDetails/entityIdentifiers/vendorUEIInformation/ultimateParentUEIName` | `SECURE PLANET  INC.`  |
| — | `entry/content/award/vendor/vendorSiteDetails/vendorBusinessTypes/federalGovernment/isFederallyFundedResearchAndDevelopmentCorp` | `false`  |

## 2. USAspending Search API & Award Detail Endpoint

- **Query scope:** `Department of Defense` awarding toptier agency, FY2018–FY2026 (`2017-10-01` to `2026-12-31`), `award_type_codes: ["A", "B", "C", "D"]`.
- **Total contract hits for `keywords: ["SBIR", "Phase III"]`:** **13,593** (Note: USAspending treats `keywords` array as logical **OR**, matching any award with `SBIR` OR `Phase III`.)
- **Total contract hits for `keywords: ["Phase III"]` only:** **1,519**

### First 10 Hits (`keywords: ["SBIR", "Phase III"]`) & False-Positive Inspection

| # | Award ID | Recipient Name | UEI | Amount | Description | Screening Note |
|---:|---|---|---|---:|---|---|
| 1 | `W91WFU19P0010` | AQYR TECHNOLOGIES INC | `L3VNZPYBBLV3` | $45,417.81 | SOCEUR SBIR 80CM DISK KIT | Mentions SBIR/STTR without explicit Phase III (matched via OR keyword 'SBIR') |
| 2 | `W91RUS24C0024` | INTEGRATED SOLUTIONS FOR SYSTEMS, INC. | `MPPUC2JZXND3` | $1,999,428.95 | GLOBAL POSITIONING SATELLITE DYNAMIC ANTENNA ARRAY SYSTEM SMALL BUSINESS INNOVATION RESEARCH PHASE III- FORT HUACHUCA, ELECTRONIC PROVING GROUND | Mentions both Phase II and Phase III — verify actual phase |
| 3 | `W91RUS21C0029` | INTELLISENSE SYSTEMS INC | `C4Y5CNN55L37` | $1,099,997.92 | BASE YEAR SBIR SEQUENTIAL PHASE II | Likely false positive (mentions Phase II, not Phase III) |
| 4 | `W91RUS21C0013` | ECHO RIDGE LLC | `JG4JA1SH4N45` | $111,498.02 | SBIR PHASE I AWARD. | Likely false positive (mentions Phase I, not Phase III) |
| 5 | `W91RUS21C0005` | ARCHITECTURE TECHNOLOGY INC | `U2DYBLL85L56` | $111,495.12 | SBIR PHASE 1 BASE - ASCOT | Likely false positive (mentions Phase I, not Phase III) |
| 6 | `W91RUS20C0028` | INTEGRATED SOLUTIONS FOR SYSTEMS, INC. | `MPPUC2JZXND3` | $1,099,998.88 | SECTION 889 - SBIR PHASE II-B SEQUENTIAL PHASE, YEAR 1 OBJECTIVES AND YEAR 2 OBJECTIVES. | Likely false positive (mentions Phase II, not Phase III) |
| 7 | `W91RUS18P0017` | INTELLISENSE SYSTEMS INC | `C4Y5CNN55L37` | $49,998.48 | IGF::OT::IGF SBIR PHASE 1 OPTION OF SPAN DEVELOP | Likely false positive (mentions Phase I, not Phase III) |
| 8 | `W91RUS18C0013` | INTELLISENSE SYSTEMS INC | `C4Y5CNN55L37` | $999,993.00 | SBIR PHASE II SPAN DEVELOPMENT YEAR 1 | Likely false positive (mentions Phase II, not Phase III) |
| 9 | `W91RUS18C0012` | INTEGRATED SOLUTIONS FOR SYSTEMS, INC. | `MPPUC2JZXND3` | $999,994.14 | SBIR PHASE II ARRAY ANTENNA YEAR 1 | Likely false positive (mentions Phase II, not Phase III) |
| 10 | `W91RUS17P0019` | INTEGRATED SOLUTIONS FOR SYSTEMS, INC. | `MPPUC2JZXND3` | $149,935.24 | IGF::OT::IGF SBIR PHASE 1 ANTENNA ARRAY | Likely false positive (mentions Phase I, not Phase III) |

### Award Detail Endpoint (`/api/v2/awards/{generated_internal_id}/`) Inspection (3 Hits)

#### `CONT_AWD_W91RUS24C0024_9700_-NONE-_-NONE-` (`W91RUS24C0024`)
- **Description:** GLOBAL POSITIONING SATELLITE DYNAMIC ANTENNA ARRAY SYSTEM SMALL BUSINESS INNOVATION RESEARCH PHASE III- FORT HUACHUCA, ELECTRONIC PROVING GROUND
- **Top-level JSON keys:** `account_obligations_by_defc, account_outlays_by_defc, awarding_agency, base_and_all_options, base_exercised_options, category, date_signed, description, executive_details, funding_agency, generated_unique_award_id, id, latest_transaction_contract_data, naics_hierarchy, parent_award, period_of_performance, piid, place_of_performance, psc_hierarchy, recipient, subaward_count, total_account_obligation, total_account_outlay, total_obligation, total_outlay, total_subaward_amount, type, type_description`
- **`latest_transaction_contract_data` keys:** `clinger_cohen_act_planning, clinger_cohen_act_planning_description, commercial_item_acquisition, commercial_item_acquisition_description, commercial_item_test_program, commercial_item_test_program_description, consolidated_contract, consolidated_contract_description, construction_wage_rate, construction_wage_rate_description, cost_or_pricing_data, cost_or_pricing_data_description, dod_acquisition_program, dod_acquisition_program_description, dod_claimant_program, dod_claimant_program_description, domestic_or_foreign_entity, domestic_or_foreign_entity_description, evaluated_preference, evaluated_preference_description, extent_competed, extent_competed_description, fair_opportunity_limited, fair_opportunity_limited_description, fed_biz_opps, fed_biz_opps_description, foreign_funding, foreign_funding_description, idv_type_description, information_technology_commercial_item_category, information_technology_commercial_item_category_description, interagency_contracting_authority, interagency_contracting_authority_description, labor_standards, labor_standards_description, major_program, materials_supplies, materials_supplies_description, multi_year_contract, multi_year_contract_description, multiple_or_single_award_description, naics, naics_description, national_interest_action, national_interest_action_description, number_of_offers_received, other_than_full_and_open, other_than_full_and_open_description, price_evaluation_adjustment, product_or_service_code, product_or_service_description, program_acronym, purchase_card_as_payment_method, purchase_card_as_payment_method_description, referenced_idv_agency_desc, referenced_idv_agency_iden, sea_transportation, sea_transportation_description, small_business_competitive, solicitation_identifier, solicitation_procedures, solicitation_procedures_description, subcontracting_plan, subcontracting_plan_description, type_of_contract_pricing, type_of_contract_pricing_description, type_of_idc_description, type_set_aside, type_set_aside_description`
- **Keys/values matching `research`, `sbir`, `sttr`, or `phase`:**
  - `description` = `'GLOBAL POSITIONING SATELLITE DYNAMIC ANTENNA ARRAY SYSTEM SMALL BUSINESS INNOVATION RESEARCH PHASE III- FORT HUACHUCA, ELECTRONIC PROVING GROUND'`

#### `CONT_AWD_W91QV125CA050_9700_-NONE-_-NONE-` (`W91QV125CA050`)
- **Description:** ANC SAHNC WING WALL PHASE III
- **Top-level JSON keys:** `account_obligations_by_defc, account_outlays_by_defc, awarding_agency, base_and_all_options, base_exercised_options, category, date_signed, description, executive_details, funding_agency, generated_unique_award_id, id, latest_transaction_contract_data, naics_hierarchy, parent_award, period_of_performance, piid, place_of_performance, psc_hierarchy, recipient, subaward_count, total_account_obligation, total_account_outlay, total_obligation, total_outlay, total_subaward_amount, type, type_description`
- **`latest_transaction_contract_data` keys:** `clinger_cohen_act_planning, clinger_cohen_act_planning_description, commercial_item_acquisition, commercial_item_acquisition_description, commercial_item_test_program, commercial_item_test_program_description, consolidated_contract, consolidated_contract_description, construction_wage_rate, construction_wage_rate_description, cost_or_pricing_data, cost_or_pricing_data_description, dod_acquisition_program, dod_acquisition_program_description, dod_claimant_program, dod_claimant_program_description, domestic_or_foreign_entity, domestic_or_foreign_entity_description, evaluated_preference, evaluated_preference_description, extent_competed, extent_competed_description, fair_opportunity_limited, fair_opportunity_limited_description, fed_biz_opps, fed_biz_opps_description, foreign_funding, foreign_funding_description, idv_type_description, information_technology_commercial_item_category, information_technology_commercial_item_category_description, interagency_contracting_authority, interagency_contracting_authority_description, labor_standards, labor_standards_description, major_program, materials_supplies, materials_supplies_description, multi_year_contract, multi_year_contract_description, multiple_or_single_award_description, naics, naics_description, national_interest_action, national_interest_action_description, number_of_offers_received, other_than_full_and_open, other_than_full_and_open_description, price_evaluation_adjustment, product_or_service_code, product_or_service_description, program_acronym, purchase_card_as_payment_method, purchase_card_as_payment_method_description, referenced_idv_agency_desc, referenced_idv_agency_iden, sea_transportation, sea_transportation_description, small_business_competitive, solicitation_identifier, solicitation_procedures, solicitation_procedures_description, subcontracting_plan, subcontracting_plan_description, type_of_contract_pricing, type_of_contract_pricing_description, type_of_idc_description, type_set_aside, type_set_aside_description`
- **Keys/values matching `research`, `sbir`, `sttr`, or `phase`:**
  - `description` = `'ANC SAHNC WING WALL PHASE III'`

#### `CONT_AWD_W91WFU19P0010_9700_-NONE-_-NONE-` (`W91WFU19P0010`)
- **Description:** SOCEUR SBIR 80CM DISK KIT
- **Top-level JSON keys:** `account_obligations_by_defc, account_outlays_by_defc, awarding_agency, base_and_all_options, base_exercised_options, category, date_signed, description, executive_details, funding_agency, generated_unique_award_id, id, latest_transaction_contract_data, naics_hierarchy, parent_award, period_of_performance, piid, place_of_performance, psc_hierarchy, recipient, subaward_count, total_account_obligation, total_account_outlay, total_obligation, total_outlay, total_subaward_amount, type, type_description`
- **`latest_transaction_contract_data` keys:** `clinger_cohen_act_planning, clinger_cohen_act_planning_description, commercial_item_acquisition, commercial_item_acquisition_description, commercial_item_test_program, commercial_item_test_program_description, consolidated_contract, consolidated_contract_description, construction_wage_rate, construction_wage_rate_description, cost_or_pricing_data, cost_or_pricing_data_description, dod_acquisition_program, dod_acquisition_program_description, dod_claimant_program, dod_claimant_program_description, domestic_or_foreign_entity, domestic_or_foreign_entity_description, evaluated_preference, evaluated_preference_description, extent_competed, extent_competed_description, fair_opportunity_limited, fair_opportunity_limited_description, fed_biz_opps, fed_biz_opps_description, foreign_funding, foreign_funding_description, idv_type_description, information_technology_commercial_item_category, information_technology_commercial_item_category_description, interagency_contracting_authority, interagency_contracting_authority_description, labor_standards, labor_standards_description, major_program, materials_supplies, materials_supplies_description, multi_year_contract, multi_year_contract_description, multiple_or_single_award_description, naics, naics_description, national_interest_action, national_interest_action_description, number_of_offers_received, other_than_full_and_open, other_than_full_and_open_description, price_evaluation_adjustment, product_or_service_code, product_or_service_description, program_acronym, purchase_card_as_payment_method, purchase_card_as_payment_method_description, referenced_idv_agency_desc, referenced_idv_agency_iden, sea_transportation, sea_transportation_description, small_business_competitive, solicitation_identifier, solicitation_procedures, solicitation_procedures_description, subcontracting_plan, subcontracting_plan_description, type_of_contract_pricing, type_of_contract_pricing_description, type_of_idc_description, type_set_aside, type_set_aside_description`
- **Keys/values matching `research`, `sbir`, `sttr`, or `phase`:**
  - `description` = `'SOCEUR SBIR 80CM DISK KIT'`

## 3. USAspending Download API Schema Check (1-Month Micro-Sample)

- **Job filter:** `2025-01-01` to `2025-01-31` (`action_date`), `Department of Defense`, `prime_award_types: ["A", "B", "C", "D"]`, `keywords: ["SBIR"]`.
- **Cached CSV:** `data/raw/probe_usaspending_2026-12-12.csv`
- **Zip members:** `Contracts_PrimeAwardSummaries_2026-12-12_H17M17S30_1.csv, Assistance_PrimeAwardSummaries_2026-12-12_H17M17S38_1.csv, Contracts_Subawards_2026-12-12_H17M17S44_1.csv, Assistance_Subawards_2026-12-12_H17M17S50_1.csv`
- **Row count:** 100 rows | **Total columns:** 286

### Columns Matching `research | sbir | uei | duns | piid | award_id | obligat | description | type`

- `award_id_piid`
- `parent_award_id_piid`
- `obligated_amount_from_COVID-19_supplementals`
- `obligated_amount_from_IIJA_supplemental`
- `total_obligated_amount`
- `foreign_funding_description`
- `sam_exception_description`
- `recipient_uei`
- `recipient_duns`
- `recipient_parent_uei`
- `recipient_parent_duns`
- `award_type_code`
- `award_type`
- `idv_type_code`
- `idv_type`
- `multiple_or_single_award_idv_code`
- `multiple_or_single_award_idv`
- `type_of_idc_code`
- `type_of_idc`
- `type_of_contract_pricing_code`
- `type_of_contract_pricing`
- `prime_award_base_transaction_description`
- `inherently_governmental_functions_description`
- `product_or_service_code_description`
- `dod_claimant_program_description`
- `naics_description`
- `dod_acquisition_program_description`
- `type_of_set_aside_code`
- `type_of_set_aside`
- `research_code`
- `research`
- `parent_award_type_code`
- `parent_award_type`
- `federally_funded_research_and_development_corp`
- `organizational_type`

### Unique Non-Null Values in Research Column(s)

- **`research_code`:**
  - `SR2`: 43 rows
  - `SR1`: 40 rows
  - `SR3`: 9 rows
  - `ST2`: 2 rows
- **`research`:**
  - `SMALL BUSINESS INNOVATION RESEARCH PROGRAM PHASE II ACTION`: 43 rows
  - `SMALL BUSINESS INNOVATION RESEARCH PROGRAM PHASE I ACTION`: 40 rows
  - `SMALL BUSINESS INNOVATION RESEARCH PROGRAM PHASE III ACTION`: 9 rows
  - `SMALL TECHNOLOGY TRANSFER RESEARCH PROGRAM PHASE II`: 2 rows
- **`federally_funded_research_and_development_corp`:**
  - `f`: 100 rows

## 4. OTA (`-9-`) Visibility Check vs. `-C-` Control

- **Search IDs sent (with & without hyphens):** `FA2401-25-9-0013, FA24012590013, FA8614-23-9-0008, FA86142390008, FA8650-19-9-9331, FA86501999331, FA8684-24-C-B013, FA868424CB013`

### USAspending `/api/v2/search/spending_by_award/` Results Across All Award Categories

| Category | Award Type Codes Queried | Hits Returned | Matched Award IDs / Notes |
|---|---|---:|---|
| `contracts` | `A, B, C, D` | 1 | `FA868424CB013` (None, IDAHO SCIENTIFIC LLC, $28,368,885.00) |
| `loans` | `07, 08, F003, F004` | 0 | 0 hits |
| `idvs` | `IDV_A, IDV_B, IDV_B_A, IDV_B_B, IDV_B_C, IDV_C, IDV_D, IDV_E` | 0 | 0 hits |
| `grants` | `02, 03, 04, 05, F001, F002` | 0 | 0 hits |
| `other_financial_assistance` | `09, F005, 11, -1, F008, F009, F010` | 0 | 0 hits |
| `direct_payments` | `06, 10, F006, F007` | 0 | 0 hits |

### Supplementary: FPDS Public ATOM Feed `PIID:` Check for the Same 4 Awards

| SBIR.gov Contract PIID | Description | Hyphenated `PIID:` Entries | Unhyphenated `PIID:` Entries |
|---|---|---:|---:|
| `FA2401-25-9-0013` | OTA (-9-) UMBRA LAB, INC | 0 | 6 |
| `FA8614-23-9-0008` | OTA (-9-) ARCHER AVIATION INC | 0 | 8 |
| `FA8650-19-9-9331` | OTA (-9-) HEDRON SPACE INC. | 0 | 9 |
| `FA8684-24-C-B013` | Control (-C-) IDAHO SCIENTIFIC LLC | 0 | 10 |
