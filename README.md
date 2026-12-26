# DoW / DoD SBIR & STTR Phase III Commercialization Tracker

An unclassified, open-source defense industrial base (DIB) analytics pipeline and static executive dashboard measuring how Department of War / Department of Defense (DoW/DoD) SBIR and STTR Phase II prototypes transition into federal Phase III production contracts—modeled directly against the **April 2026 SBIR/STTR Reauthorization (P.L. 119-83)**.

🔗 **Live Dashboard:** `https://palmetto-civic-translator.vercel.app/`  
📄 **Policy Brief:** [`docs/executive_policy_brief.md`](./docs/executive_policy_brief.md)  
🛡️ **Governance & Audit Trail:** [`AGENTS.md`](./AGENTS.md) · [`docs/profile.md`](./docs/profile.md) · [`docs/entity_audit.md`](./docs/entity_audit.md) · [`docs/phase3_match_audit.md`](./docs/phase3_match_audit.md) · [`docs/analytics_summary.md`](./docs/analytics_summary.md)

---

## Key Empirical Findings (2018–2026 Locked Cohort)

Across **5,624 unique DoD SBIR/STTR entities** (`3,559` Phase II firms; `2,065` Phase I-only firms; `26,203` DoD awards, **100.00% UEI coverage** on all `11,030` Phase II awards):

| Metric | Verified Result | Analytical Context |
| :--- | ---: | :--- |
| **Mature Cohort Conversion (2018–2021)** | **36.01%** | `753 / 2,091` Phase II firms reached Phase III (`27.42%` across all 2018–2026 cohorts including right-censored 2024–2025 awards) |
| **Clean Median Conversion Lag** | **23.7 months** | IQR `11.9–39.9 mo` (`n = 438` firms with no pre-2018 Phase II carryover); `12.4 mo` from most-recent prior Phase II |
| **Net Federal Obligations (Contracts/Orders)** | **$21.68B** | `5,799` contracts/orders across `1,123` matched firms (`$20.42B` across `976` Phase II firms); `1,544` negative de-obligation mods preserved |
| **IDV Base Vehicles (Separated)** | **$66.43M** | `521` FPDS `<IDV>` headers tracked strictly apart from child orders to prevent double-counting |
| **Interagency Crossover (`15 U.S.C. § 638(r)(4)`)** | **23.00%** | `1,334` contracts / `$7.00B` awarded outside DoD—led by GSA (`$4.80B`, reflecting DoD-funded Assisted Acquisitions / FEDSIM), DHS (`$1.28B`), and NASA (`$664.9M`) |
| **Cost-Plus vs. FFP Scale** | **41.71% of $** | Cost-Plus makes up `27.06%` of contracts yet `41.71%` (`$9.04B`) of dollars vs. Firm-Fixed-Price at `65.06%` of contracts / `44.43%` (`$9.63B`) |
| **P.L. 119-83 Sec. 4 Concentration** | **0.57% -> 16.96%** | Just `32` firms (`11+` peak annual Phase I/D2P2 wins) captured `16.96%` of awards (`3,004`) yet generated `6.42%` (`$1.39B`) of Phase III dollars |
| **P.L. 119-83 Sec. 3 Addressable Pool** | **770 firms** | Firms holding `>= 2` DoD Phase II awards (`2021–2025`) with `$0` observed Phase III obligations (led by Air Force `434`; CA `164`, VA `66`, TX `55`) |
| **Public-Data Blind Spot: OTA Phase IIIs** | **0 observed** | Despite `8 / 10` largest Phase II awards (`$30M–$60M`) being `-9-` OTAs, public FPDS/USAspending records show `0` Phase III OTAs (`$0.00`) |

---

## Data Pipeline & Verification Architecture

Public SBIR.gov bulk files stop at Phase II, and USAspending's standard Search/Award Detail JSON APIs omit FPDS Research Type codes (`SR3`/`ST3`). To resolve both gaps without relying on noisy keyword scraping alone, this project implements a **two-track, zero-silent-drop ingestion architecture**:

```text
SBIR.gov Bulk CSV (219,784 rows, 2026-12-12)
  └── Filter DoW/DoD 2018–2026 (26,203 awards | 5,624 UEIs | 100% Phase II UEI coverage)
        ├── Track A: USAspending Download API (All Agencies, "Phase III")
        │     └── 2,790 raw -> 50 explicit Phase I/II excluded -> 661 non-SBIR excluded -> 2,079 retained
        └── Track B: FPDS Public ATOM Feed (2018–2026, <award> + <IDV> parser)
              ├── Full national ST3 pull (3,922 txns)
              └── Cohort-scoped SR3 pull across 5,624 UEIs via 141 parenthesized OR-batches (26,357 txns)
                    └── Deduplicated on composite key (agency_id, piid, parent_piid_or_NONE) -> 6,557 awards
                          └── Merged Pool (7,094 awards; Track B surfaced 5,015 missed by USAspending search)
                                └── Primary UEI Match -> 6,320 records (5,799 contracts/orders + 521 IDVs)
                                      └── Static Aggregate JSONs (/data/analytics/*.json) -> Vite/React Dashboard
