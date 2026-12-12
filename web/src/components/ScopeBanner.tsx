import React from 'react';
import { formatCompactUsd, formatInt } from '../lib/format';
import type { MethodologyAuditData } from '../types/analytics';

interface ScopeBannerProps {
  activeScope: 'phase2' | 'full';
  kpis: MethodologyAuditData['kpis'];
  viewNote?: string;
}

export const ScopeBanner: React.FC<ScopeBannerProps> = ({ activeScope, kpis, viewNote }) => {
  const p2Firms = formatInt(kpis.phase2_firms_converted_to_phase3_contracts);
  const p2Usd = formatCompactUsd(kpis.phase2_converted_net_obligations);
  const fullFirms = formatInt(kpis.full_matched_cohort_firms);
  const fullUsd = formatCompactUsd(kpis.net_federal_obligations_contracts_orders);
  const idvUsd = formatCompactUsd(kpis.net_federal_obligations_idvs_separated);

  return (
    <div
      className="mb-6 flex flex-wrap items-center justify-between gap-3 rounded-lg border border-slate-300 bg-white px-4 py-3 text-xs shadow-sm"
      role="region"
      aria-label="Cohort Scope Reference"
    >
      <div className="flex flex-wrap items-center gap-2">
        <span className="font-semibold uppercase tracking-wide text-slate-700">Scope:</span>
        <span
          className={`inline-flex items-center rounded-md border px-2.5 py-1 font-medium tabular-nums ${
            activeScope === 'phase2'
              ? 'border-blue-800 bg-blue-50 text-blue-900'
              : 'border-slate-300 bg-slate-100 text-slate-700'
          }`}
        >
          Phase II Cohort: {p2Firms} firms / {p2Usd}
        </span>
        <span
          className={`inline-flex items-center rounded-md border px-2.5 py-1 font-medium tabular-nums ${
            activeScope === 'full'
              ? 'border-blue-800 bg-blue-50 text-blue-900'
              : 'border-slate-300 bg-slate-100 text-slate-700'
          }`}
        >
          Full Matched Cohort: {fullFirms} firms / {fullUsd}
        </span>
        <span className="inline-flex items-center rounded-md border border-slate-300 bg-slate-50 px-2.5 py-1 font-medium text-slate-700 tabular-nums">
          IDVs Separated: {formatInt(kpis.matched_phase3_idvs_separated)} vehicles / {idvUsd}
        </span>
      </div>
      {viewNote ? <p className="text-slate-600">{viewNote}</p> : null}
    </div>
  );
};
