import React from 'react';
import { KpiCard } from '../components/KpiCard';
import { ScopeBanner } from '../components/ScopeBanner';
import { formatCompactUsd, formatExactUsd, formatInt, formatPct } from '../lib/format';
import type { MethodologyAuditData } from '../types/analytics';

interface MethodologyViewProps {
  data: MethodologyAuditData;
}

export const MethodologyView: React.FC<MethodologyViewProps> = ({ data }) => {
  const neg = data.negative_obligations_audit;
  const carry = data.pre2018_carryover_audit;

  return (
    <section aria-labelledby="methodology-heading">
      <ScopeBanner
        activeScope="full"
        kpis={data.kpis}
        viewNote="Complete zero-dropped-row accounting, confidence tiers, negative modification preservation, and public OTA blind spot audit."
      />

      <div className="mb-4">
        <h2 id="methodology-heading" className="text-lg font-bold text-slate-900">
          Methodology, Data Integrity &amp; Public Data Blind Spots
        </h2>
        <p className="text-sm text-slate-700">
          Full audit trail from raw SBIR.gov, USAspending, and FPDS ATOM sources through entity resolution and Phase III classification.
        </p>
      </div>

      {/* Prominent Blind Spot Box */}
      <div
        className="mb-6 rounded-lg border-2 border-amber-700 bg-amber-50 p-5 shadow-sm"
        role="region"
        aria-label="Public Data Blind Spot: 0 Observed OTA Phase III Awards"
      >
        <div className="flex flex-wrap items-center justify-between gap-2">
          <h3 className="text-base font-bold text-amber-950">
            Public Data Blind Spot: {formatInt(data.ota_visibility.matched_phase3_ota_count)} Observed OTA Phase III Awards
          </h3>
          <span className="rounded border border-amber-700 bg-white px-2.5 py-0.5 text-xs font-bold text-amber-900 tabular-nums">
            {formatInt(data.ota_visibility.top10_phase2_awards_ota_count)} / 10 Top Phase II Awards Use -9- OTAs
          </span>
        </div>
        <p className="mt-2 text-sm text-slate-900">
          While <strong>{formatInt(data.ota_visibility.top10_phase2_awards_ota_count)} of the 10 largest DoD Phase II awards</strong> in 2018–2026 were executed as Other Transaction Agreements (<code className="rounded bg-amber-100 px-1 font-mono">-9-</code> PIIDs up to $60.00M), our Phase III pipeline matched <strong>0 OTA Phase III awards</strong>.
        </p>
        <p className="mt-1.5 text-xs text-slate-800">
          <strong>Root Cause Verified on Live Feeds:</strong> {data.ota_visibility.explanation} Consequently, any DoD Phase III production or prototype follow-on executed via an OTA is structurally invisible in USAspending and in FPDS <code className="font-mono">RESEARCH:SR3/ST3</code> queries—making our $21.68B Phase III total a <strong>lower bound</strong> for non-OTA FAR procurement.
        </p>
      </div>

      {/* Pipeline Funnel */}
      <div className="mb-6 overflow-x-auto rounded-lg border border-slate-300 bg-white shadow-sm">
        <div className="border-b border-slate-200 px-4 py-3">
          <h3 className="text-sm font-bold text-slate-900">
            Zero-Dropped-Row Pipeline Accounting Funnel
          </h3>
        </div>
        <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
          <thead className="bg-slate-100 text-slate-800">
            <tr>
              <th className="px-4 py-2.5 font-semibold">Pipeline Stage</th>
              <th className="px-4 py-2.5 text-right font-semibold">Record / Entity Count</th>
              <th className="px-4 py-2.5 font-semibold">Accounting Notes</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 bg-white">
            {data.pipeline_funnel.map((step) => (
              <tr key={step.stage} className="hover:bg-slate-50">
                <td className="px-4 py-2.5 font-semibold text-slate-900">{step.stage}</td>
                <td className="px-4 py-2.5 text-right font-mono font-semibold text-blue-900 tabular-nums">
                  {formatInt(step.count)}
                </td>
                <td className="px-4 py-2.5 text-slate-700">{step.note}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Confidence Tiers */}
      <div className="mb-6 overflow-x-auto rounded-lg border border-slate-300 bg-white shadow-sm">
        <div className="border-b border-slate-200 px-4 py-3">
          <h3 className="text-sm font-bold text-slate-900">
            Phase III Confidence Tier Breakdown &amp; Spot-Check Verification
          </h3>
        </div>
        <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
          <thead className="bg-slate-100 text-slate-800">
            <tr>
              <th className="px-4 py-2.5 font-semibold">Confidence Tier</th>
              <th className="px-4 py-2.5 text-right font-semibold">All Matched (incl. IDVs)</th>
              <th className="px-4 py-2.5 text-right font-semibold">Share (All Matched)</th>
              <th className="px-4 py-2.5 text-right font-semibold">Contracts / Orders Only</th>
              <th className="px-4 py-2.5 text-right font-semibold">Net Federal Obligations</th>
              <th className="px-4 py-2.5 text-right font-semibold">Multi-Phase Desc Flagged</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 bg-white">
            {data.confidence_tiers.map((t) => (
              <tr key={t.confidence_tier} className="hover:bg-slate-50">
                <td className="px-4 py-2.5 font-mono font-semibold text-slate-900">{t.confidence_tier}</td>
                <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(t.all_matched_records_incl_idvs)}</td>
                <td className="px-4 py-2.5 text-right font-semibold tabular-nums">
                  {formatPct(t.share_of_all_matched_pct)}
                </td>
                <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(t.contracts_orders_only)}</td>
                <td className="px-4 py-2.5 text-right font-semibold text-slate-900 tabular-nums">
                  {formatCompactUsd(t.net_federal_obligations)}
                </td>
                <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(t.ambiguous_multi_phase_desc_count)}</td>
              </tr>
            ))}
          </tbody>
        </table>

        <div className="border-t border-slate-200 bg-slate-50 p-4">
          <h4 className="text-xs font-bold uppercase tracking-wide text-slate-800">
            100% Manual Spot-Check of All 3 Multi-Phase Flagged Rows Inside `description-matched`
          </h4>
          <div className="mt-2 space-y-2">
            {data.ambiguous_description_matched_samples.map((s) => (
              <div key={s.piid} className="rounded border border-slate-200 bg-white p-2.5 text-xs">
                <div className="flex flex-wrap items-center justify-between gap-2 font-semibold text-slate-900">
                  <span>
                    <code className="font-mono text-blue-900">{s.piid}</code> · {s.canonical_agency}
                  </span>
                  <span className="tabular-nums">
                    {formatExactUsd(s.net_federal_obligations)} · {s.earliest_action_date}
                  </span>
                </div>
                <p className="mt-1 text-slate-700">{s.description}</p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Negative Obligations, IDV Separation & Secondary Parent UEI Audit */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <KpiCard
          label="Negative Mod Transactions"
          value={formatInt(neg.total_negative_mod_transactions)}
          sublabel={`Across ${formatInt(neg.contracts_with_any_negative_mod)} matched contracts (preserved)`}
          accent="navy"
        />
        <KpiCard
          label="Net-Negative Closeout Contracts"
          value={formatInt(neg.net_negative_count)}
          sublabel={`${formatExactUsd(neg.net_negative_obligations)} deducted from ${formatCompactUsd(neg.net_positive_obligations)} positive`}
          accent="amber"
        />
        <KpiCard
          label="IDV Base Vehicles Separated"
          value={formatInt(data.idv_separation.matched_idv_count)}
          sublabel={`${formatCompactUsd(data.idv_separation.idv_net_obligations)} across ${formatInt(data.idv_separation.nonzero_idv_count)} non-zero IDVs`}
          accent="blue"
        />
        <KpiCard
          label="Parent-UEI Secondary Audit"
          value={formatInt(data.secondary_parent_uei_matches_excluded)}
          sublabel={`M&A/subsidiary hits excluded from primary; ${formatInt(carry.matched_phase2_firms_with_pre2018_dod_p2)} pre-2018 P2 carryovers`}
          accent="teal"
        />
      </div>
    </section>
  );
};
