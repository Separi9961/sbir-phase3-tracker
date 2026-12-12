"""Task 3A: Lightweight Phase III data source and schema verification probe.

Tests four live public sources on small samples without running bulk ingestion:
1. FPDS Public ATOM feed (RESEARCH:SR3 and RESEARCH:ST3, 1 page each)
2. USAspending search + award detail endpoints (25 hits + 3 details)
3. USAspending download API 1-month micro-sample (2025-01-01 to 2025-01-31)
4. OTA (-9-) visibility check vs -C- control in USAspending
"""

from __future__ import annotations

import io
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any

import pandas as pd

OUT_PROBE_CSV = Path("data/raw/probe_usaspending_2026-12-12.csv")
OUT_PROBE_MD = Path("docs/phase3_schema_probe.md")

USER_AGENT = "Mozilla/5.0 (compatible; sbir-phase3-tracker/1.0)"
ATOM_NS = "{http://www.w3.org/2005/Atom}"
FPDS_NS = "{https://www.fpds.gov/FPDS}"


def http_get_text(url: str, timeout: int = 15) -> tuple[int, str]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, resp.read().decode("utf-8", errors="replace")


def http_get_bytes(url: str, timeout: int = 60) -> tuple[int, bytes]:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, resp.read()


def http_post_json(url: str, payload: dict[str, Any], timeout: int = 30) -> tuple[int, Any]:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        url,
        data=body,
        headers={
            "Content-Type": "application/json",
            "User-Agent": USER_AGENT,
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.status, json.loads(resp.read().decode("utf-8"))


def find_key_paths(obj: Any, target_substrings: tuple[str, ...], prefix: str = "") -> list[tuple[str, Any]]:
    """Recursively find JSON key paths whose key or scalar value matches target substrings."""
    hits: list[tuple[str, Any]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            path = f"{prefix}.{k}" if prefix else k
            k_low = str(k).lower()
            v_low = str(v).lower() if not isinstance(v, (dict, list)) and v is not None else ""
            if any(sub in k_low for sub in target_substrings) or any(
                sub in v_low for sub in ("sr3", "st3", "sbir", "sttr", "phase iii", "phase 3")
            ):
                if not isinstance(v, (dict, list)):
                    hits.append((path, v))
                else:
                    hits.append((path, f"<{type(v).__name__}>"))
            hits.extend(find_key_paths(v, target_substrings, path))
    elif isinstance(obj, list):
        for idx, item in enumerate(obj[:10]):
            hits.extend(find_key_paths(item, target_substrings, f"{prefix}[{idx}]"))
    return hits


def probe_fpds_atom() -> dict[str, Any]:
    """Test 1: Query FPDS ATOM feed for RESEARCH:SR3 and RESEARCH:ST3 (single page each)."""
    results: dict[str, Any] = {}
    target_tag_keywords = (
        "piid",
        "uei",
        "vendorname",
        "uelelegal",
        "legalbusinessname",
        "contractorname",
        "agencyid",
        "contractingoffice",
        "research",
        "obligatedamount",
        "signeddate",
        "descriptionofcontractrequirement",
    )

    for code in ("SR3", "ST3"):
        url = (
            "https://www.fpds.gov/ezsearch/FEEDS/ATOM"
            f"?s=FPDS&FEEDNAME=PUBLIC&VERSION=1.5.3&q=RESEARCH:{code}"
        )
        entry_info: dict[str, Any] = {"url": url}
        try:
            status, xml_text = http_get_text(url, timeout=15)
            entry_info["http_status"] = status
            entry_info["success"] = True
            root = ET.fromstring(xml_text)

            last_start = None
            for link in root.findall(f"{ATOM_NS}link"):
                if link.attrib.get("rel") == "last":
                    href = link.attrib.get("href", "")
                    m = re.search(r"start=(\d+)", href)
                    if m:
                        last_start = int(m.group(1))
            entries = root.findall(f"{ATOM_NS}entry")
            entry_info["entries_on_page"] = len(entries)
            entry_info["last_page_start_offset"] = last_start
            entry_info["approx_total_records"] = (
                f">= {last_start + 1:,} (last offset {last_start:,}, up to {last_start + 10:,})"
                if last_start is not None
                else f"{len(entries)} (single page)"
            )

            tag_samples: dict[str, dict[str, Any]] = {}
            if entries:
                first_entry = entries[0]

                def walk(el: ET.Element, path: str = "") -> None:
                    local = el.tag.split("}")[-1]
                    cur = f"{path}/{local}" if path else local
                    low = cur.lower()
                    if any(k in low for k in target_tag_keywords):
                        txt = (el.text or "").strip()
                        if txt or el.attrib:
                            tag_samples[cur] = {
                                "text": txt[:120],
                                "attrib": dict(el.attrib),
                            }
                    for child in el:
                        walk(child, cur)

                walk(first_entry)
            entry_info["tag_samples"] = tag_samples
        except Exception as exc:
            entry_info["success"] = False
            entry_info["error"] = repr(exc)
        results[code] = entry_info
    return results


def probe_usaspending_search_and_details() -> dict[str, Any]:
    """Test 2: Query spending_by_award for 25 DoD contracts matching SBIR / Phase III + 3 details."""
    base_filters = {
        "time_period": [{"start_date": "2017-10-01", "end_date": "2026-12-31"}],
        "award_type_codes": ["A", "B", "C", "D"],
        "agencies": [{"type": "awarding", "tier": "toptier", "name": "Department of Defense"}],
        "keywords": ["SBIR", "Phase III"],
    }
    count_url = "https://api.usaspending.gov/api/v2/search/spending_by_award_count/"
    search_url = "https://api.usaspending.gov/api/v2/search/spending_by_award/"

    _, count_resp = http_post_json(count_url, {"filters": base_filters}, timeout=20)
    total_hits_or = count_resp.get("results", {}).get("contracts")

    # Also check exact phrase "Phase III" count for comparison
    phrase_filters = dict(base_filters)
    phrase_filters["keywords"] = ["Phase III"]
    _, phrase_count_resp = http_post_json(count_url, {"filters": phrase_filters}, timeout=20)
    total_hits_phase3_only = phrase_count_resp.get("results", {}).get("contracts")

    fields = [
        "Award ID",
        "Recipient Name",
        "Recipient UEI",
        "Awarding Agency",
        "Awarding Sub Agency",
        "Start Date",
        "End Date",
        "Award Amount",
        "Description",
        "generated_internal_id",
    ]
    _, search_resp = http_post_json(
        search_url,
        {"fields": fields, "filters": base_filters, "limit": 25, "page": 1},
        timeout=25,
    )
    hits = search_resp.get("results", [])

    # Fetch award detail JSON for 3 hits (prefer at least one Phase III mention if present in top 25)
    detail_candidates = [
        h for h in hits if "phase iii" in (h.get("Description") or "").lower() or "phase 3" in (h.get("Description") or "").lower()
    ]
    chosen_for_detail = (detail_candidates[:2] + [h for h in hits if h not in detail_candidates])[:3]

    details: list[dict[str, Any]] = []
    for item in chosen_for_detail:
        gid = item.get("generated_internal_id")
        detail_url = f"https://api.usaspending.gov/api/v2/awards/{urllib.parse.quote(str(gid), safe='')}/"
        try:
            _, detail_json = http_get_text(detail_url, timeout=20)
            parsed = json.loads(detail_json)
            research_hits = find_key_paths(parsed, ("research", "sbir", "sttr"))
            tx_contract_keys = sorted(
                (parsed.get("latest_transaction_contract_data") or {}).keys()
            )
            details.append(
                {
                    "generated_internal_id": gid,
                    "award_id": item.get("Award ID"),
                    "description": item.get("Description"),
                    "top_level_keys": sorted(parsed.keys()),
                    "latest_transaction_contract_data_keys": tx_contract_keys,
                    "research_or_sbir_key_paths": research_hits,
                }
            )
        except Exception as exc:
            details.append({"generated_internal_id": gid, "error": repr(exc)})

    return {
        "total_hits_keywords_sbir_or_phase3": total_hits_or,
        "total_hits_keywords_phase3_only": total_hits_phase3_only,
        "returned_count": len(hits),
        "first_10_hits": hits[:10],
        "award_details": details,
        "messages": search_resp.get("messages", []),
    }


def probe_usaspending_download() -> dict[str, Any]:
    """Test 3: Submit 1-month download job (2025-01-01..2025-01-31) and inspect CSV schema."""
    download_url = "https://api.usaspending.gov/api/v2/download/awards/"
    payload = {
        "file_format": "csv",
        "filters": {
            "agencies": [{"type": "awarding", "tier": "toptier", "name": "Department of Defense"}],
            "time_period": [
                {
                    "start_date": "2025-01-01",
                    "end_date": "2025-01-31",
                    "date_type": "action_date",
                }
            ],
            "prime_award_types": ["A", "B", "C", "D"],
            "keywords": ["SBIR"],
        },
    }
    _, init_resp = http_post_json(download_url, payload, timeout=30)
    status_url = init_resp.get("status_url")
    file_url = init_resp.get("file_url")
    file_name = init_resp.get("file_name")

    final_status = None
    for _ in range(40):
        _, st_text = http_get_text(status_url, timeout=20)
        st_json = json.loads(st_text)
        final_status = st_json.get("status")
        if final_status == "finished":
            file_url = st_json.get("file_url", file_url)
            break
        if final_status in ("failed", "error"):
            raise RuntimeError(f"Download job failed: {st_json}")
        time.sleep(2)
    else:
        raise TimeoutError(f"Timed out waiting for download job; last status={final_status}")

    _, zip_bytes = http_get_bytes(file_url, timeout=60)
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        zip_members = zf.namelist()
        csv_members = [m for m in zip_members if m.lower().endswith(".csv")]
        if not csv_members:
            raise RuntimeError(f"No CSV found in zip: {zip_members}")
        chosen_member = csv_members[0]
        OUT_PROBE_CSV.parent.mkdir(parents=True, exist_ok=True)
        OUT_PROBE_CSV.write_bytes(zf.read(chosen_member))

    df = pd.read_csv(OUT_PROBE_CSV, dtype=str, keep_default_na=False, low_memory=False)
    patterns = ("research", "sbir", "uei", "duns", "piid", "award_id", "obligat", "description", "type")
    matched_cols = [c for c in df.columns if any(p in c.lower() for p in patterns)]

    research_cols = [c for c in df.columns if "research" in c.lower()]
    research_values: dict[str, dict[str, int]] = {}
    for rc in research_cols:
        non_blank = df[rc].str.strip()
        non_blank = non_blank[non_blank != ""]
        research_values[rc] = {str(k): int(v) for k, v in non_blank.value_counts().items()}

    return {
        "file_name": file_name,
        "zip_members": zip_members,
        "saved_csv": str(OUT_PROBE_CSV).replace("\\", "/"),
        "row_count": len(df),
        "total_columns": len(df.columns),
        "matched_columns": matched_cols,
        "research_columns": research_cols,
        "research_unique_non_null": research_values,
    }


def probe_ota_visibility() -> dict[str, Any]:
    """Test 4: Check OTA (-9-) PIIDs and -C- control across USAspending award type categories."""
    target_piids = [
        ("FA2401-25-9-0013", "OTA (-9-) UMBRA LAB, INC"),
        ("FA8614-23-9-0008", "OTA (-9-) ARCHER AVIATION INC"),
        ("FA8650-19-9-9331", "OTA (-9-) HEDRON SPACE INC."),
        ("FA8684-24-C-B013", "Control (-C-) IDAHO SCIENTIFIC LLC"),
    ]
    # Also test normalized PIIDs without hyphens in case USAspending strips hyphens
    all_search_ids = []
    for piid, _ in target_piids:
        all_search_ids.append(piid)
        no_hyphen = piid.replace("-", "")
        if no_hyphen != piid:
            all_search_ids.append(no_hyphen)

    _, types_json = http_get_text("https://api.usaspending.gov/api/v2/references/award_types/", timeout=15)
    award_types_ref = json.loads(types_json)

    search_url = "https://api.usaspending.gov/api/v2/search/spending_by_award/"
    fields = [
        "Award ID",
        "Recipient Name",
        "Recipient UEI",
        "Award Type",
        "Awarding Agency",
        "Awarding Sub Agency",
        "Award Amount",
        "Start Date",
        "Description",
        "generated_internal_id",
    ]

    category_results: dict[str, Any] = {}
    for category, code_map in award_types_ref.items():
        codes = list(code_map.keys())
        payload = {
            "fields": fields,
            "filters": {
                "award_ids": all_search_ids,
                "award_type_codes": codes,
            },
            "limit": 25,
            "page": 1,
        }
        try:
            _, resp = http_post_json(search_url, payload, timeout=20)
            category_results[category] = {
                "codes_queried": codes,
                "hits": resp.get("results", []),
            }
        except urllib.error.HTTPError as exc:
            category_results[category] = {
                "codes_queried": codes,
                "error": f"HTTP {exc.code}: {exc.read().decode('utf-8', errors='replace')[:300]}",
            }
        except Exception as exc:
            category_results[category] = {"codes_queried": codes, "error": repr(exc)}

    # Also check FPDS ATOM feed for the same 4 PIIDs (both hyphenated and unhyphenated)
    fpds_piid_check: dict[str, Any] = {}
    for piid, label in target_piids:
        no_hyphen = piid.replace("-", "")
        hits_for_piid = {}
        for variant in (piid, no_hyphen):
            url = (
                "https://www.fpds.gov/ezsearch/FEEDS/ATOM"
                f"?s=FPDS&FEEDNAME=PUBLIC&VERSION=1.5.3&q=PIID:{urllib.parse.quote(variant)}"
            )
            try:
                status, xml_text = http_get_text(url, timeout=15)
                root = ET.fromstring(xml_text)
                entries = root.findall(f"{ATOM_NS}entry")
                hits_for_piid[variant] = {"http_status": status, "entry_count": len(entries)}
            except Exception as exc:
                hits_for_piid[variant] = {"error": repr(exc)}
        fpds_piid_check[piid] = {"label": label, "fpds_variants": hits_for_piid}

    return {
        "queried_piids": target_piids,
        "search_ids_sent": all_search_ids,
        "usaspending_by_category": category_results,
        "fpds_atom_piid_check": fpds_piid_check,
    }


def classify_false_positive_note(desc: str) -> str:
    """Flag obvious false-positive indicators in description text."""
    low = (desc or "").lower()
    if "phase iii" in low or "phase 3" in low:
        if "phase ii" in low and "phase iii" in low:
            return "Mentions both Phase II and Phase III — verify actual phase"
        if "phase i " in low and "phase iii" in low:
            return "Mentions both Phase I and Phase III — verify actual phase"
        return "Explicitly mentions Phase III / Phase 3"
    if "phase ii" in low or "phase 2" in low:
        return "Likely false positive (mentions Phase II, not Phase III)"
    if "phase i" in low or "phase 1" in low:
        return "Likely false positive (mentions Phase I, not Phase III)"
    if "sbir" in low or "sttr" in low:
        return "Mentions SBIR/STTR without explicit Phase III (matched via OR keyword 'SBIR')"
    return "No explicit Phase III text in description"


def build_markdown(
    fpds_res: dict[str, Any],
    search_res: dict[str, Any],
    dl_res: dict[str, Any],
    ota_res: dict[str, Any],
) -> str:
    lines: list[str] = []
    lines.append("# Phase III Data Source & Schema Verification Probe (Task 3A)")
    lines.append("")
    lines.append("Run date: `2026-12-12`")
    lines.append("")

    # Section 1: FPDS
    lines.append("## 1. FPDS Public ATOM Feed Reachability & XML Schema")
    lines.append("")
    for code in ("SR3", "ST3"):
        r = fpds_res[code]
        lines.append(f"### Query: `RESEARCH:{code}`")
        lines.append(f"- **URL:** `{r['url']}`")
        if r.get("success"):
            lines.append(f"- **HTTP Status:** `{r['http_status']}` (Reachable, succeeded)")
            lines.append(f"- **Entries on page 1:** {r['entries_on_page']}")
            lines.append(f"- **Reported pagination / total records:** {r['approx_total_records']}")
            lines.append("")
            lines.append("| Semantic Field | Observed XML Tag Path | Sample Attributes / Text (Entry 1) |")
            lines.append("|---|---|---|")
            for tag_path, info in sorted(r["tag_samples"].items()):
                attr_str = json.dumps(info["attrib"]) if info["attrib"] else ""
                txt_str = info["text"].replace("|", "\\|").replace("\n", " ")
                lines.append(f"| — | `{tag_path}` | `{txt_str}` {attr_str} |")
            lines.append("")
        else:
            lines.append(f"- **Error:** `{r.get('error')}`")
            lines.append("")

    # Section 2: USAspending search + detail
    lines.append("## 2. USAspending Search API & Award Detail Endpoint")
    lines.append("")
    lines.append(
        "- **Query scope:** `Department of Defense` awarding toptier agency, FY2018–FY2026 (`2017-10-01` to `2026-12-31`), `award_type_codes: [\"A\", \"B\", \"C\", \"D\"]`."
    )
    lines.append(
        f"- **Total contract hits for `keywords: [\"SBIR\", \"Phase III\"]`:** **{search_res['total_hits_keywords_sbir_or_phase3']:,}** "
        "(Note: USAspending treats `keywords` array as logical **OR**, matching any award with `SBIR` OR `Phase III`.)"
    )
    lines.append(
        f"- **Total contract hits for `keywords: [\"Phase III\"]` only:** **{search_res['total_hits_keywords_phase3_only']:,}**"
    )
    lines.append("")
    lines.append("### First 10 Hits (`keywords: [\"SBIR\", \"Phase III\"]`) & False-Positive Inspection")
    lines.append("")
    lines.append("| # | Award ID | Recipient Name | UEI | Amount | Description | Screening Note |")
    lines.append("|---:|---|---|---|---:|---|---|")
    for idx, h in enumerate(search_res["first_10_hits"], start=1):
        desc = (h.get("Description") or "").replace("|", "\\|").replace("\n", " ")
        note = classify_false_positive_note(desc)
        amt = h.get("Award Amount")
        amt_str = f"${amt:,.2f}" if isinstance(amt, (int, float)) else str(amt)
        lines.append(
            f"| {idx} | `{h.get('Award ID')}` | {h.get('Recipient Name')} | `{h.get('Recipient UEI')}` | {amt_str} | {desc[:180]} | {note} |"
        )
    lines.append("")

    lines.append("### Award Detail Endpoint (`/api/v2/awards/{generated_internal_id}/`) Inspection (3 Hits)")
    lines.append("")
    for d in search_res["award_details"]:
        lines.append(f"#### `{d.get('generated_internal_id')}` (`{d.get('award_id')}`)")
        if "error" in d:
            lines.append(f"- **Error:** `{d['error']}`")
            continue
        lines.append(f"- **Description:** {d.get('description')}")
        lines.append(f"- **Top-level JSON keys:** `{', '.join(d['top_level_keys'])}`")
        lines.append(
            f"- **`latest_transaction_contract_data` keys:** `{', '.join(d['latest_transaction_contract_data_keys'])}`"
        )
        if d["research_or_sbir_key_paths"]:
            lines.append("- **Keys/values matching `research`, `sbir`, `sttr`, or `phase`:**")
            for kpath, val in d["research_or_sbir_key_paths"]:
                lines.append(f"  - `{kpath}` = `{repr(val)[:160]}`")
        else:
            lines.append("- **Keys/values matching `research`/`sbir`/`sttr`:** None found.")
        lines.append("")

    # Section 3: Download API
    lines.append("## 3. USAspending Download API Schema Check (1-Month Micro-Sample)")
    lines.append("")
    lines.append(
        "- **Job filter:** `2025-01-01` to `2025-01-31` (`action_date`), `Department of Defense`, `prime_award_types: [\"A\", \"B\", \"C\", \"D\"]`, `keywords: [\"SBIR\"]`."
    )
    lines.append(f"- **Cached CSV:** `{dl_res['saved_csv']}`")
    lines.append(f"- **Zip members:** `{', '.join(dl_res['zip_members'])}`")
    lines.append(f"- **Row count:** {dl_res['row_count']:,} rows | **Total columns:** {dl_res['total_columns']}")
    lines.append("")
    lines.append("### Columns Matching `research | sbir | uei | duns | piid | award_id | obligat | description | type`")
    lines.append("")
    for col in dl_res["matched_columns"]:
        lines.append(f"- `{col}`")
    lines.append("")
    lines.append("### Unique Non-Null Values in Research Column(s)")
    lines.append("")
    if dl_res["research_unique_non_null"]:
        for rc, val_counts in dl_res["research_unique_non_null"].items():
            lines.append(f"- **`{rc}`:**")
            for val, cnt in val_counts.items():
                lines.append(f"  - `{val}`: {cnt:,} rows")
    else:
        lines.append("- None observed (or no research columns present).")
    lines.append("")

    # Section 4: OTA visibility
    lines.append("## 4. OTA (`-9-`) Visibility Check vs. `-C-` Control")
    lines.append("")
    lines.append(f"- **Search IDs sent (with & without hyphens):** `{', '.join(ota_res['search_ids_sent'])}`")
    lines.append("")
    lines.append("### USAspending `/api/v2/search/spending_by_award/` Results Across All Award Categories")
    lines.append("")
    lines.append("| Category | Award Type Codes Queried | Hits Returned | Matched Award IDs / Notes |")
    lines.append("|---|---|---:|---|")
    for cat, info in ota_res["usaspending_by_category"].items():
        codes_str = ", ".join(info["codes_queried"])
        if "error" in info:
            lines.append(f"| `{cat}` | `{codes_str}` | Error | `{info['error']}` |")
        else:
            hits = info["hits"]
            hit_summary = "; ".join(
                f"`{h.get('Award ID')}` ({h.get('Award Type')}, {h.get('Recipient Name')}, ${h.get('Award Amount') or 0:,.2f})"
                for h in hits
            ) or "0 hits"
            lines.append(f"| `{cat}` | `{codes_str}` | {len(hits)} | {hit_summary} |")
    lines.append("")

    lines.append("### Supplementary: FPDS Public ATOM Feed `PIID:` Check for the Same 4 Awards")
    lines.append("")
    lines.append("| SBIR.gov Contract PIID | Description | Hyphenated `PIID:` Entries | Unhyphenated `PIID:` Entries |")
    lines.append("|---|---|---:|---:|")
    for piid, info in ota_res["fpds_atom_piid_check"].items():
        v = info["fpds_variants"]
        no_h = piid.replace("-", "")
        h_cnt = v.get(piid, {}).get("entry_count", v.get(piid, {}).get("error"))
        nh_cnt = v.get(no_h, {}).get("entry_count", v.get(no_h, {}).get("error"))
        lines.append(f"| `{piid}` | {info['label']} | {h_cnt} | {nh_cnt} |")
    lines.append("")

    return "\n".join(lines)


def main() -> None:
    print("[1/4] Probing FPDS Public ATOM feed (SR3 & ST3)...")
    fpds_res = probe_fpds_atom()

    print("[2/4] Probing USAspending search + award detail endpoints...")
    search_res = probe_usaspending_search_and_details()

    print("[3/4] Submitting & downloading 1-month USAspending micro-sample...")
    dl_res = probe_usaspending_download()

    print("[4/4] Probing OTA (-9-) vs -C- visibility across USAspending & FPDS...")
    ota_res = probe_ota_visibility()

    md = build_markdown(fpds_res, search_res, dl_res, ota_res)
    OUT_PROBE_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_PROBE_MD.write_text(md, encoding="utf-8")
    print("\nProbe complete. Report saved to:", OUT_PROBE_MD)
    print(md)


if __name__ == "__main__":
    main()
