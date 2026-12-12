export interface LagMethodology {
  matched_phase2_firms_total: number;
  pre2018_p2_carryover_firms: number;
  p3_signed_before_earliest_2018_p2: number;
  p3_eff_before_earliest_2018_p2: number;
  valid_pair_count_p3_ge_p2_signed: number;
  clean_no_carryover_valid_count: number;
  excluded_from_clean_lag_count: number;
  median_earliest_p2_to_p3_months_all_valid: number;
  median_recent_prior_p2_to_p3_months_all_valid: number;
  median_earliest_p2_to_p3_months_clean_no_carryover: number;
  median_recent_prior_p2_to_p3_months_clean_no_carryover: number;
  p25_earliest_clean_mo: number;
  p75_earliest_clean_mo: number;
}

export interface CohortYearRow {
  first_phase2_year: number;
  maturity_band: string;
  phase2_firms: number;
  converted_firms: number;
  conversion_rate_pct: number;
  phase3_contract_count: number;
  net_federal_obligations: number;
  median_clean_lag_months: number | null;
}

export interface MaturityBandRow {
  maturity_band: string;
  phase2_firms: number;
  converted_firms: number;
  conversion_rate_pct: number;
  phase3_contract_count: number;
  net_federal_obligations: number;
  median_clean_lag_months: number | null;
}

export interface PathwayRow {
  pathway: string;
  phase2_firms: number;
  converted_firms: number;
  conversion_rate_pct: number;
  phase3_contract_count: number;
  net_federal_obligations: number;
  median_clean_lag_months: number | null;
  median_all_valid_lag_months: number | null;
}

export interface CohortMaturityData {
  lag_methodology: LagMethodology;
  by_first_phase2_year: CohortYearRow[];
  by_maturity_band: MaturityBandRow[];
  standard_vs_d2p2: PathwayRow[];
}

export interface BranchRow {
  primary_branch: string;
  phase2_firms: number;
  converted_firms: number;
  conversion_rate_pct: number;
  phase3_contract_count: number;
  net_federal_obligations: number;
  median_clean_lag_months: number | null;
}

export interface OfficeRow {
  contracting_office_id: string;
  office_name: string;
  contract_count: number;
  unique_firms: number;
  net_federal_obligations: number;
}

export interface BranchAndOfficesData {
  attribution_note: string;
  by_originating_branch: BranchRow[];
  top15_dod_offices_by_contract_count: OfficeRow[];
  top15_dod_offices_by_net_obligations: OfficeRow[];
  total_dod_phase3_contracts: number;
  total_dod_unique_contracting_offices: number;
}

export interface DodVsInteragencyRow {
  segment: string;
  contract_count: number;
  share_of_contracts_pct: number;
  unique_firms: number;
  net_federal_obligations: number;
  share_of_obligations_pct: number;
}

export interface CanonicalAgencyRow {
  canonical_agency: string;
  is_dod: boolean;
  contract_count: number;
  unique_firms: number;
  net_federal_obligations: number;
}

export interface BranchToCivilianRow {
  originating_dod_branch: string;
  receiving_agency: string;
  contract_count: number;
  unique_firms: number;
  net_federal_obligations: number;
}

export interface InteragencyCrossoverData {
  dod_vs_interagency_summary: DodVsInteragencyRow[];
  all_canonical_agencies: CanonicalAgencyRow[];
  top10_civilian_agencies: string[];
  branch_to_civilian_matrix: BranchToCivilianRow[];
}

export interface PricingFamilyRow {
  pricing_family: string;
  contract_count: number;
  share_of_contracts_pct: number;
  net_federal_obligations: number;
  share_of_obligations_pct: number;
  detail_breakdown: Record<string, number>;
}

export interface PricingCoverageRow {
  source_track: string;
  total_contracts: number;
  pricing_reported_count: number;
  pricing_missing_count: number;
  coverage_rate_pct: number;
}

export interface PricingTypesData {
  by_pricing_family: PricingFamilyRow[];
  coverage_by_track: PricingCoverageRow[];
}

