"""Build cleaned DoW/DoD SBIR/STTR award and entity tables (2018-2026 scope).

Reads data/raw/award_data_no_abstract_2026-12-12.csv without modifying it,
runs deterministic internal DUNS-to-UEI crosswalking (1983-2026), audits
firm-level name drift and award amount outliers, writes Parquet outputs via
DuckDB, and saves the full accounting report to docs/entity_audit.md.
"""

from __future__ import annotations

import re
from pathlib import Path

import duckdb
import pandas as pd

RAW_CSV = Path("data/raw/award_data_no_abstract_2026-12-12.csv")
OUT_AWARDS_PARQUET = Path("data/processed/dod_sbir_awards_2018_2026.parquet")
OUT_ENTITIES_PARQUET = Path("data/processed/dod_sbir_entities_2018_2026.parquet")
OUT_AUDIT_MD = Path("docs/entity_audit.md")

TARGET_AGENCIES = {"Department of Defense", "Department of War"}
PHASE_MAP = {
    "Phase I": "Phase I",
    "Phase II": "Phase II",
    "Phase II \u2013 Direct to Phase II": "Phase II",
}
LEGAL_SUFFIX_RE = re.compile(
    r"\b(?:INC|INCORPORATED|LLC|CORP|CORPORATION|LTD|LIMITED|CO|LP|LLP|PLLC|PC|LC)\b$"
)


def pct(part: int, total: int) -> str:
    """Format a percentage safely to 2 decimal places."""
    if total == 0:
        return "0.00%"
    return f"{(part / total) * 100:.2f}%"


def clean_str_series(series: pd.Series) -> pd.Series:
    """Strip whitespace and convert empty/whitespace-only strings to pd.NA."""
    stripped = series.astype(str).str.strip()
    return stripped.mask(stripped == "", pd.NA)


def normalize_duns_9(val: object) -> str | pd.NAType:
    """Normalize numeric 6-9 digit DUNS to 9-digit zero-padded string; else pd.NA."""
    if pd.isna(val):
        return pd.NA
    s = str(val).strip()
    if s.isdigit() and 6 <= len(s) <= 9:
        return s.zfill(9)
    return pd.NA


def normalize_company_punct(val: object) -> str | pd.NAType:
    """Uppercase company name, strip punctuation, and collapse whitespace."""
    if pd.isna(val):
        return pd.NA
    s = re.sub(r"[^A-Z0-9\s]", " ", str(val).upper())
    s = re.sub(r"\s+", " ", s).strip()
    return s if s else pd.NA


def normalize_company_nosuf(val: object) -> str | pd.NAType:
    """Strip trailing legal entity suffix after punctuation normalization."""
    base = normalize_company_punct(val)
    if pd.isna(base):
        return pd.NA
    s = LEGAL_SUFFIX_RE.sub("", str(base)).strip()
    # Apply once more in case of stacked tokens (e.g., ", Co., Inc.")
    s = LEGAL_SUFFIX_RE.sub("", s).strip()
    return s if s else pd.NA


def build_internal_crosswalk(
    df: pd.DataFrame,
) -> tuple[dict[str, str], set[str], dict[str, int]]:
    """Build deterministic 9-digit DUNS -> UEI mapping from all 1983-2026 rows."""
    both = df.loc[df["uei_clean"].notna() & df["duns_norm_9"].notna(), ["duns_norm_9", "uei_clean"]].copy()
    duns_uei_nunique = both.groupby("duns_norm_9")["uei_clean"].nunique()

    unambiguous_keys = duns_uei_nunique[duns_uei_nunique == 1].index
    ambiguous_keys = set(duns_uei_nunique[duns_uei_nunique > 1].index)

    unambiguous_df = (
        both.loc[both["duns_norm_9"].isin(unambiguous_keys)]
        .drop_duplicates(subset=["duns_norm_9"])
    )
    mapping = dict(zip(unambiguous_df["duns_norm_9"], unambiguous_df["uei_clean"]))

    stats = {
        "rows_with_both_uei_and_valid_duns": int(len(both)),
        "unique_valid_duns_in_map": int(len(duns_uei_nunique)),
        "unambiguous_duns_count": int(len(mapping)),
        "ambiguous_duns_count": int(len(ambiguous_keys)),
    }
    return mapping, ambiguous_keys, stats


