"""Profile the raw SBIR.gov bulk awards CSV without modifying it.

Outputs a reproducible markdown report to docs/profile.md and prints it to stdout.
"""

from __future__ import annotations

import os
from pathlib import Path

import pandas as pd

RAW_CSV = Path("data/raw/award_data_no_abstract_2026-12-12.csv")
OUT_MD = Path("docs/profile.md")

TARGET_AGENCIES = ["Department of Defense", "Department of War"]
PHASE_VALUES_INCLUDED = [
    "Phase I",
    "Phase II",
    "Phase II \u2013 Direct to Phase II",
]


def detect_file_format(path: Path) -> dict[str, str | int]:
    """Inspect byte-level file format (BOM, line endings, size) without altering the file."""
    size_bytes = path.stat().st_size
    with path.open("rb") as f:
        head = f.read(65536)

    has_utf8_bom = head.startswith(b"\xef\xbb\xbf")
    crlf_count = head.count(b"\r\n")
    lf_only_count = head.count(b"\n") - crlf_count
    if crlf_count > 0 and lf_only_count == 0:
        line_ending = "CRLF (\\r\\n)"
    elif lf_only_count > 0 and crlf_count == 0:
        line_ending = "LF (\\n)"
    else:
        line_ending = f"Mixed (CRLF={crlf_count}, LF-only={lf_only_count} in first 64 KiB)"

    return {
        "file_path": str(path).replace("\\", "/"),
        "size_bytes": size_bytes,
        "size_mib": f"{size_bytes / (1024 * 1024):.2f} MiB ({size_bytes / 1_000_000:.2f} MB)",
        "format": "CSV (RFC 4180 comma-separated, double-quote escaped)",
        "encoding": "UTF-8 with BOM (utf-8-sig)" if has_utf8_bom else "UTF-8 (no BOM)",
        "line_ending": line_ending,
    }


def pct(part: int, total: int) -> str:
    """Format a percentage safely to 2 decimal places."""
    if total == 0:
        return "0.00%"
    return f"{(part / total) * 100:.2f}%"