export interface Sec4BucketRow {
  peak_annual_phase1_d2p2_bucket: string;
  firm_count: number;
  share_of_cohort_firms_pct: number;
  firms_with_phase3_count: number;
  total_phase1_d2p2_awards: number;
  share_of_phase1_d2p2_awards_pct: number;
  phase3_contract_count: number;
  phase3_net_obligations: number;
  share_of_phase3_obligations_pct: number;
}

export interface Pl11983LensesData {
  sec4_proposal_cap_exposure: {
    definition: string;
    total_cohort_firms: number;
    total_phase1_d2p2_awards: number;
    buckets: Sec4BucketRow[];
  };
  sec3_strategic_breakthrough_pool: {
    definition: string;
    total_firms_ge2_p2_2021_2025: number;
    firms_with_zero_phase3_obligations: number;
    firms_already_with_positive_phase3_obligations: number;
    firms_with_net_negative_phase3_obligations: number;
    by_primary_dod_branch: { primary_branch: string; firm_count: number }[];
    by_state: { state: string; firm_count: number }[];
  };
}

export interface MethodologyAuditData {
  kpis: {
    sbir_cohort_awards_2018_2026: number;
    sbir_cohort_unique_ueis: number;
    sbir_phase2_firms: number;
    sbir_phase1_only_firms: number;
    phase2_firms_converted_to_phase3_contracts: number;
    phase2_firm_conversion_rate_pct: number;
    phase2_converted_net_obligations: number;
    phase1_only_firms_with_phase3_contracts: number;
    firms_with_idv_only: number;
    full_matched_cohort_firms: number;
    matched_phase3_contracts_orders: number;
    matched_phase3_idvs_separated: number;
    net_federal_obligations_contracts_orders: number;
    net_federal_obligations_idvs_separated: number;
    median_clean_lag_months: number;
  };
  pipeline_funnel: {
    stage: string;
    count: number;
    note: string;
  }[];
  pre2018_carryover_audit: {
    matched_phase2_firms_with_pre2018_dod_p2: number;
    matched_phase1_only_firms_with_pre2018_dod_p2: number;
    all_3559_phase2_firms_with_pre2018_dod_p2: number;
    all_2065_phase1_only_firms_with_pre2018_dod_p2: number;
    lag_summary: LagMethodology;
  };
  negative_obligations_audit: {
    total_contracts: number;
    net_positive_count: number;
    net_positive_obligations: number;
    net_zero_count: number;
    net_negative_count: number;
    net_negative_obligations: number;
    net_federal_obligations_total: number;
    neg_earliest_fpds_signed_pre2018: number;
    neg_in_track_a_count: number;
    neg_usa_base_date_pre2018: number;
    neg_all_fpds_tx_negative_closeouts: number;
    total_negative_mod_transactions: number;
    contracts_with_any_negative_mod: number;
  };
  confidence_tiers: {
    confidence_tier: string;
    all_matched_records_incl_idvs: number;
    share_of_all_matched_pct: number;
    contracts_orders_only: number;
    share_of_contracts_pct: number;
    net_federal_obligations: number;
    ambiguous_multi_phase_desc_count: number;
  }[];
  ambiguous_description_matched_samples: {
    piid: string;
    is_idv: boolean;
    canonical_agency: string;
    net_federal_obligations: number;
    earliest_action_date: string;
    award_base_action_date: string | null;
    description: string;
  }[];
  secondary_parent_uei_matches_excluded: number;
  ota_visibility: {
    matched_phase3_ota_count: number;
    top10_phase2_awards_ota_count: number;
    explanation: string;
  };
  idv_separation: {
    matched_idv_count: number;
    nonzero_idv_count: number;
    idv_net_obligations: number;
  };
}

export interface AnalyticsBundle {
  cohortMaturity: CohortMaturityData;
  branchAndOffices: BranchAndOfficesData;
  interagencyCrossover: InteragencyCrossoverData;
  pricingTypes: PricingTypesData;
  pl11983Lenses: Pl11983LensesData;
  methodologyAudit: MethodologyAuditData;
}
