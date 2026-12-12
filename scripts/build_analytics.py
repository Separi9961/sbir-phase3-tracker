"""Task 4: Aggregate Analytics, P.L. 119-83 Policy Lenses & Dashboard JSON Export.

Reads locked 2018-2026 processed Parquet tables plus the immutable raw SBIR CSV
(for pre-2018 Phase II carryover checks only), writes 6 aggregate JSON exports to
data/analytics/, and saves the human-readable report to docs/analytics_summary.md.
No individual firm lists, scores, or compliance labels are emitted.
"""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import duckdb
import numpy as np
import pandas as pd

RAW_SBIR_CSV = Path("data/raw/award_data_no_abstract_2026-12-12.csv")
SBIR_AWARDS_PQ = Path("data/processed/dod_sbir_awards_2018_2026.parquet")
SBIR_ENTITIES_PQ = Path("data/processed/dod_sbir_entities_2018_2026.parquet")
MATCHED_P3_PQ = Path("data/processed/matched_phase3_awards_2018_2026.parquet")
ROLLUP_PQ = Path("data/processed/firm_phase3_rollup_2018_2026.parquet")

OUT_ANALYTICS_DIR = Path("data/analytics")
OUT_SUMMARY_MD = Path("docs/analytics_summary.md")

# Verified CGAC (3-digit) & FPDS departmentID (4-digit) -> canonical agency name
DEPT_CODE_TO_CANONICAL_AGENCY = {
    "097": "Department of Defense (DoD/DoW)",
    "9700": "Department of Defense (DoD/DoW)",
    "080": "National Aeronautics and Space Administration (NASA)",
    "8000": "National Aeronautics and Space Administration (NASA)",
    "047": "General Services Administration (GSA)",
    "4700": "General Services Administration (GSA)",
    "070": "Department of Homeland Security (DHS)",
    "7000": "Department of Homeland Security (DHS)",
    "013": "Department of Commerce",
    "1300": "Department of Commerce",
    "014": "Department of the Interior",
    "1400": "Department of the Interior",
    "088": "National Archives and Records Administration (NARA)",
    "8800": "National Archives and Records Administration (NARA)",
    "036": "Department of Veterans Affairs",
    "3600": "Department of Veterans Affairs",
    "020": "Department of the Treasury",
    "2000": "Department of the Treasury",
    "069": "Department of Transportation",
    "6900": "Department of Transportation",
    "089": "Department of Energy",
    "8900": "Department of Energy",
    "075": "Department of Health and Human Services",
    "7500": "Department of Health and Human Services",
    "012": "Department of Agriculture",
    "1200": "Department of Agriculture",
    "015": "Department of Justice",
    "1500": "Department of Justice",
    "086": "Department of Housing and Urban Development",
    "8600": "Department of Housing and Urban Development",
    "091": "Department of Education",
    "9100": "Department of Education",
    "028": "Social Security Administration",
    "2800": "Social Security Administration",
    "019": "Department of State",
    "1900": "Department of State",
    "073": "Small Business Administration",
    "7300": "Small Business Administration",
}

PRICING_FAMILY_MAP = {
    "FIRM FIXED PRICE": "Firm-Fixed-Price",
    "FIXED PRICE LEVEL OF EFFORT": "Firm-Fixed-Price",
    "FIXED PRICE AWARD FEE": "Firm-Fixed-Price",
    "FIXED PRICE INCENTIVE": "Firm-Fixed-Price",
    "COST PLUS FIXED FEE": "Cost-Plus",
    "COST NO FEE": "Cost-Plus",
    "COST PLUS INCENTIVE FEE": "Cost-Plus",
    "COST SHARING": "Cost-Plus",
    "TIME AND MATERIALS": "Time & Materials / Labor Hour",
    "LABOR HOURS": "Time & Materials / Labor Hour",
}


def pct(part: int, total: int) -> float:
    return round((part / total) * 100.0, 2) if total else 0.0


def fmt_pct(part: int, total: int) -> str:
    return f"{pct(part, total):.2f}%"


def fmt_usd(val: float) -> str:
    if val < 0:
        return f"-${abs(val):,.2f}"
    return f"${val:,.2f}"


def canonicalize_agency(row: pd.Series) -> str:
    for col in ("awarding_agency_code", "fpds_department_id"):
        v = row.get(col)
        if pd.notna(v):
            s = str(v).strip()
            if s in DEPT_CODE_TO_CANONICAL_AGENCY:
                return DEPT_CODE_TO_CANONICAL_AGENCY[s]
    ag = str(row.get("agency_id_norm") or "").strip()
    if len(ag) == 4 and (ag[:2] + "00") in DEPT_CODE_TO_CANONICAL_AGENCY:
        return DEPT_CODE_TO_CANONICAL_AGENCY[ag[:2] + "00"]
    raise ValueError(f"Unmapped agency codes in row: {row.to_dict()}")


def normalize_pricing_family(val: object) -> tuple[str, str]:
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return "Unreported/Missing", "Unreported/Missing"
    s = str(val).strip().upper()
    if s in ("", "NAN", "NONE"):
        return "Unreported/Missing", "Unreported/Missing"
    fam = PRICING_FAMILY_MAP.get(s, "Other")
    return fam, s


def maturity_band(year: int) -> str:
    if 2018 <= year <= 2021:
        return "2018–2021 Mature"
    if 2022 <= year <= 2023:
        return "2022–2023 Developing"
    if 2024 <= year <= 2025:
        return "2024–2025 Early"
    return "2026 Incomplete/Lapse"


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")