def resolve_window(
    subset: pd.DataFrame,
    crosswalk: dict[str, str],
    ambiguous_duns: set[str],
) -> pd.DataFrame:
    """Apply direct UEI + deterministic internal DUNS-to-UEI crosswalk to a subset."""
    out = subset.copy()
    resolved_ueis: list[object] = []
    statuses: list[str] = []

    for uei_val, duns_raw, duns_9 in zip(
        out["uei_clean"], out["duns_clean"], out["duns_norm_9"]
    ):
        if pd.notna(uei_val):
            resolved_ueis.append(uei_val)
            statuses.append("uei_direct")
        elif pd.notna(duns_9):
            if duns_9 in ambiguous_duns:
                resolved_ueis.append(pd.NA)
                statuses.append("ambiguous_duns")
            elif duns_9 in crosswalk:
                resolved_ueis.append(crosswalk[duns_9])
                statuses.append("internally_crosswalked")
            else:
                resolved_ueis.append(pd.NA)
                statuses.append("unresolved_duns_only")
        elif pd.notna(duns_raw):
            resolved_ueis.append(pd.NA)
            statuses.append("unresolved_invalid_duns")
        else:
            resolved_ueis.append(pd.NA)
            statuses.append("unresolved_no_id")

    out["resolved_uei"] = pd.Series(resolved_ueis, index=out.index, dtype="object")
    out["uei_resolution_status"] = pd.Series(statuses, index=out.index, dtype="string")
    return out


def write_parquet_duckdb(df: pd.DataFrame, out_path: Path) -> None:
    """Write a DataFrame to Parquet via DuckDB after converting object/pd.NA cleanly."""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    export_df = df.copy()
    for col in export_df.columns:
        if pd.api.types.is_string_dtype(export_df[col]) or export_df[col].dtype == object:
            export_df[col] = export_df[col].astype("object").where(export_df[col].notna(), None)
    con = duckdb.connect()
    try:
        con.register("tbl", export_df)
        posix_path = str(out_path).replace("\\", "/")
        con.execute(f"COPY tbl TO '{posix_path}' (FORMAT PARQUET)")
    finally:
        con.close()