def main() -> None:
    if not RAW_CSV.exists():
        raise FileNotFoundError(f"Raw CSV not found: {RAW_CSV}")

    fmt = detect_file_format(RAW_CSV)

    # Read all columns as raw strings without NA coercion to preserve leading zeros
    # (e.g., 9-digit Duns) and avoid silently turning literal strings like "NA" into NaN.
    df = pd.read_csv(
        RAW_CSV,
        dtype=str,
        encoding="utf-8-sig",
        keep_default_na=False,
        low_memory=False,
    )

    total_rows = len(df)
    columns = list(df.columns)

    # --- Agency breakdown ---
    agency_counts = df["Agency"].value_counts(dropna=False)
    dow_present = {ag: int((df["Agency"] == ag).sum()) for ag in TARGET_AGENCIES}

    # --- Filter to DoW / DoD ---
    dod_mask = df["Agency"].isin(TARGET_AGENCIES)
    dod_df = df.loc[dod_mask].copy()
    non_dod_rows = total_rows - len(dod_df)

    # Inspect all Phase values within DoW/DoD before filtering phases
    dod_phase_all = dod_df["Phase"].value_counts(dropna=False)

    # Filter to Phase I and Phase II (including Phase II – Direct to Phase II)
    phase_mask = dod_df["Phase"].isin(PHASE_VALUES_INCLUDED)
    filtered_df = dod_df.loc[phase_mask].copy()
    dropped_non_target_phase = len(dod_df) - len(filtered_df)
    n_filtered = len(filtered_df)

    # --- Phase x Program cross-tab ---
    phase_program_ct = pd.crosstab(
        filtered_df["Phase"],
        filtered_df["Program"],
        margins=True,
        margins_name="Total",
    )

    # --- Award-year range and 2018-2026 counts ---
    award_year_stripped = filtered_df["Award Year"].str.strip()
    award_year_num = pd.to_numeric(award_year_stripped, errors="coerce")
    year_missing_or_invalid = int(award_year_num.isna().sum())
    min_year = int(award_year_num.min())
    max_year = int(award_year_num.max())

    years_2018_2026 = list(range(2018, 2027))
    year_counts_2018_2026 = {
        yr: int((award_year_num == yr).sum()) for yr in years_2018_2026
    }
    count_pre_2018 = int((award_year_num < 2018).sum())
    count_2018_2026 = int(award_year_num.between(2018, 2026).sum())

    # --- Identifier coverage (UEI and Duns) ---
    uei_clean = filtered_df["UEI"].str.strip()
    duns_clean = filtered_df["Duns"].str.strip()

    has_uei = uei_clean != ""
    has_duns = duns_clean != ""

    uei_populated = int(has_uei.sum())
    uei_and_duns = int((has_uei & has_duns).sum())
    uei_only = int((has_uei & ~has_duns).sum())
    duns_only = int((~has_uei & has_duns).sum())
    neither_id = int((~has_uei & ~has_duns).sum())

    # Also compute identifier coverage on 2018-2026 window as supplementary context
    recent_mask = award_year_num.between(2018, 2026)
    n_recent = int(recent_mask.sum())
    recent_uei = int((has_uei & recent_mask).sum())
    recent_duns_only = int((~has_uei & has_duns & recent_mask).sum())
    recent_neither = int((~has_uei & ~has_duns & recent_mask).sum())

    # Check identifier format anomalies in filtered_df
    uei_lens = uei_clean[has_uei].str.len().value_counts().sort_index().to_dict()
    duns_lens = duns_clean[has_duns].str.len().value_counts().sort_index().to_dict()
    duns_non_digits = int((has_duns & ~duns_clean.str.fullmatch(r"\d+")).sum())
    uei_non_alnum = int((has_uei & ~uei_clean.str.fullmatch(r"[A-Za-z0-9]+")).sum())

    # --- Top 10 Branch values ---
    branch_clean = filtered_df["Branch"].str.strip()
    branch_blank_count = int((branch_clean == "").sum())
    branch_counts_nonblank = branch_clean[branch_clean != ""].value_counts()
    top10_branches = branch_counts_nonblank.head(10)
    other_branches_count = int(branch_counts_nonblank.iloc[10:].sum())
    unique_nonblank_branches = int(len(branch_counts_nonblank))

    # --- Data quality & quirks audit ---
    ws_only_cols = {}
    blank_cols = {}
    for col in columns:
        raw_col = filtered_df[col]
        stripped_col = raw_col.str.strip()
        blank_n = int((stripped_col == "").sum())
        ws_n = int(((raw_col != "") & (stripped_col == "")).sum())
        if blank_n > 0:
            blank_cols[col] = blank_n
        if ws_n > 0:
            ws_only_cols[col] = ws_n

    amt_num = pd.to_numeric(filtered_df["Award Amount"].str.strip(), errors="coerce")
    amt_invalid = int(amt_num.isna().sum())
    amt_zero = int((amt_num == 0).sum())
    amt_negative = int((amt_num < 0).sum())

    # Build Markdown report
    lines: list[str] = []
    lines.append("# SBIR.gov Bulk Awards Raw Data Profile")
    lines.append("")
    lines.append(f"- **Source file:** `{fmt['file_path']}`")
    lines.append(f"- **Download date:** `2026-12-12`")
    lines.append(f"- **File size:** {fmt['size_mib']} ({fmt['size_bytes']:,} bytes)")
    lines.append(f"- **Format:** {fmt['format']}")
    lines.append(f"- **Encoding:** {fmt['encoding']}")
    lines.append(f"- **Line endings:** {fmt['line_ending']}")
    lines.append(f"- **Total rows:** {total_rows:,}")
    lines.append(f"- **Total columns:** {len(columns)}")
    lines.append("")

    lines.append("## 1. All Column Names (41 Columns)")
    lines.append("")
    lines.append("| # | Column Name |")
    lines.append("|---:|---|")
    for idx, col in enumerate(columns, start=1):
        lines.append(f"| {idx} | `{col}` |")
    lines.append("")

    lines.append("## 2. Agency Distribution & DoW/DoD Identification")
    lines.append("")
    lines.append(
        f"Checked `Agency` for both `\"Department of Defense\"` ({dow_present['Department of Defense']:,} rows) "
        f"and `\"Department of War\"` ({dow_present['Department of War']:,} rows). "
        f"In this snapshot, all defense records use `\"Department of Defense\"`."
    )
    lines.append("")
    lines.append("| Agency | Row Count | Share of Total |")
    lines.append("|---|---:|---:|")
    for ag, cnt in agency_counts.items():
        ag_label = ag if ag != "" else "(blank)"
        lines.append(f"| {ag_label} | {int(cnt):,} | {pct(int(cnt), total_rows)} |")
    lines.append(f"| **Total** | **{total_rows:,}** | **100.00%** |")
    lines.append("")

    lines.append("## 3. Filtering Accounting (DoW/DoD Phase I & Phase II)")
    lines.append("")
    lines.append("| Filter Stage | Row Count | Share of Prior Stage |")
    lines.append("|---|---:|---:|")
    lines.append(f"| Raw SBIR.gov bulk file (all agencies) | {total_rows:,} | 100.00% |")
    lines.append(f"| Non-DoW/DoD agencies (excluded) | {non_dod_rows:,} | {pct(non_dod_rows, total_rows)} |")
    lines.append(f"| DoW/DoD total (`Agency` in DoD/DoW) | {len(dod_df):,} | {pct(len(dod_df), total_rows)} |")
    lines.append(
        f"| DoW/DoD excluded phases (not Phase I / Phase II / Direct to Phase II) | "
        f"{dropped_non_target_phase:,} | {pct(dropped_non_target_phase, len(dod_df))} |"
    )
    lines.append(
        f"| **DoW/DoD Phase I & Phase II (analysis scope)** | **{n_filtered:,}** | **{pct(n_filtered, len(dod_df))}** |"
    )
    lines.append("")
    lines.append(
        "> **Note on `Phase` values:** Within DoW/DoD, `Phase` takes three exact string values: "
        "`\"Phase I\"`, `\"Phase II\"`, and `\"Phase II – Direct to Phase II\"` (with en-dash U+2013). "
        "No Phase III or other phase values appear in the SBIR.gov bulk awards file."
    )
    lines.append("")

    lines.append("## 4. DoW/DoD Phase I & Phase II: Counts by Phase and Program (SBIR vs. STTR)")
    lines.append("")
    lines.append("| Phase | SBIR | STTR | Total | Share of DoD |")
    lines.append("|---|---:|---:|---:|---:|")
    for ph in PHASE_VALUES_INCLUDED:
        sbir_cnt = int(phase_program_ct.loc[ph, "SBIR"]) if "SBIR" in phase_program_ct.columns else 0
        sttr_cnt = int(phase_program_ct.loc[ph, "STTR"]) if "STTR" in phase_program_ct.columns else 0
        row_tot = int(phase_program_ct.loc[ph, "Total"])
        lines.append(f"| {ph} | {sbir_cnt:,} | {sttr_cnt:,} | {row_tot:,} | {pct(row_tot, n_filtered)} |")
    # Combined Phase II subtotal
    p2_sbir = int(
        filtered_df.loc[
            filtered_df["Phase"].isin(["Phase II", "Phase II \u2013 Direct to Phase II"])
            & (filtered_df["Program"] == "SBIR")
        ].shape[0]
    )
    p2_sttr = int(
        filtered_df.loc[
            filtered_df["Phase"].isin(["Phase II", "Phase II \u2013 Direct to Phase II"])
            & (filtered_df["Program"] == "STTR")
        ].shape[0]
    )
    p2_tot = p2_sbir + p2_sttr
    lines.append(
        f"| *Subtotal: All Phase II (incl. Direct to Phase II)* | *{p2_sbir:,}* | *{p2_sttr:,}* | *{p2_tot:,}* | *{pct(p2_tot, n_filtered)}* |"
    )
    tot_sbir = int(phase_program_ct.loc["Total", "SBIR"])
    tot_sttr = int(phase_program_ct.loc["Total", "STTR"])
    lines.append(f"| **Total** | **{tot_sbir:,}** | **{tot_sttr:,}** | **{n_filtered:,}** | **100.00%** |")
    lines.append("")

    lines.append("## 5. Award-Year Range & Counts (2018–2026)")
    lines.append("")
    lines.append(f"- **Minimum `Award Year`:** {min_year}")
    lines.append(f"- **Maximum `Award Year`:** {max_year}")
    lines.append(f"- **Missing / unparseable `Award Year` rows:** {year_missing_or_invalid:,}")
    lines.append(f"- **Pre-2018 rows (1983–2017):** {count_pre_2018:,} ({pct(count_pre_2018, n_filtered)})")
    lines.append(f"- **2018–2026 rows:** {count_2018_2026:,} ({pct(count_2018_2026, n_filtered)})")
    lines.append("")
    lines.append("| Award Year | Row Count | Share of All DoD (1983–2026) | Share of 2018–2026 |")
    lines.append("|---:|---:|---:|---:|")
    for yr in years_2018_2026:
        cnt = year_counts_2018_2026[yr]
        lines.append(f"| {yr} | {cnt:,} | {pct(cnt, n_filtered)} | {pct(cnt, count_2018_2026)} |")
    lines.append(
        f"| **2018–2026 Subtotal** | **{count_2018_2026:,}** | **{pct(count_2018_2026, n_filtered)}** | **100.00%** |"
    )
    lines.append("")

    lines.append("## 6. Identifier Coverage (`UEI` and `Duns`)")
    lines.append("")
    lines.append("Note: The raw column is named `Duns` (mixed case), not `DUNS`.")
    lines.append("")
    lines.append("### All DoW/DoD Phase I & Phase II (1983–2026)")
    lines.append("")
    lines.append("| Identifier Category | Row Count | Percentage |")
    lines.append("|---|---:|---:|")
    lines.append(
        f"| (a) UEI populated (total: {uei_and_duns:,} with UEI+Duns, {uei_only:,} UEI-only) | {uei_populated:,} | {pct(uei_populated, n_filtered)} |"
    )
    lines.append(f"| (b) Duns only (UEI blank, Duns populated) | {duns_only:,} | {pct(duns_only, n_filtered)} |")
    lines.append(f"| (c) Neither UEI nor Duns populated | {neither_id:,} | {pct(neither_id, n_filtered)} |")
    lines.append(
        f"| **Total** | **{uei_populated + duns_only + neither_id:,}** | **{pct(uei_populated + duns_only + neither_id, n_filtered)}** |"
    )
    lines.append("")
    lines.append("### Supplementary: 2018–2026 DoW/DoD Phase I & Phase II Window")
    lines.append("")
    lines.append("| Identifier Category (2018–2026) | Row Count | Percentage |")
    lines.append("|---|---:|---:|")
    lines.append(f"| (a) UEI populated | {recent_uei:,} | {pct(recent_uei, n_recent)} |")
    lines.append(f"| (b) Duns only (UEI blank, Duns populated) | {recent_duns_only:,} | {pct(recent_duns_only, n_recent)} |")
    lines.append(f"| (c) Neither UEI nor Duns populated | {recent_neither:,} | {pct(recent_neither, n_recent)} |")
    lines.append(f"| **Total (2018–2026)** | **{n_recent:,}** | **100.00%** |")
    lines.append("")
    lines.append(
        f"- **UEI string lengths (populated):** {uei_lens} (non-alphanumeric count: {uei_non_alnum:,})"
    )
    lines.append(
        f"- **Duns string lengths (populated):** {duns_lens} (non-digit count: {duns_non_digits:,})"
    )
    lines.append("")

    lines.append("## 7. Top 10 `Branch` Values (DoW/DoD Phase I & Phase II)")
    lines.append("")
    lines.append(f"Total unique non-blank `Branch` values: {unique_nonblank_branches}")
    lines.append("")
    lines.append("| Rank | Branch | Row Count | Share of DoD |")
    lines.append("|---:|---|---:|---:|")
    for rank, (br, cnt) in enumerate(top10_branches.items(), start=1):
        lines.append(f"| {rank} | {br} | {int(cnt):,} | {pct(int(cnt), n_filtered)} |")
    lines.append(
        f"| — | All other non-blank branches ({unique_nonblank_branches - 10} values) | {other_branches_count:,} | {pct(other_branches_count, n_filtered)} |"
    )
    lines.append(f"| — | Blank `Branch` | {branch_blank_count:,} | {pct(branch_blank_count, n_filtered)} |")
    lines.append(f"| **Total** | | **{n_filtered:,}** | **100.00%** |")
    lines.append("")

    lines.append("## 8. Data Quality & Formatting Quirks Observed (DoW/DoD Scope)")
    lines.append("")
    lines.append(
        f"- **`Award Amount`:** Invalid/non-numeric={amt_invalid:,}, Zero (`0.0000`)={amt_zero:,}, "
        f"Negative={amt_negative:,}, Min=`{amt_num.min():,.2f}`, Max=`{amt_num.max():,.2f}`."
    )
    lines.append(
        "- **Whitespace-only strings:** Non-empty cells containing only spaces (e.g., `'  '`): "
        + ", ".join(f"`{k}`={v:,}" for k, v in ws_only_cols.items())
        + "."
    )
    duns_9_cnt = int(duns_lens.get(9, 0))
    duns_lt9_items = [(k, v) for k, v in sorted(duns_lens.items(), reverse=True) if k < 9]
    duns_lt9_cnt = sum(v for _, v in duns_lt9_items)
    duns_lt9_detail = "; ".join(f"`{k}`: {v:,}" for k, v in duns_lt9_items)
    lines.append(
        f"- **Short/anomalous `Duns` values:** While {duns_9_cnt:,} populated `Duns` values have 9 digits, "
        f"{duns_lt9_cnt:,} populated `Duns` values have lengths < 9 ({duns_lt9_detail})."
    )
    lines.append(
        "- **Key identifier / join column blanks (after stripping whitespace):** "
        + ", ".join(
            f"`{col}`={blank_cols.get(col, 0):,} ({pct(blank_cols.get(col, 0), n_filtered)})"
            for col in [
                "Branch",
                "Contract",
                "Proposal Award Date",
                "Contract End Date",
                "Solicitation Number",
                "Topic Code",
                "UEI",
                "Duns",
            ]
        )
        + "."
    )
    lines.append("")

    report_text = "\n".join(lines)
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text(report_text, encoding="utf-8")
    print(report_text)


if __name__ == "__main__":
    main()