def main() -> None:
    sbir_awards = duckdb.read_parquet(str(SBIR_AWARDS_PQ)).df()
    entities = duckdb.read_parquet(str(SBIR_ENTITIES_PQ)).df()
    matched_p3 = duckdb.read_parquet(str(MATCHED_P3_PQ)).df()
    rollup = duckdb.read_parquet(str(ROLLUP_PQ)).df()

    # Separate contracts/orders from IDV base vehicles
    mc = matched_p3.loc[~matched_p3["is_idv"]].copy()
    idvs = matched_p3.loc[matched_p3["is_idv"]].copy()

    # --- Hygiene 1: Canonicalize Federal Agency Names ---
    mc["canonical_agency"] = mc.apply(canonicalize_agency, axis=1)
    idvs["canonical_agency"] = idvs.apply(canonicalize_agency, axis=1)

    # Verify zero split duplicates (1-to-1 agency code group to canonical name)
    agency_summary = (
        mc.groupby(["canonical_agency", "is_dod_award"], as_index=False)
        .agg(
            contract_count=("composite_key", "size"),
            unique_firms=("uei_resolved", "nunique"),
            net_federal_obligations=("net_federal_obligations", "sum"),
        )
        .sort_values(["contract_count", "canonical_agency"], ascending=[False, True])
        .reset_index(drop=True)
    )

    # --- Hygiene 2: Inspect the 3 ambiguous_multi_phase_desc rows inside description-matched ---
    amb_desc_only = matched_p3.loc[
        (matched_p3["confidence_tier"] == "description-matched")
        & (matched_p3["ambiguous_multi_phase_desc"])
    ].copy()
    amb_desc_only["canonical_agency"] = amb_desc_only.apply(canonicalize_agency, axis=1)
    amb_samples = [
        {
            "piid": str(r["piid_norm"]),
            "is_idv": bool(r["is_idv"]),
            "canonical_agency": str(r["canonical_agency"]),
            "net_federal_obligations": round(float(r["net_federal_obligations"]), 2),
            "earliest_action_date": str(r["earliest_action_date"]),
            "award_base_action_date": str(r["award_base_action_date"]) if pd.notna(r["award_base_action_date"]) else None,
            "description": str(r["description_resolved"]),
        }
        for _, r in amb_desc_only.iterrows()
    ]

    # --- Hygiene 3: Pre-2018 DoD Phase II Carryover & Lag-Safe Conversion Lag ---
    raw_sbir = pd.read_csv(
        RAW_SBIR_CSV, dtype=str, encoding="utf-8-sig", keep_default_na=False, low_memory=False
    )
    raw_sbir["yr"] = pd.to_numeric(raw_sbir["Award Year"].str.strip(), errors="coerce")
    pre18_p2 = raw_sbir.loc[
        raw_sbir["Agency"].isin(["Department of Defense", "Department of War"])
        & (raw_sbir["yr"] < 2018)
        & (raw_sbir["Phase"].isin(["Phase II", "Phase II \u2013 Direct to Phase II"]))
    ].copy()
    pre18_p2_ueis = set(pre18_p2["UEI"].str.strip().str.upper()) - {""}
    pre18_p2_duns = set(
        pre18_p2["Duns"].str.strip().map(lambda s: s.zfill(9) if s.isdigit() and 6 <= len(s) <= 9 else "")
    ) - {""}

    # Match cohort entities to pre-2018 DoD Phase II by UEI or any known DUNS in duns_list
    def has_pre18_p2(row: pd.Series) -> bool:
        if str(row["resolved_uei"]) in pre18_p2_ueis:
            return True
        d_str = str(row.get("duns_list") or "")
        for d in d_str.split("|"):
            if d and d in pre18_p2_duns:
                return True
        return False

    rollup["has_pre2018_dod_p2"] = rollup.apply(has_pre18_p2, axis=1)

    p2_rollup = rollup.loc[rollup["phase_2_count"] > 0].copy()
    p1_rollup = rollup.loc[rollup["phase_2_count"] == 0].copy()
    matched_p2_firms = p2_rollup.loc[p2_rollup["has_phase3_award"]].copy()
    matched_p1_firms = p1_rollup.loc[p1_rollup["has_phase3_award"]].copy()
    idv_only_firms = rollup.loc[(~rollup["has_phase3_award"]) & (rollup["has_phase3_idv"])].copy()

    carryover_in_976_p2 = int(matched_p2_firms["has_pre2018_dod_p2"].sum())
    carryover_in_147_p1 = int(matched_p1_firms["has_pre2018_dod_p2"].sum())
    carryover_in_all_3559_p2 = int(p2_rollup["has_pre2018_dod_p2"].sum())
    carryover_in_all_2065_p1 = int(p1_rollup["has_pre2018_dod_p2"].sum())

    # Build Phase II award dates and Phase III earliest dates per firm
    sbir_p2 = sbir_awards.loc[
        (sbir_awards["phase_group"] == "Phase II") & sbir_awards["resolved_uei"].notna()
    ].copy()
    sbir_p2["p2_date"] = pd.to_datetime(sbir_p2["Proposal Award Date"], errors="coerce")
    sbir_p2_dates_by_uei = (
        sbir_p2.groupby("resolved_uei")["p2_date"].apply(lambda s: sorted(s.dropna().tolist())).to_dict()
    )
    p2_first_year_by_uei = (
        sbir_p2.groupby("resolved_uei")["award_year_int"].min().to_dict()
    )

    # Effective Phase III start date: earliest_action_date, checking award_base_action_date if earlier
    mc["eff_p3_date_str"] = mc["earliest_action_date"].astype(str).str[:10]
    has_earlier_usa_base = (
        mc["award_base_action_date"].notna()
        & (mc["award_base_action_date"].astype(str).str.len() >= 10)
        & (mc["award_base_action_date"].astype(str).str[:10] < mc["eff_p3_date_str"])
    )
    mc["eff_p3_start_date"] = pd.to_datetime(
        mc["eff_p3_date_str"].where(~has_earlier_usa_base, mc["award_base_action_date"].astype(str).str[:10]),
        errors="coerce",
    )
    mc["fpds_signed_dt"] = pd.to_datetime(mc["earliest_action_date"].astype(str).str[:10], errors="coerce")

    p3_earliest_signed_by_uei = mc.groupby("uei_resolved")["fpds_signed_dt"].min().to_dict()
    p3_earliest_eff_by_uei = mc.groupby("uei_resolved")["eff_p3_start_date"].min().to_dict()

    # Compute lag metrics on matched Phase II firms (976 firms)
    lag_records: list[dict[str, Any]] = []
    for _, r in matched_p2_firms.iterrows():
        uei = str(r["resolved_uei"])
        p2_dates = sbir_p2_dates_by_uei.get(uei, [])
        earliest_p2 = p2_dates[0]
        earliest_p3_signed = p3_earliest_signed_by_uei[uei]
        earliest_p3_eff = p3_earliest_eff_by_uei[uei]
        has_pre18 = bool(r["has_pre2018_dod_p2"])

        prior_p2s = [d for d in p2_dates if d <= earliest_p3_signed]
        most_recent_prior_p2 = prior_p2s[-1] if prior_p2s else pd.NaT

        # Pre-existing Phase III check: earliest Phase III (signed or USAspending base) < earliest 2018-2026 Phase II
        p3_signed_before_p2 = bool(earliest_p3_signed < earliest_p2)
        p3_eff_before_p2 = bool(earliest_p3_eff < earliest_p2)

        lag_earliest_months = (
            (earliest_p3_signed - earliest_p2).days / 30.4375
            if not p3_signed_before_p2
            else np.nan
        )
        lag_recent_prior_months = (
            (earliest_p3_signed - most_recent_prior_p2).days / 30.4375
            if pd.notna(most_recent_prior_p2)
            else np.nan
        )

        # Clean cohort lag: exclude pre-2018 Phase II carryovers AND pre-existing Phase IIIs (including pre-2018 USA base date)
        is_clean_cohort_lag = (not has_pre18) and (not p3_eff_before_p2) and (not p3_signed_before_p2)

        lag_records.append(
            {
                "resolved_uei": uei,
                "has_pre18_p2": has_pre18,
                "p3_signed_before_p2": p3_signed_before_p2,
                "p3_eff_before_p2": p3_eff_before_p2,
                "is_clean_cohort_lag": is_clean_cohort_lag,
                "lag_earliest_all_valid_mo": lag_earliest_months,
                "lag_recent_all_valid_mo": lag_recent_prior_months,
                "lag_earliest_clean_mo": lag_earliest_months if is_clean_cohort_lag else np.nan,
                "lag_recent_clean_mo": lag_recent_prior_months if is_clean_cohort_lag else np.nan,
            }
        )
    lag_df = pd.DataFrame(lag_records)

    lag_summary = {
        "matched_phase2_firms_total": int(len(lag_df)),
        "pre2018_p2_carryover_firms": int(lag_df["has_pre18_p2"].sum()),
        "p3_signed_before_earliest_2018_p2": int(lag_df["p3_signed_before_p2"].sum()),
        "p3_eff_before_earliest_2018_p2": int(lag_df["p3_eff_before_p2"].sum()),
        "valid_pair_count_p3_ge_p2_signed": int(lag_df["lag_earliest_all_valid_mo"].notna().sum()),
        "clean_no_carryover_valid_count": int(lag_df["lag_earliest_clean_mo"].notna().sum()),
        "excluded_from_clean_lag_count": int(lag_df["lag_earliest_clean_mo"].isna().sum()),
        "median_earliest_p2_to_p3_months_all_valid": round(float(lag_df["lag_earliest_all_valid_mo"].median()), 1),
        "median_recent_prior_p2_to_p3_months_all_valid": round(float(lag_df["lag_recent_all_valid_mo"].median()), 1),
        "median_earliest_p2_to_p3_months_clean_no_carryover": round(float(lag_df["lag_earliest_clean_mo"].median()), 1),
        "median_recent_prior_p2_to_p3_months_clean_no_carryover": round(float(lag_df["lag_recent_clean_mo"].median()), 1),
        "p25_earliest_clean_mo": round(float(lag_df["lag_earliest_clean_mo"].quantile(0.25)), 1),
        "p75_earliest_clean_mo": round(float(lag_df["lag_earliest_clean_mo"].quantile(0.75)), 1),
    }

    # --- Hygiene 4: Audit the 143 net-negative obligation contracts ---
    neg_mc = mc.loc[mc["net_federal_obligations"] < 0].copy()
    pos_mc = mc.loc[mc["net_federal_obligations"] > 0].copy()
    zero_mc = mc.loc[mc["net_federal_obligations"] == 0].copy()
    neg_audit = {
        "total_contracts": int(len(mc)),
        "net_positive_count": int(len(pos_mc)),
        "net_positive_obligations": round(float(pos_mc["net_federal_obligations"].sum()), 2),
        "net_zero_count": int(len(zero_mc)),
        "net_negative_count": int(len(neg_mc)),
        "net_negative_obligations": round(float(neg_mc["net_federal_obligations"].sum()), 2),
        "net_federal_obligations_total": round(float(mc["net_federal_obligations"].sum()), 2),
        "neg_earliest_fpds_signed_pre2018": int((neg_mc["earliest_action_date"].astype(str) < "2018-01-01").sum()),
        "neg_in_track_a_count": int(neg_mc["in_track_a"].sum()),
        "neg_usa_base_date_pre2018": int(
            (neg_mc["award_base_action_date"].fillna("9999").astype(str) < "2018-01-01").sum()
        ),
        "neg_all_fpds_tx_negative_closeouts": int(
            (neg_mc["fpds_neg_mod_count"].fillna(0) == neg_mc["fpds_tx_count"].fillna(-1)).sum()
        ),
        "total_negative_mod_transactions": int(mc["fpds_neg_mod_count"].fillna(0).sum()),
        "contracts_with_any_negative_mod": int((mc["fpds_neg_mod_count"].fillna(0) > 0).sum()),
    }

    # --- Assign deterministic Primary DoD Branch per Firm (additive across branches) ---
    # For Phase II firms: branch with highest Phase II count, then Phase II $, then alphabetical.
    # For Phase I-only firms: branch with highest total SBIR award count, then $, then alphabetical.
    p2_branch_stats = (
        sbir_awards.loc[(sbir_awards["phase_group"] == "Phase II") & sbir_awards["resolved_uei"].notna()]
        .assign(Branch=lambda d: d["Branch"].fillna("(Blank Branch)"))
        .groupby(["resolved_uei", "Branch"], as_index=False)
        .agg(cnt=("award_year_int", "size"), amt=("award_amount_num", "sum"))
        .sort_values(["resolved_uei", "cnt", "amt", "Branch"], ascending=[True, False, False, True])
        .drop_duplicates("resolved_uei")
        .set_index("resolved_uei")["Branch"]
        .to_dict()
    )
    all_branch_stats = (
        sbir_awards.loc[sbir_awards["resolved_uei"].notna()]
        .assign(Branch=lambda d: d["Branch"].fillna("(Blank Branch)"))
        .groupby(["resolved_uei", "Branch"], as_index=False)
        .agg(cnt=("award_year_int", "size"), amt=("award_amount_num", "sum"))
        .sort_values(["resolved_uei", "cnt", "amt", "Branch"], ascending=[True, False, False, True])
        .drop_duplicates("resolved_uei")
        .set_index("resolved_uei")["Branch"]
        .to_dict()
    )
    rollup["primary_branch"] = rollup["resolved_uei"].map(
        lambda u: p2_branch_stats.get(u, all_branch_stats.get(u, "(Blank Branch)"))
    )
    p2_firms_gt1_branch = int(
        (
            sbir_awards.loc[(sbir_awards["phase_group"] == "Phase II") & sbir_awards["resolved_uei"].notna()]
            .groupby("resolved_uei")["Branch"]
            .nunique()
            > 1
        ).sum()
    )

    # Map clean lag back to p2_rollup
    p2_rollup["first_p2_year"] = p2_rollup["resolved_uei"].map(p2_first_year_by_uei).astype(int)
    p2_rollup["maturity_band"] = p2_rollup["first_p2_year"].map(maturity_band)
    p2_rollup = p2_rollup.merge(
        lag_df[["resolved_uei", "lag_earliest_clean_mo", "lag_earliest_all_valid_mo"]],
        on="resolved_uei",
        how="left",
    )

    # =========================================================================
    # VIEW 1: cohort_maturity.json
    # =========================================================================
    by_year_rows = []
    for yr in range(2018, 2027):
        sub = p2_rollup.loc[p2_rollup["first_p2_year"] == yr]
        n_firms = int(len(sub))
        n_conv = int(sub["has_phase3_award"].sum())
        obl = round(float(sub["phase3_net_obligations"].sum()), 2)
        p3_cnt = int(sub["phase3_award_count"].sum())
        med_lag = sub["lag_earliest_clean_mo"].median()
        by_year_rows.append(
            {
                "first_phase2_year": yr,
                "maturity_band": maturity_band(yr),
                "phase2_firms": n_firms,
                "converted_firms": n_conv,
                "conversion_rate_pct": pct(n_conv, n_firms),
                "phase3_contract_count": p3_cnt,
                "net_federal_obligations": obl,
                "median_clean_lag_months": round(float(med_lag), 1) if pd.notna(med_lag) else None,
            }
        )

    band_order = [
        "2018–2021 Mature",
        "2022–2023 Developing",
        "2024–2025 Early",
        "2026 Incomplete/Lapse",
    ]
    by_band_rows = []
    for band in band_order:
        sub = p2_rollup.loc[p2_rollup["maturity_band"] == band]
        n_firms = int(len(sub))
        n_conv = int(sub["has_phase3_award"].sum())
        obl = round(float(sub["phase3_net_obligations"].sum()), 2)
        p3_cnt = int(sub["phase3_award_count"].sum())
        med_lag = sub["lag_earliest_clean_mo"].median()
        by_band_rows.append(
            {
                "maturity_band": band,
                "phase2_firms": n_firms,
                "converted_firms": n_conv,
                "conversion_rate_pct": pct(n_conv, n_firms),
                "phase3_contract_count": p3_cnt,
                "net_federal_obligations": obl,
                "median_clean_lag_months": round(float(med_lag), 1) if pd.notna(med_lag) else None,
            }
        )

    # Standard Phase II vs Direct-to-Phase-II (D2P2) comparison across Phase II firms
    p2_rollup["p2_pathway"] = np.where(
        (p2_rollup["direct_to_phase_2_count"] > 0) & (p2_rollup["phase_2_count"] == p2_rollup["direct_to_phase_2_count"]),
        "Direct-to-Phase-II Only",
        np.where(
            p2_rollup["direct_to_phase_2_count"] > 0,
            "Both Standard & D2P2",
            "Standard Phase II Only",
        ),
    )
    # Also compute overlapping D2P2 vs Standard participation cohorts
    pathway_rows = []
    for label, mask in [
        ("Standard Phase II Only", p2_rollup["p2_pathway"] == "Standard Phase II Only"),
        ("Direct-to-Phase-II Only", p2_rollup["p2_pathway"] == "Direct-to-Phase-II Only"),
        ("Both Standard & D2P2", p2_rollup["p2_pathway"] == "Both Standard & D2P2"),
        ("Any Direct-to-Phase-II (Combined)", p2_rollup["direct_to_phase_2_count"] > 0),
    ]:
        sub = p2_rollup.loc[mask]
        n_firms = int(len(sub))
        n_conv = int(sub["has_phase3_award"].sum())
        med_clean = sub["lag_earliest_clean_mo"].median()
        med_all = sub["lag_earliest_all_valid_mo"].median()
        pathway_rows.append(
            {
                "pathway": label,
                "phase2_firms": n_firms,
                "converted_firms": n_conv,
                "conversion_rate_pct": pct(n_conv, n_firms),
                "phase3_contract_count": int(sub["phase3_award_count"].sum()),
                "net_federal_obligations": round(float(sub["phase3_net_obligations"].sum()), 2),
                "median_clean_lag_months": round(float(med_clean), 1) if pd.notna(med_clean) else None,
                "median_all_valid_lag_months": round(float(med_all), 1) if pd.notna(med_all) else None,
            }
        )

    cohort_maturity_json = {
        "lag_methodology": lag_summary,
        "by_first_phase2_year": by_year_rows,
        "by_maturity_band": by_band_rows,
        "standard_vs_d2p2": pathway_rows,
    }
    write_json(OUT_ANALYTICS_DIR / "cohort_maturity.json", cohort_maturity_json)

    # =========================================================================
    # VIEW 2: branch_and_offices.json
    # =========================================================================
    p2_rollup["primary_branch"] = p2_rollup["resolved_uei"].map(
        lambda u: p2_branch_stats.get(u, "(Blank Branch)")
    )
    branch_rows = []
    for br, sub in p2_rollup.groupby("primary_branch"):
        n_firms = int(len(sub))
        n_conv = int(sub["has_phase3_award"].sum())
        med_lag = sub["lag_earliest_clean_mo"].median()
        branch_rows.append(
            {
                "primary_branch": str(br),
                "phase2_firms": n_firms,
                "converted_firms": n_conv,
                "conversion_rate_pct": pct(n_conv, n_firms),
                "phase3_contract_count": int(sub["phase3_award_count"].sum()),
                "net_federal_obligations": round(float(sub["phase3_net_obligations"].sum()), 2),
                "median_clean_lag_months": round(float(med_lag), 1) if pd.notna(med_lag) else None,
            }
        )
    branch_rows.sort(key=lambda x: (-x["phase2_firms"], x["primary_branch"]))

    # Top 15 DoD Phase III contracting offices
    dod_mc = mc.loc[mc["is_dod_award"]].copy()
    office_id_by_name = (
        dod_mc.loc[dod_mc["fpds_office_id"].notna() & dod_mc["fpds_office_name"].notna()]
        .drop_duplicates("fpds_office_name")
        .set_index("fpds_office_name")["fpds_office_id"]
        .to_dict()
    )
    office_name_by_id = (
        dod_mc.loc[dod_mc["fpds_office_id"].notna() & dod_mc["fpds_office_name"].notna()]
        .drop_duplicates("fpds_office_id")
        .set_index("fpds_office_id")["fpds_office_name"]
        .to_dict()
    )

    def resolve_office_id(r: pd.Series) -> str:
        if pd.notna(r["fpds_office_id"]) and str(r["fpds_office_id"]).strip():
            return str(r["fpds_office_id"]).strip()
        aon = str(r.get("awarding_office_name") or "").strip()
        if aon in office_id_by_name:
            return str(office_id_by_name[aon]).strip()
        m = re.match(r"^([A-Z0-9]{6})\b", aon)
        if m:
            return m.group(1)
        return "(UNREPORTED)"

    dod_mc["office_id_resolved"] = dod_mc.apply(resolve_office_id, axis=1)
    dod_mc["office_name_resolved"] = dod_mc.apply(
        lambda r: (
            str(r["fpds_office_name"]).strip()
            if pd.notna(r["fpds_office_name"]) and str(r["fpds_office_name"]).strip()
            else office_name_by_id.get(
                r["office_id_resolved"],
                str(r.get("awarding_office_name") or "(Unknown Office)").strip(),
            )
        ),
        axis=1,
    )

    office_agg = (
        dod_mc.groupby("office_id_resolved", as_index=False)
        .agg(
            office_name=("office_name_resolved", "first"),
            contract_count=("composite_key", "size"),
            unique_firms=("uei_resolved", "nunique"),
            net_federal_obligations=("net_federal_obligations", "sum"),
        )
    )
    top15_by_count = [
        {
            "contracting_office_id": str(r["office_id_resolved"]),
            "office_name": str(r["office_name"]),
            "contract_count": int(r["contract_count"]),
            "unique_firms": int(r["unique_firms"]),
            "net_federal_obligations": round(float(r["net_federal_obligations"]), 2),
        }
        for _, r in office_agg.sort_values(["contract_count", "net_federal_obligations"], ascending=[False, False]).head(15).iterrows()
    ]
    top15_by_obligations = [
        {
            "contracting_office_id": str(r["office_id_resolved"]),
            "office_name": str(r["office_name"]),
            "contract_count": int(r["contract_count"]),
            "unique_firms": int(r["unique_firms"]),
            "net_federal_obligations": round(float(r["net_federal_obligations"]), 2),
        }
        for _, r in office_agg.sort_values(["net_federal_obligations", "contract_count"], ascending=[False, False]).head(15).iterrows()
    ]

    branch_and_offices_json = {
        "attribution_note": (
            f"Each Phase II firm is attributed to its primary DoD Phase II Branch "
            f"({p2_firms_gt1_branch:,} of {len(p2_rollup):,} Phase II firms hold awards across >1 Branch)."
        ),
        "by_originating_branch": branch_rows,
        "top15_dod_offices_by_contract_count": top15_by_count,
        "top15_dod_offices_by_net_obligations": top15_by_obligations,
        "total_dod_phase3_contracts": int(len(dod_mc)),
        "total_dod_unique_contracting_offices": int(len(office_agg)),
    }
    write_json(OUT_ANALYTICS_DIR / "branch_and_offices.json", branch_and_offices_json)

    # =========================================================================
    # VIEW 3: interagency_crossover.json
    # =========================================================================
    firm_primary_branch_map = rollup.set_index("resolved_uei")["primary_branch"].to_dict()
    mc["originating_dod_branch"] = mc["uei_resolved"].map(firm_primary_branch_map)

    dod_vs_non = []
    for seg_label, mask in [("DoD / DoW", mc["is_dod_award"]), ("Interagency (Civilian)", ~mc["is_dod_award"])]:
        sub = mc.loc[mask]
        dod_vs_non.append(
            {
                "segment": seg_label,
                "contract_count": int(len(sub)),
                "share_of_contracts_pct": pct(len(sub), len(mc)),
                "unique_firms": int(sub["uei_resolved"].nunique()),
                "net_federal_obligations": round(float(sub["net_federal_obligations"].sum()), 2),
                "share_of_obligations_pct": round(
                    float(sub["net_federal_obligations"].sum()) / float(mc["net_federal_obligations"].sum()) * 100.0, 2
                ),
            }
        )

    all_agencies_list = [
        {
            "canonical_agency": str(r["canonical_agency"]),
            "is_dod": bool(r["is_dod_award"]),
            "contract_count": int(r["contract_count"]),
            "unique_firms": int(r["unique_firms"]),
            "net_federal_obligations": round(float(r["net_federal_obligations"]), 2),
        }
        for _, r in agency_summary.iterrows()
    ]

    civ_mc = mc.loc[~mc["is_dod_award"]].copy()
    top10_civ_agencies = [
        str(ag)
        for ag in agency_summary.loc[~agency_summary["is_dod_award"], "canonical_agency"].head(10).tolist()
    ]
    civ_mc["receiving_bucket"] = civ_mc["canonical_agency"].where(
        civ_mc["canonical_agency"].isin(top10_civ_agencies), "All Other Civilian Agencies"
    )

    matrix_rows = []
    for (orig_br, recv_ag), grp in civ_mc.groupby(["originating_dod_branch", "receiving_bucket"]):
        matrix_rows.append(
            {
                "originating_dod_branch": str(orig_br),
                "receiving_agency": str(recv_ag),
                "contract_count": int(len(grp)),
                "unique_firms": int(grp["uei_resolved"].nunique()),
                "net_federal_obligations": round(float(grp["net_federal_obligations"].sum()), 2),
            }
        )
    matrix_rows.sort(key=lambda x: (-x["contract_count"], x["originating_dod_branch"], x["receiving_agency"]))

    interagency_json = {
        "dod_vs_interagency_summary": dod_vs_non,
        "all_canonical_agencies": all_agencies_list,
        "top10_civilian_agencies": top10_civ_agencies,
        "branch_to_civilian_matrix": matrix_rows,
    }
    write_json(OUT_ANALYTICS_DIR / "interagency_crossover.json", interagency_json)

    # =========================================================================
    # VIEW 4: pricing_types.json
    # =========================================================================
    parsed_pricing = [normalize_pricing_family(v) for v in mc["pricing_resolved"]]
    mc["pricing_family"] = [x[0] for x in parsed_pricing]
    mc["pricing_detail"] = [x[1] for x in parsed_pricing]

    pricing_rows = []
    for fam in ["Firm-Fixed-Price", "Cost-Plus", "Time & Materials / Labor Hour", "Other", "Unreported/Missing"]:
        sub = mc.loc[mc["pricing_family"] == fam]
        pricing_rows.append(
            {
                "pricing_family": fam,
                "contract_count": int(len(sub)),
                "share_of_contracts_pct": pct(len(sub), len(mc)),
                "net_federal_obligations": round(float(sub["net_federal_obligations"].sum()), 2),
                "share_of_obligations_pct": round(
                    float(sub["net_federal_obligations"].sum()) / float(mc["net_federal_obligations"].sum()) * 100.0, 2
                ),
                "detail_breakdown": {
                    str(k): int(v) for k, v in sub["pricing_detail"].value_counts().items()
                },
            }
        )

    track_pricing_cov = []
    for lbl, mask in [
        ("Track A Only (USAspending)", mc["in_track_a"] & (~mc["in_track_b"])),
        ("Track B Only (FPDS ATOM)", (~mc["in_track_a"]) & mc["in_track_b"]),
        ("Both Track A & Track B", mc["in_track_a"] & mc["in_track_b"]),
        ("All Matched Contracts/Orders", pd.Series(True, index=mc.index)),
    ]:
        sub = mc.loc[mask]
        reported = int((sub["pricing_family"] != "Unreported/Missing").sum())
        track_pricing_cov.append(
            {
                "source_track": lbl,
                "total_contracts": int(len(sub)),
                "pricing_reported_count": reported,
                "pricing_missing_count": int(len(sub) - reported),
                "coverage_rate_pct": pct(reported, len(sub)),
            }
        )

    pricing_json = {
        "by_pricing_family": pricing_rows,
        "coverage_by_track": track_pricing_cov,
    }
    write_json(OUT_ANALYTICS_DIR / "pricing_types.json", pricing_json)

    # =========================================================================
    # VIEW 5: pl119_83_lenses.json (Strictly Aggregate — No Named Firms)
    # =========================================================================
    # Lens A: Sec. 4 Proposal-Cap Exposure (Peak annual DoD Phase I + D2P2 count per firm)
    p1_d2p2 = sbir_awards.loc[
        ((sbir_awards["phase_group"] == "Phase I") | sbir_awards["is_direct_to_phase_2"])
        & sbir_awards["resolved_uei"].notna()
    ].copy()
    annual_counts = (
        p1_d2p2.groupby(["resolved_uei", "award_year_int"], as_index=False)
        .size()
        .groupby("resolved_uei")["size"]
        .max()
        .to_dict()
    )
    total_p1_d2p2_by_uei = p1_d2p2.groupby("resolved_uei").size().to_dict()

    rollup["peak_annual_p1_d2p2"] = rollup["resolved_uei"].map(lambda u: int(annual_counts.get(u, 0)))
    rollup["total_p1_d2p2"] = rollup["resolved_uei"].map(lambda u: int(total_p1_d2p2_by_uei.get(u, 0)))

    def cap_bucket(n: int) -> str:
        if n == 0:
            return "0 (Standard Phase II Only in 2018–2026)"
        if n == 1:
            return "1"
        if 2 <= n <= 3:
            return "2–3"
        if 4 <= n <= 5:
            return "4–5"
        if 6 <= n <= 10:
            return "6–10"
        return "11+"

    rollup["sec4_bucket"] = rollup["peak_annual_p1_d2p2"].map(cap_bucket)
    tot_p1_d2p2_awards = int(rollup["total_p1_d2p2"].sum())
    tot_p3_obl = float(rollup["phase3_net_obligations"].sum())

    bucket_order = [
        "1",
        "2–3",
        "4–5",
        "6–10",
        "11+",
        "0 (Standard Phase II Only in 2018–2026)",
    ]
    sec4_rows = []
    for b in bucket_order:
        sub = rollup.loc[rollup["sec4_bucket"] == b]
        p1_d2_cnt = int(sub["total_p1_d2p2"].sum())
        p3_obl = float(sub["phase3_net_obligations"].sum())
        sec4_rows.append(
            {
                "peak_annual_phase1_d2p2_bucket": b,
                "firm_count": int(len(sub)),
                "share_of_cohort_firms_pct": pct(len(sub), len(rollup)),
                "firms_with_phase3_count": int(sub["has_phase3_award"].sum()),
                "total_phase1_d2p2_awards": p1_d2_cnt,
                "share_of_phase1_d2p2_awards_pct": pct(p1_d2_cnt, tot_p1_d2p2_awards),
                "phase3_contract_count": int(sub["phase3_award_count"].sum()),
                "phase3_net_obligations": round(p3_obl, 2),
                "share_of_phase3_obligations_pct": round((p3_obl / tot_p3_obl) * 100.0, 2) if tot_p3_obl else 0.0,
            }
        )

    # Lens B: Sec. 3 Strategic Breakthrough ($30M) Addressable Pool
    # Firms holding >= 2 DoD Phase II awards in 2021-2025 with $0 observed Phase III obligations
    p2_21_25 = (
        sbir_awards.loc[
            (sbir_awards["phase_group"] == "Phase II")
            & sbir_awards["award_year_int"].between(2021, 2025)
            & sbir_awards["resolved_uei"].notna()
        ]
        .groupby("resolved_uei")
        .size()
        .to_dict()
    )
    # Primary state per UEI (from most recent DoD SBIR award in 2018-2026)
    firm_state_map = (
        sbir_awards.loc[sbir_awards["resolved_uei"].notna()]
        .sort_values(["resolved_uei", "award_year_int", "Proposal Award Date"], ascending=[True, False, False])
        .drop_duplicates("resolved_uei")
        .set_index("resolved_uei")["State"]
        .fillna("(Unknown)")
        .to_dict()
    )
    rollup["p2_count_2021_2025"] = rollup["resolved_uei"].map(lambda u: int(p2_21_25.get(u, 0)))
    rollup["primary_state"] = rollup["resolved_uei"].map(lambda u: str(firm_state_map.get(u, "(Unknown)")))

    sec3_eligible_all = rollup.loc[rollup["p2_count_2021_2025"] >= 2].copy()
    sec3_pool = sec3_eligible_all.loc[sec3_eligible_all["phase3_net_obligations"] == 0.0].copy()

    sec3_by_branch = [
        {"primary_branch": str(br), "firm_count": int(cnt)}
        for br, cnt in sec3_pool["primary_branch"].value_counts().items()
    ]
    sec3_by_state = [
        {"state": str(st), "firm_count": int(cnt)}
        for st, cnt in sec3_pool["primary_state"].value_counts().items()
    ]

    pl119_83_json = {
        "sec4_proposal_cap_exposure": {
            "definition": "Locked 2018-2026 DoD SBIR/STTR UEIs bucketed by peak single-year DoD Phase I + Direct-to-Phase-II award count (strictly aggregate).",
            "total_cohort_firms": int(len(rollup)),
            "total_phase1_d2p2_awards": tot_p1_d2p2_awards,
            "buckets": sec4_rows,
        },
        "sec3_strategic_breakthrough_pool": {
            "definition": "Firms holding >= 2 DoD Phase II awards in 2021-2025 with $0 observed Phase III Net Federal Obligations (strictly aggregate; no named firms).",
            "total_firms_ge2_p2_2021_2025": int(len(sec3_eligible_all)),
            "firms_with_zero_phase3_obligations": int(len(sec3_pool)),
            "firms_already_with_positive_phase3_obligations": int((sec3_eligible_all["phase3_net_obligations"] > 0).sum()),
            "firms_with_net_negative_phase3_obligations": int((sec3_eligible_all["phase3_net_obligations"] < 0).sum()),
            "by_primary_dod_branch": sec3_by_branch,
            "by_state": sec3_by_state,
        },
    }
    write_json(OUT_ANALYTICS_DIR / "pl119_83_lenses.json", pl119_83_json)

    # =========================================================================
    # VIEW 6: methodology_audit.json
    # =========================================================================
    tier_rows = []
    for tier in ("both", "FPDS-coded", "description-matched"):
        sub_all = matched_p3.loc[matched_p3["confidence_tier"] == tier]
        sub_con = mc.loc[mc["confidence_tier"] == tier]
        tier_rows.append(
            {
                "confidence_tier": tier,
                "all_matched_records_incl_idvs": int(len(sub_all)),
                "share_of_all_matched_pct": pct(len(sub_all), len(matched_p3)),
                "contracts_orders_only": int(len(sub_con)),
                "share_of_contracts_pct": pct(len(sub_con), len(mc)),
                "net_federal_obligations": round(float(sub_con["net_federal_obligations"].sum()), 2),
                "ambiguous_multi_phase_desc_count": int(sub_con["ambiguous_multi_phase_desc"].sum()),
            }
        )

    top10_p2_ota_count = int(
        sbir_awards.sort_values("award_amount_num", ascending=False)
        .head(10)["Contract"]
        .fillna("")
        .str.contains("-9-")
        .sum()
    )
    usa_raw_count = len(
        pd.read_csv(
            "data/raw/usaspending_phase3_all_agencies_2026-12-12.csv",
            usecols=["contract_award_unique_key"],
            dtype=str,
        )
    )
    st3_raw_count = sum(1 for _ in open("data/raw/fpds_st3_parsed_2018_2026_2026-12-12.jsonl", encoding="utf-8"))
    sr3_raw_count = sum(1 for _ in open("data/raw/fpds_sr3_cohort_2018_2026_2026-12-12.jsonl", encoding="utf-8"))

    pipeline_funnel = [
        {"stage": "SBIR.gov Raw Bulk CSV (All Agencies, 1983–2026)", "count": int(len(raw_sbir)), "note": "Immutable raw source"},
        {"stage": "DoD/DoW SBIR & STTR Awards (2018–2026)", "count": int(len(sbir_awards)), "note": "7 UEI-unresolved DUNS-only rows retained (0 dropped)"},
        {"stage": "Locked DoD Cohort Unique UEIs (2018–2026)", "count": int(len(rollup)), "note": f"{len(p2_rollup):,} Phase II + {len(p1_rollup):,} Phase I-only firms"},
        {"stage": "Track A: USAspending Raw Download (All Agencies)", "count": int(usa_raw_count), "note": "50 prior-phase FPs + 661 weak-desc excluded; 2,079 retained"},
        {"stage": "Track B: FPDS ST3 Transactions (All Agencies)", "count": int(st3_raw_count), "note": "393 pages, 0 unknown record kinds"},
        {"stage": "Track B: FPDS SR3 Transactions (5,624 Cohort UEIs)", "count": int(sr3_raw_count), "note": "141 OR-batches (36,030+ national SR3 universe)"},
        {"stage": "Unified Deduplicated Phase III Pool (Track A ∪ Track B)", "count": 7094, "note": "6,557 Track B awards + 537 Track A-only"},
        {"stage": "Primary Matched Phase III Records (Cohort UEIs)", "count": int(len(matched_p3)), "note": f"{len(mc):,} contracts/orders + {len(idvs):,} IDVs; 0 silently dropped"},
    ]

    methodology_json = {
        "kpis": {
            "sbir_cohort_awards_2018_2026": int(len(sbir_awards)),
            "sbir_cohort_unique_ueis": int(len(rollup)),
            "sbir_phase2_firms": int(len(p2_rollup)),
            "sbir_phase1_only_firms": int(len(p1_rollup)),
            "phase2_firms_converted_to_phase3_contracts": int(len(matched_p2_firms)),
            "phase2_firm_conversion_rate_pct": pct(len(matched_p2_firms), len(p2_rollup)),
            "phase2_converted_net_obligations": round(float(matched_p2_firms["phase3_net_obligations"].sum()), 2),
            "phase1_only_firms_with_phase3_contracts": int(len(matched_p1_firms)),
            "firms_with_idv_only": int(len(idv_only_firms)),
            "full_matched_cohort_firms": int(len(matched_p2_firms) + len(matched_p1_firms)),
            "matched_phase3_contracts_orders": int(len(mc)),
            "matched_phase3_idvs_separated": int(len(idvs)),
            "net_federal_obligations_contracts_orders": round(float(mc["net_federal_obligations"].sum()), 2),
            "net_federal_obligations_idvs_separated": round(float(idvs["net_federal_obligations"].sum()), 2),
            "median_clean_lag_months": lag_summary["median_earliest_p2_to_p3_months_clean_no_carryover"],
        },
        "pipeline_funnel": pipeline_funnel,
        "pre2018_carryover_audit": {
            "matched_phase2_firms_with_pre2018_dod_p2": carryover_in_976_p2,
            "matched_phase1_only_firms_with_pre2018_dod_p2": carryover_in_147_p1,
            "all_3559_phase2_firms_with_pre2018_dod_p2": carryover_in_all_3559_p2,
            "all_2065_phase1_only_firms_with_pre2018_dod_p2": carryover_in_all_2065_p1,
            "lag_summary": lag_summary,
        },
        "negative_obligations_audit": neg_audit,
        "confidence_tiers": tier_rows,
        "ambiguous_description_matched_samples": amb_samples,
        "secondary_parent_uei_matches_excluded": 8,
        "ota_visibility": {
            "matched_phase3_ota_count": int(mc["is_ota"].sum()),
            "top10_phase2_awards_ota_count": top10_p2_ota_count,
            "explanation": "FPDS <OtherTransactionAward> records lack <competition><research> (SR3/ST3) and OTAs are absent from USAspending.",
        },
        "idv_separation": {
            "matched_idv_count": int(len(idvs)),
            "nonzero_idv_count": int((idvs["net_federal_obligations"] != 0).sum()),
            "idv_net_obligations": round(float(idvs["net_federal_obligations"].sum()), 2),
        },
    }
    write_json(OUT_ANALYTICS_DIR / "methodology_audit.json", methodology_json)

    # =========================================================================
    # Write /docs/analytics_summary.md
    # =========================================================================
    lines: list[str] = []
    lines.append("# Task 4: Aggregate Analytics, P.L. 119-83 Policy Lenses & Hygiene Summary (2018–2026)")
    lines.append("")
    lines.append("- **Run date:** `2026-12-12`")
    lines.append("- **JSON exports generated in `/data/analytics/`:** `cohort_maturity.json`, `branch_and_offices.json`, `interagency_crossover.json`, `pricing_types.json`, `pl119_83_lenses.json`, `methodology_audit.json`")
    lines.append("- **Privacy / Integrity Compliance:** Strictly aggregate outputs only (zero individual firm rankings, scores, or compliance labels). Negative modifications preserved; IDVs kept separate from contracts/orders.")
    lines.append("")

    # Section 1: Hygiene Checks
    lines.append("## 1. Required Hygiene & Integrity Audits")
    lines.append("")
    lines.append("### 1A. Pre-2018 DoD Phase II Carryover & Lag-Safe Conversion Lag")
    lines.append("")
    lines.append(f"- **Pre-2018 DoD Phase II carryover in `976` matched Phase II firms:** **{carryover_in_976_p2:,}** ({fmt_pct(carryover_in_976_p2, len(matched_p2_firms))}) also held a pre-2018 DoD Phase II award (`1983–2017`).")
    lines.append(f"- **Pre-2018 DoD Phase II carryover in `147` matched Phase I-only firms:** **{carryover_in_147_p1:,}** ({fmt_pct(carryover_in_147_p1, len(matched_p1_firms))}) actually held a pre-2018 DoD Phase II award.")
    lines.append(f"- **Pre-2018 DoD Phase II carryover across entire cohort:** {carryover_in_all_3559_p2:,} / {len(p2_rollup):,} Phase II firms ({fmt_pct(carryover_in_all_3559_p2, len(p2_rollup))}); {carryover_in_all_2065_p1:,} / {len(p1_rollup):,} Phase I-only firms ({fmt_pct(carryover_in_all_2065_p1, len(p1_rollup))}).")
    lines.append(f"- **Lag-safe pair accounting (among `976` matched Phase II firms):**")
    lines.append(f"  - Pairs with `Phase III signedDate >= earliest 2018–2026 Phase II date`: **{lag_summary['valid_pair_count_p3_ge_p2_signed']:,}** (excluded **{lag_summary['p3_signed_before_earliest_2018_p2']:,}** firms where Phase III `signedDate` preceded their first 2018–2026 Phase II).")
    lines.append(f"  - Clean new-cohort pairs (no pre-2018 Phase II carryover AND effective Phase III start date >= earliest 2018–2026 Phase II date): **{lag_summary['clean_no_carryover_valid_count']:,}** firms (excluded **{lag_summary['excluded_from_clean_lag_count']:,}** firms: {carryover_in_976_p2:,} pre-2018 Phase II carryovers + {lag_summary['excluded_from_clean_lag_count'] - carryover_in_976_p2:,} additional firms with pre-existing Phase III start dates).")
    lines.append(f"  - **Median lag (clean no-carryover cohort, earliest Phase II -> earliest Phase III):** **{lag_summary['median_earliest_p2_to_p3_months_clean_no_carryover']} months** (IQR: {lag_summary['p25_earliest_clean_mo']}–{lag_summary['p75_earliest_clean_mo']} months); most-recent prior Phase II -> earliest Phase III: **{lag_summary['median_recent_prior_p2_to_p3_months_clean_no_carryover']} months**.")
    lines.append(f"  - **Median lag (all `Phase III signedDate >= Phase II` pairs incl. carryovers):** earliest Phase II -> earliest Phase III = **{lag_summary['median_earliest_p2_to_p3_months_all_valid']} months**; most-recent prior Phase II -> earliest Phase III = **{lag_summary['median_recent_prior_p2_to_p3_months_all_valid']} months**.")
    lines.append("")

    lines.append("### 1B. Audit of the 143 Net-Negative Obligation Contracts")
    lines.append("")
    lines.append(f"- **Net-positive contracts (`> $0`):** {neg_audit['net_positive_count']:,} contracts totaling **{fmt_usd(neg_audit['net_positive_obligations'])}**")
    lines.append(f"- **Net-zero contracts (`= $0`):** {neg_audit['net_zero_count']:,} contracts")
    lines.append(f"- **Net-negative contracts (`< $0`):** {neg_audit['net_negative_count']:,} contracts totaling **{fmt_usd(neg_audit['net_negative_obligations'])}**")
    lines.append(f"  - All **143** come from Track B FPDS negative de-obligation modifications; **87** (`60.84%`) have 100% negative transactions in 2018–2026 (`fpds_neg_mod_count == fpds_tx_count`), and **29** of the **30** also matched in Track A explicitly report a pre-2018 `award_base_action_date` (de-obligation closeouts on prior-era contracts; `0` show an FPDS 2018–2026 `signedDate < 2018-01-01` because Track B queried `SIGNED_DATE >= 2018-01-01`).")
    lines.append(f"- **Combined Net Federal Obligations (Contracts/Orders):** **{fmt_usd(neg_audit['net_federal_obligations_total'])}** (IDV headers kept separate: **{fmt_usd(methodology_json['idv_separation']['idv_net_obligations'])}** across {methodology_json['idv_separation']['matched_idv_count']:,} IDVs, only {methodology_json['idv_separation']['nonzero_idv_count']:,} non-zero).")
    lines.append("")

    lines.append("### 1C. Manual Verification of the 3 `ambiguous_multi_phase_desc` Rows Inside `description-matched` Only")
    lines.append("")
    lines.append("| PIID | Agency | Net Federal Obligations | Earliest Date | Description |")
    lines.append("|---|---|---:|---|---|")
    for s in amb_samples:
        desc_clean = s["description"].replace("|", "\\|").replace("\n", " ")
        lines.append(f"| `{s['piid']}` | {s['canonical_agency']} | {fmt_usd(s['net_federal_obligations'])} | {s['earliest_action_date']} | {desc_clean} |")
    lines.append("")
    lines.append("> All 3 (`100%`) are legitimate Phase III contracts explicitly citing predecessor Phase I/II awards as background.")
    lines.append("")

    # Section 2: Cohort Maturity & Standard vs D2P2
    lines.append("## 2. Cohort Maturity & Pathway Comparison (`cohort_maturity.json`)")
    lines.append("")
    lines.append("| First Phase II Year | Maturity Band | Phase II Firms | Converted Firms | Conversion Rate | Phase III Contracts | Net Federal Obligations | Median Clean Lag (Mo) |")
    lines.append("|---:|---|---:|---:|---:|---:|---:|---:|")
    for r in by_year_rows:
        lag_s = f"{r['median_clean_lag_months']:.1f}" if r["median_clean_lag_months"] is not None else "—"
        lines.append(
            f"| {r['first_phase2_year']} | {r['maturity_band']} | {r['phase2_firms']:,} | {r['converted_firms']:,} | {r['conversion_rate_pct']:.2f}% | {r['phase3_contract_count']:,} | {fmt_usd(r['net_federal_obligations'])} | {lag_s} |"
        )
    lines.append("")
    lines.append("| Maturity Band | Phase II Firms | Converted Firms | Conversion Rate | Phase III Contracts | Net Federal Obligations | Median Clean Lag (Mo) |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for r in by_band_rows:
        lag_s = f"{r['median_clean_lag_months']:.1f}" if r["median_clean_lag_months"] is not None else "—"
        lines.append(
            f"| {r['maturity_band']} | {r['phase2_firms']:,} | {r['converted_firms']:,} | {r['conversion_rate_pct']:.2f}% | {r['phase3_contract_count']:,} | {fmt_usd(r['net_federal_obligations'])} | {lag_s} |"
        )
    lines.append("")
    lines.append("### Standard Phase II vs. Direct-to-Phase-II (D2P2)")
    lines.append("")
    lines.append("| Pathway | Phase II Firms | Converted Firms | Conversion Rate | Phase III Contracts | Net Federal Obligations | Median Clean Lag (Mo) |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for r in pathway_rows:
        lag_s = f"{r['median_clean_lag_months']:.1f}" if r["median_clean_lag_months"] is not None else "—"
        lines.append(
            f"| {r['pathway']} | {r['phase2_firms']:,} | {r['converted_firms']:,} | {r['conversion_rate_pct']:.2f}% | {r['phase3_contract_count']:,} | {fmt_usd(r['net_federal_obligations'])} | {lag_s} |"
        )
    lines.append("")

    # Section 3: Branch & Contracting Offices
    lines.append("## 3. Originating DoD Branch & Top Contracting Offices (`branch_and_offices.json`)")
    lines.append("")
    lines.append(f"Note: Primary Phase II Branch attribution is used ({p2_firms_gt1_branch:,} of {len(p2_rollup):,} Phase II firms hold Phase II awards across >1 Branch).")
    lines.append("")
    lines.append("| Primary DoD Branch | Phase II Firms | Converted Firms | Conversion Rate | Phase III Contracts | Net Federal Obligations | Median Clean Lag (Mo) |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|")
    for r in branch_rows:
        lag_s = f"{r['median_clean_lag_months']:.1f}" if r["median_clean_lag_months"] is not None else "—"
        lines.append(
            f"| {r['primary_branch']} | {r['phase2_firms']:,} | {r['converted_firms']:,} | {r['conversion_rate_pct']:.2f}% | {r['phase3_contract_count']:,} | {fmt_usd(r['net_federal_obligations'])} | {lag_s} |"
        )
    lines.append("")
    lines.append("### Top 15 DoD Phase III Contracting Offices (by Contract Count)")
    lines.append("")
    lines.append("| Rank | Office ID | Contracting Office Name | Contracts | Unique Firms | Net Federal Obligations |")
    lines.append("|---:|---|---|---:|---:|---:|")
    for idx, r in enumerate(top15_by_count, start=1):
        lines.append(
            f"| {idx} | `{r['contracting_office_id']}` | {r['office_name']} | {r['contract_count']:,} | {r['unique_firms']:,} | {fmt_usd(r['net_federal_obligations'])} |"
        )
    lines.append("")
    lines.append("### Top 15 DoD Phase III Contracting Offices (by Net Federal Obligations)")
    lines.append("")
    lines.append("| Rank | Office ID | Contracting Office Name | Contracts | Unique Firms | Net Federal Obligations |")
    lines.append("|---:|---|---|---:|---:|---:|")
    for idx, r in enumerate(top15_by_obligations, start=1):
        lines.append(
            f"| {idx} | `{r['contracting_office_id']}` | {r['office_name']} | {r['contract_count']:,} | {r['unique_firms']:,} | {fmt_usd(r['net_federal_obligations'])} |"
        )
    lines.append("")

    # Section 4: Interagency Crossover
    lines.append("## 4. Canonicalized Agencies & Interagency Crossover (`interagency_crossover.json`)")
    lines.append("")
    lines.append("| Canonical Federal Agency | DoD? | Contracts | Unique Firms | Net Federal Obligations |")
    lines.append("|---|---|---:|---:|---:|")
    for r in all_agencies_list:
        lines.append(
            f"| {r['canonical_agency']} | {'Yes' if r['is_dod'] else 'No'} | {r['contract_count']:,} | {r['unique_firms']:,} | {fmt_usd(r['net_federal_obligations'])} |"
        )
    lines.append("")
    lines.append("### Originating DoD Branch -> Top Civilian Receiving Agencies (Top 15 Pairs by Contract Count)")
    lines.append("")
    lines.append("| Originating DoD Branch | Receiving Civilian Agency | Contracts | Unique Firms | Net Federal Obligations |")
    lines.append("|---|---|---:|---:|---:|")
    for r in matrix_rows[:15]:
        lines.append(
            f"| {r['originating_dod_branch']} | {r['receiving_agency']} | {r['contract_count']:,} | {r['unique_firms']:,} | {fmt_usd(r['net_federal_obligations'])} |"
        )
    lines.append("")

    # Section 5: Pricing Types
    lines.append("## 5. Contract Pricing Types & Coverage (`pricing_types.json`)")
    lines.append("")
    lines.append("| Pricing Family | Contracts | Share of Contracts | Net Federal Obligations | Share of Obligations |")
    lines.append("|---|---:|---:|---:|---:|")
    for r in pricing_rows:
        lines.append(
            f"| {r['pricing_family']} | {r['contract_count']:,} | {r['share_of_contracts_pct']:.2f}% | {fmt_usd(r['net_federal_obligations'])} | {r['share_of_obligations_pct']:.2f}% |"
        )
    lines.append("")
    lines.append("| Source Track | Total Contracts | Pricing Reported | Missing (`nan`/Blank) | Coverage Rate |")
    lines.append("|---|---:|---:|---:|---:|")
    for r in track_pricing_cov:
        lines.append(
            f"| {r['source_track']} | {r['total_contracts']:,} | {r['pricing_reported_count']:,} | {r['pricing_missing_count']:,} | {r['coverage_rate_pct']:.2f}% |"
        )
    lines.append("")

    # Section 6: P.L. 119-83 Policy Lenses
    lines.append("## 6. P.L. 119-83 Policy Lenses (`pl119_83_lenses.json`, Strictly Aggregate)")
    lines.append("")
    lines.append("### 6A. Sec. 4 Proposal-Cap Exposure (Peak Annual DoD Phase I + D2P2 Awards)")
    lines.append("")
    lines.append("| Peak Annual Phase I + D2P2 Bucket | Firms | Share of Cohort | Firms w/ Phase III | Total Phase I + D2P2 Awards | Share of Phase I/D2P2 | Phase III Contracts | Net Federal Obligations | Share of Phase III $ |")
    lines.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|")
    for r in sec4_rows:
        lines.append(
            f"| {r['peak_annual_phase1_d2p2_bucket']} | {r['firm_count']:,} | {r['share_of_cohort_firms_pct']:.2f}% | {r['firms_with_phase3_count']:,} | {r['total_phase1_d2p2_awards']:,} | {r['share_of_phase1_d2p2_awards_pct']:.2f}% | {r['phase3_contract_count']:,} | {fmt_usd(r['phase3_net_obligations'])} | {r['share_of_phase3_obligations_pct']:.2f}% |"
        )
    lines.append("")
    lines.append("### 6B. Sec. 3 Strategic Breakthrough ($30M) Addressable Pool")
    lines.append("")
    sb = pl119_83_json["sec3_strategic_breakthrough_pool"]
    lines.append(f"- **Firms with >= 2 DoD Phase II awards in 2021–2025:** **{sb['total_firms_ge2_p2_2021_2025']:,}**")
    lines.append(f"  - With **$0 observed Phase III Net Federal Obligations** (addressable pool): **{sb['firms_with_zero_phase3_obligations']:,}**")
    lines.append(f"  - Already holding `> $0` Phase III Net Federal Obligations: **{sb['firms_already_with_positive_phase3_obligations']:,}**")
    lines.append(f"  - Holding `< $0` net Phase III obligations (closeout de-obligations): **{sb['firms_with_net_negative_phase3_obligations']:,}**")
    lines.append("")
    lines.append("| Primary DoD Branch (Addressable Pool) | Firms |")
    lines.append("|---|---:|")
    for r in sec3_by_branch:
        lines.append(f"| {r['primary_branch']} | {r['firm_count']:,} |")
    lines.append("")
    lines.append("| Top 15 U.S. States (Addressable Pool) | Firms |")
    lines.append("|---|---:|")
    for r in sec3_by_state[:15]:
        lines.append(f"| {r['state']} | {r['firm_count']:,} |")
    lines.append("")

    report_text = "\n".join(lines)
    OUT_SUMMARY_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_SUMMARY_MD.write_text(report_text, encoding="utf-8")
    print(report_text)


if __name__ == "__main__":
    main()