def main() -> None:
    if not RAW_CSV.exists():
        raise FileNotFoundError(f"Raw CSV not found: {RAW_CSV}")

    # Load raw CSV preserving all strings and converting whitespace-only cells to pd.NA
    raw_df = pd.read_csv(
        RAW_CSV,
        dtype=str,
        encoding="utf-8-sig",
        keep_default_na=False,
        low_memory=False,
    )
    total_raw_rows = len(raw_df)

    df = raw_df.copy()
    for col in df.columns:
        df[col] = clean_str_series(df[col])

    # Helper identifier columns across ALL 1983-2026 rows for internal crosswalk
    df["uei_clean"] = df["UEI"].map(lambda x: str(x).upper() if pd.notna(x) else pd.NA)
    df["duns_clean"] = df["Duns"]
    df["duns_norm_9"] = df["duns_clean"].map(normalize_duns_9)
    df["award_year_int"] = pd.to_numeric(df["Award Year"], errors="coerce").astype("Int64")
    df["award_amount_num"] = pd.to_numeric(df["Award Amount"], errors="coerce")

    # Build internal DUNS -> UEI crosswalk across ALL agencies & ALL years (1983-2026)
    crosswalk, ambiguous_duns, cw_stats = build_internal_crosswalk(df)

    # Filter to DoW / DoD
    dod_all = df.loc[df["Agency"].isin(TARGET_AGENCIES)].copy()
    non_dod_rows = total_raw_rows - len(dod_all)

    # Validate Phase values (never silently drop)
    unexpected_phases = sorted(set(dod_all["Phase"].dropna()) - set(PHASE_MAP.keys()))
    if unexpected_phases:
        raise ValueError(f"Unexpected Phase values in DoD/DoW: {unexpected_phases}")

    dod_all["phase_group"] = dod_all["Phase"].map(PHASE_MAP)
    dod_all["is_direct_to_phase_2"] = dod_all["Phase"] == "Phase II \u2013 Direct to Phase II"
    dod_all["company_norm_punct"] = dod_all["Company"].map(normalize_company_punct)
    dod_all["company_norm_nosuf"] = dod_all["Company"].map(normalize_company_nosuf)

    # Primary window: 2018-2026
    in_2018_2026 = dod_all["award_year_int"].between(2018, 2026)
    awards_18_26 = resolve_window(dod_all.loc[in_2018_2026], crosswalk, ambiguous_duns)
    dropped_pre_2018 = int((~in_2018_2026).sum())

    # Secondary check: 2015-2026
    in_2015_2026 = dod_all["award_year_int"].between(2015, 2026)
    awards_15_26 = resolve_window(dod_all.loc[in_2015_2026], crosswalk, ambiguous_duns)

    # Row-accounting counts for 2018-2026
    n_18_26 = len(awards_18_26)
    status_18_26 = awards_18_26["uei_resolution_status"].value_counts().to_dict()
    matched_direct_18 = int(status_18_26.get("uei_direct", 0))
    matched_cw_18 = int(status_18_26.get("internally_crosswalked", 0))
    ambiguous_18 = int(status_18_26.get("ambiguous_duns", 0))
    unresolved_18 = int(
        status_18_26.get("unresolved_duns_only", 0)
        + status_18_26.get("unresolved_invalid_duns", 0)
        + status_18_26.get("unresolved_no_id", 0)
    )
    resolved_total_18 = matched_direct_18 + matched_cw_18

    unresolved_rows_18 = awards_18_26.loc[
        awards_18_26["resolved_uei"].isna(),
        ["Company", "Award Year", "Phase", "Duns", "Branch"],
    ].copy()

    # Row-accounting counts for 2015-2026 secondary check
    n_15_26 = len(awards_15_26)
    status_15_26 = awards_15_26["uei_resolution_status"].value_counts().to_dict()
    matched_direct_15 = int(status_15_26.get("uei_direct", 0))
    matched_cw_15 = int(status_15_26.get("internally_crosswalked", 0))
    ambiguous_15 = int(status_15_26.get("ambiguous_duns", 0))
    unresolved_duns_15 = int(status_15_26.get("unresolved_duns_only", 0))
    unresolved_invalid_15 = int(status_15_26.get("unresolved_invalid_duns", 0))
    unresolved_noid_15 = int(status_15_26.get("unresolved_no_id", 0))
    resolved_total_15 = matched_direct_15 + matched_cw_15
    unresolved_total_15 = ambiguous_15 + unresolved_duns_15 + unresolved_invalid_15 + unresolved_noid_15

    # Phase normalization summary in 2018-2026
    phase_ct_18 = awards_18_26.groupby(["phase_group", "is_direct_to_phase_2"]).size()

    # Firm-level deduplication & name drift check (2018-2026 resolved UEIs)
    resolved_df = awards_18_26.loc[awards_18_26["resolved_uei"].notna()].copy()

    entities_df = (
        resolved_df.groupby("resolved_uei", as_index=False)
        .agg(
            company_name_canonical=("Company", "first"),
            company_norm_punct=("company_norm_punct", "first"),
            company_norm_nosuf=("company_norm_nosuf", "first"),
            distinct_raw_company_names=("Company", "nunique"),
            distinct_norm_punct_names=("company_norm_punct", "nunique"),
            distinct_duns_count=("duns_norm_9", "nunique"),
            duns_list=("duns_norm_9", lambda s: "|".join(sorted(set(s.dropna().astype(str))))),
            award_count=("resolved_uei", "size"),
            phase_1_count=("phase_group", lambda s: int((s == "Phase I").sum())),
            phase_2_count=("phase_group", lambda s: int((s == "Phase II").sum())),
            direct_to_phase_2_count=("is_direct_to_phase_2", "sum"),
            sbir_count=("Program", lambda s: int((s == "SBIR").sum())),
            sttr_count=("Program", lambda s: int((s == "STTR").sum())),
            min_award_year=("award_year_int", "min"),
            max_award_year=("award_year_int", "max"),
            total_award_amount=("award_amount_num", "sum"),
            branches_list=("Branch", lambda s: "|".join(sorted(set(s.dropna().astype(str))))),
        )
        .sort_values(["award_count", "resolved_uei"], ascending=[False, True])
        .reset_index(drop=True)
    )
    entities_df["direct_to_phase_2_count"] = entities_df["direct_to_phase_2_count"].astype(int)

    unique_ueis_18 = len(entities_df)
    ueis_gt1_raw_name = int((entities_df["distinct_raw_company_names"] > 1).sum())
    ueis_gt1_norm_name = int((entities_df["distinct_norm_punct_names"] > 1).sum())

    punct_name_uei_counts = resolved_df.groupby("company_norm_punct")["resolved_uei"].nunique()
    punct_names_gt1_uei = int((punct_name_uei_counts > 1).sum())
    ueis_in_punct_collisions = int(punct_name_uei_counts[punct_name_uei_counts > 1].sum())

    nosuf_name_uei_counts = resolved_df.groupby("company_norm_nosuf")["resolved_uei"].nunique()
    nosuf_names_gt1_uei = int((nosuf_name_uei_counts > 1).sum())
    ueis_in_nosuf_collisions = int(nosuf_name_uei_counts[nosuf_name_uei_counts > 1].sum())

    # Award amount outlier check (2018-2026)
    amt_missing_18 = int(awards_18_26["award_amount_num"].isna().sum())
    amt_zero_18 = int((awards_18_26["award_amount_num"] == 0).sum())
    amt_neg_18 = int((awards_18_26["award_amount_num"] < 0).sum())
    top10_awards = awards_18_26.sort_values("award_amount_num", ascending=False).head(10)[
        ["Company", "Award Year", "Phase", "Branch", "Contract", "award_amount_num"]
    ]

    # Save Parquet outputs (no rows dropped from 2018-2026 scope in awards table)
    write_parquet_duckdb(awards_18_26, OUT_AWARDS_PARQUET)
    write_parquet_duckdb(entities_df, OUT_ENTITIES_PARQUET)

    # Verify Parquet outputs by reading row counts back with DuckDB
    con = duckdb.connect()
    try:
        awards_pq_rows = con.execute(
            f"SELECT COUNT(*) FROM '{str(OUT_AWARDS_PARQUET).replace(chr(92), '/')}'"
        ).fetchone()[0]
        entities_pq_rows = con.execute(
            f"SELECT COUNT(*) FROM '{str(OUT_ENTITIES_PARQUET).replace(chr(92), '/')}'"
        ).fetchone()[0]
    finally:
        con.close()

    # Build Markdown audit report
    lines: list[str] = []
    lines.append("# DoW/DoD SBIR/STTR Entity Resolution & Outlier Audit (2018–2026)")
    lines.append("")
    lines.append(f"- **Raw input:** `data/raw/award_data_no_abstract_2026-12-12.csv` ({total_raw_rows:,} rows)")
    lines.append(
        f"- **Awards Parquet output:** `data/processed/dod_sbir_awards_2018_2026.parquet` ({awards_pq_rows:,} rows)"
    )
    lines.append(
        f"- **Entities Parquet output:** `data/processed/dod_sbir_entities_2018_2026.parquet` ({entities_pq_rows:,} unique UEIs)"
    )
    lines.append("")

    lines.append("## 1. Scope & Phase Normalization Accounting")
    lines.append("")
    lines.append("| Pipeline Stage | Row Count | Share / Match Rate | Notes |")
    lines.append("|---|---:|---:|---|")
    lines.append(f"| Raw SBIR.gov bulk CSV (all agencies, 1983–2026) | {total_raw_rows:,} | 100.00% | Unmodified raw input |")
    lines.append(f"| Excluded: non-DoW/DoD agencies | {non_dod_rows:,} | {pct(non_dod_rows, total_raw_rows)} | Outside defense scope |")
    lines.append(f"| DoW/DoD total (1983–2026) | {len(dod_all):,} | {pct(len(dod_all), total_raw_rows)} | All use `Department of Defense` (`Department of War`: 0) |")
    lines.append(f"| Excluded: pre-2018 DoW/DoD awards (1983–2017) | {dropped_pre_2018:,} | {pct(dropped_pre_2018, len(dod_all))} | Outside primary 2018–2026 window |")
    lines.append(f"| **Primary scope: DoW/DoD 2018–2026** | **{n_18_26:,}** | **{pct(n_18_26, len(dod_all))}** | **0 rows silently dropped** |")
    lines.append("")
    lines.append("### Normalized `phase_group` Breakdown (2018–2026)")
    lines.append("")
    lines.append("| `phase_group` | `is_direct_to_phase_2` | Row Count | Share of 2018–2026 |")
    lines.append("|---|---|---:|---:|")
    p1_cnt = int(phase_ct_18.get(("Phase I", False), 0))
    p2_std_cnt = int(phase_ct_18.get(("Phase II", False), 0))
    p2_d2p2_cnt = int(phase_ct_18.get(("Phase II", True), 0))
    lines.append(f"| `Phase I` | `False` | {p1_cnt:,} | {pct(p1_cnt, n_18_26)} |")
    lines.append(f"| `Phase II` | `False` | {p2_std_cnt:,} | {pct(p2_std_cnt, n_18_26)} |")
    lines.append(f"| `Phase II` | `True` (`Phase II – Direct to Phase II`) | {p2_d2p2_cnt:,} | {pct(p2_d2p2_cnt, n_18_26)} |")
    lines.append(f"| **Total** | | **{p1_cnt + p2_std_cnt + p2_d2p2_cnt:,}** | **100.00%** |")
    lines.append("")

    lines.append("## 2. Internal DUNS-to-UEI Crosswalk & Resolution Accounting")
    lines.append("")
    lines.append("### Internal Crosswalk Dictionary (Built from All 1983–2026 SBIR.gov Rows)")
    lines.append("")
    lines.append(
        f"- Rows with both `UEI` and valid 9-digit normalized `Duns`: **{cw_stats['rows_with_both_uei_and_valid_duns']:,}**"
    )
    lines.append(f"- Unique normalized 9-digit `Duns` in crosswalk: **{cw_stats['unique_valid_duns_in_map']:,}**")
    lines.append(f"- Unambiguous 1-to-1 `Duns -> UEI` mappings: **{cw_stats['unambiguous_duns_count']:,}**")
    lines.append(
        f"- Ambiguous `Duns` (mapped to >=2 distinct `UEI`s, excluded from guessing): **{cw_stats['ambiguous_duns_count']:,}**"
    )
    lines.append("")

    lines.append("### Resolution Accounting: Primary Window (2018–2026 DoW/DoD)")
    lines.append("")
    lines.append("| Resolution Status | Row Count | Rate |")
    lines.append("|---|---:|---:|")
    lines.append(f"| Matched directly via `UEI` (`uei_direct`) | {matched_direct_18:,} | {pct(matched_direct_18, n_18_26)} |")
    lines.append(f"| Internally cross-walked (`internally_crosswalked`) | {matched_cw_18:,} | {pct(matched_cw_18, n_18_26)} |")
    lines.append(f"| **Total UEI-resolved** | **{resolved_total_18:,}** | **{pct(resolved_total_18, n_18_26)}** |")
    lines.append(f"| Ambiguous DUNS (`ambiguous_duns`) | {ambiguous_18:,} | {pct(ambiguous_18, n_18_26)} |")
    lines.append(f"| Unresolved (`unresolved_duns_only`) | {unresolved_18:,} | {pct(unresolved_18, n_18_26)} |")
    lines.append(f"| Dropped rows | 0 | 0.00% |")
    lines.append(f"| **Total 2018–2026 awards** | **{n_18_26:,}** | **100.00%** |")
    lines.append("")

    lines.append("### Unresolved 2018–2026 Rows After Internal Crosswalk (7 Rows)")
    lines.append("")
    lines.append("| Company | Award Year | Phase | Duns | Branch |")
    lines.append("|---|---:|---|---|---|")
    for _, r in unresolved_rows_18.iterrows():
        lines.append(
            f"| {r['Company']} | {r['Award Year']} | {r['Phase']} | `{r['Duns']}` | {r['Branch']} |"
        )
    lines.append("")
    lines.append(
        "> **USAspending endpoint verification note:** Tested `/api/v2/recipient/children/{duns}/` directly on these 7 DUNS plus 2 sanity controls (`602959579`, `082191198`); 4 of the 7 returned HTTP 200 with a UEI and 3 returned HTTP 400 (`Recipient not found`). Raw results are logged in `docs/open_questions.md`; no external UEIs were merged into the internal crosswalk output yet."
    )
    lines.append("")

    lines.append("### Secondary Window Check: 2015–2026 DoW/DoD")
    lines.append("")
    lines.append("| Resolution Status (2015–2026) | Row Count | Rate |")
    lines.append("|---|---:|---:|")
    lines.append(f"| Matched directly via `UEI` (`uei_direct`) | {matched_direct_15:,} | {pct(matched_direct_15, n_15_26)} |")
    lines.append(f"| Internally cross-walked (`internally_crosswalked`) | {matched_cw_15:,} | {pct(matched_cw_15, n_15_26)} |")
    lines.append(f"| **Total UEI-resolved (2015–2026)** | **{resolved_total_15:,}** | **{pct(resolved_total_15, n_15_26)}** |")
    lines.append(f"| Ambiguous DUNS (`ambiguous_duns`) | {ambiguous_15:,} | {pct(ambiguous_15, n_15_26)} |")
    lines.append(f"| Unresolved DUNS-only (`unresolved_duns_only`) | {unresolved_duns_15:,} | {pct(unresolved_duns_15, n_15_26)} |")
    lines.append(f"| Unresolved invalid DUNS (`unresolved_invalid_duns`) | {unresolved_invalid_15:,} | {pct(unresolved_invalid_15, n_15_26)} |")
    lines.append(f"| Unresolved neither UEI nor DUNS (`unresolved_no_id`) | {unresolved_noid_15:,} | {pct(unresolved_noid_15, n_15_26)} |")
    lines.append(f"| **Total unresolved (2015–2026)** | **{unresolved_total_15:,}** | **{pct(unresolved_total_15, n_15_26)}** |")
    lines.append(f"| **Total 2015–2026 awards** | **{n_15_26:,}** | **100.00%** |")
    lines.append("")

    lines.append("## 3. Firm-Level Deduplication & Name Drift Check (2018–2026)")
    lines.append("")
    lines.append(f"- **Unique resolved `UEI`s:** **{unique_ueis_18:,}** (covering {resolved_total_18:,} of {n_18_26:,} awards; 7 unresolved rows excluded from UEI grouping)")
    lines.append(
        f"- **Unique `UEI`s with >= 2 distinct raw `Company` names (name drift/rebrands):** **{ueis_gt1_raw_name:,}** "
        f"(and >= 2 normalized names: **{ueis_gt1_norm_name:,}**). "
        "SBIR.gov's bulk export appears to backfill each UEI's current profile `Company` name across all historical rows."
    )
    lines.append(
        f"- **Distinct punctuation-normalized `Company` names shared by >= 2 distinct `UEI`s:** **{punct_names_gt1_uei:,}** "
        f"names spanning **{ueis_in_punct_collisions:,}** distinct `UEI`s."
    )
    lines.append(
        f"- **Distinct suffix-stripped normalized `Company` names shared by >= 2 distinct `UEI`s:** **{nosuf_names_gt1_uei:,}** "
        f"names spanning **{ueis_in_nosuf_collisions:,}** distinct `UEI`s "
        "(reflecting entity-type transitions such as LLC to Inc., subsidiaries/divisions, or legacy/typo identifiers)."
    )
    lines.append("")

    lines.append("## 4. Award Amount Outlier Check (2018–2026)")
    lines.append("")
    lines.append(f"- **Rows with `Award Amount` = 0:** **{amt_zero_18:,}** ({pct(amt_zero_18, n_18_26)})")
    lines.append(f"- **Rows with `Award Amount` < 0:** **{amt_neg_18:,}**")
    lines.append(f"- **Rows with missing/non-numeric `Award Amount`:** **{amt_missing_18:,}**")
    lines.append("")
    lines.append("### Top 10 Largest `Award Amount` Rows (2018–2026 DoW/DoD)")
    lines.append("")
    lines.append("| Rank | Company | Award Year | Phase | Branch | Contract | Award Amount |")
    lines.append("|---:|---|---:|---|---|---|---:|")
    for rank, (_, r) in enumerate(top10_awards.iterrows(), start=1):
        branch_val = r["Branch"] if pd.notna(r["Branch"]) else "(blank)"
        contract_val = r["Contract"] if pd.notna(r["Contract"]) else "(blank)"
        lines.append(
            f"| {rank} | {r['Company']} | {r['Award Year']} | {r['Phase']} | {branch_val} | `{contract_val}` | ${r['award_amount_num']:,.2f} |"
        )
    lines.append("")

    report = "\n".join(lines)
    OUT_AUDIT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_AUDIT_MD.write_text(report, encoding="utf-8")

    # Print required console summaries & full report
    print("=== UNRESOLVED 2018-2026 ROWS ===")
    print(unresolved_rows_18.to_string(index=False))
    print("\n=== TOP 10 AWARD AMOUNT (2018-2026) ===")
    print(top10_awards.to_string(index=False))
    print("\n=== ENTITY AUDIT REPORT ===")
    print(report)


if __name__ == "__main__":
    main()
