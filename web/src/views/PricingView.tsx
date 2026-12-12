import React from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Legend,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { ScopeBanner } from '../components/ScopeBanner';
import { formatCompactUsd, formatInt, formatPct } from '../lib/format';
import type { MethodologyAuditData, PricingTypesData } from '../types/analytics';

interface PricingViewProps {
  data: PricingTypesData;
  audit: MethodologyAuditData;
}

export const PricingView: React.FC<PricingViewProps> = ({ data, audit }) => {
  const chartData = data.by_pricing_family
    .filter((r) => r.contract_count > 0)
    .map((r) => ({
      family: r.pricing_family,
      share_of_contracts_pct: r.share_of_contracts_pct,
      share_of_obligations_pct: r.share_of_obligations_pct,
    }));

  return (
    <section aria-labelledby="pricing-heading">
      <ScopeBanner
        activeScope="full"
        kpis={audit.kpis}
        viewNote="Covers all 5,799 matched Phase III contracts/orders (94.17% pricing-type reporting coverage)."
      />

      <div className="mb-4">
        <h2 id="pricing-heading" className="text-lg font-bold text-slate-900">
          Contract Pricing Structure &amp; DCAA Readiness
        </h2>
        <p className="text-sm text-slate-700">
          While Firm-Fixed-Price accounts for nearly two-thirds of Phase III contract actions, Cost-Plus awards represent over 41% of Net Federal Obligations.
        </p>
      </div>

      <div className="mb-6 rounded-lg border border-slate-300 bg-white p-5 shadow-sm">
        <h3 className="mb-1 text-base font-bold text-slate-900">
          Share of Contracts vs. Share of Net Federal Obligations by Pricing Family (%)
        </h3>
        <p className="mb-4 text-xs text-slate-700">
          Cost-Plus Phase III production awards require DCAA-compliant accounting systems, creating a scaling gate for small businesses transitioning out of FFP Phase I/II contracts.
        </p>
        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={chartData} margin={{ top: 10, right: 20, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#cbd5e1" />
              <XAxis dataKey="family" tick={{ fill: '#334155', fontSize: 12 }} />
              <YAxis tickFormatter={(v) => `${v}%`} domain={[0, 80]} tick={{ fill: '#334155', fontSize: 12 }} />
              <Tooltip formatter={(value: number, name: string) => [`${value.toFixed(2)}%`, name]} />
              <Legend wrapperStyle={{ fontSize: '12px' }} />
              <Bar dataKey="share_of_contracts_pct" name="Share of Contracts (%)" fill="#1e40af" radius={[4, 4, 0, 0]} />
              <Bar dataKey="share_of_obligations_pct" name="Share of Net Obligations (%)" fill="#0f766e" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="mb-6 overflow-x-auto rounded-lg border border-slate-300 bg-white shadow-sm">
        <div className="border-b border-slate-200 px-4 py-3">
          <h3 className="text-sm font-bold text-slate-900">Contract Pricing Family Breakdown</h3>
        </div>
        <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
          <thead className="bg-slate-100 text-slate-800">
            <tr>
              <th className="px-4 py-2.5 font-semibold">Pricing Family</th>
              <th className="px-4 py-2.5 text-right font-semibold">Contracts</th>
              <th className="px-4 py-2.5 text-right font-semibold">Share of Contracts</th>
              <th className="px-4 py-2.5 text-right font-semibold">Net Federal Obligations</th>
              <th className="px-4 py-2.5 text-right font-semibold">Share of Obligations</th>
              <th className="px-4 py-2.5 font-semibold">Observed FPDS Pricing Codes</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 bg-white">
            {data.by_pricing_family.map((row) => (
              <tr key={row.pricing_family} className="hover:bg-slate-50">
                <td className="px-4 py-2.5 font-semibold text-slate-900">{row.pricing_family}</td>
                <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(row.contract_count)}</td>
                <td className="px-4 py-2.5 text-right tabular-nums">{formatPct(row.share_of_contracts_pct)}</td>
                <td className="px-4 py-2.5 text-right font-semibold text-slate-900 tabular-nums">
                  {formatCompactUsd(row.net_federal_obligations)}
                </td>
                <td className="px-4 py-2.5 text-right tabular-nums">{formatPct(row.share_of_obligations_pct)}</td>
                <td className="px-4 py-2.5 text-slate-600">
                  {Object.entries(row.detail_breakdown)
                    .map(([k, v]) => `${k} (${formatInt(v)})`)
                    .join(', ') || '—'}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="overflow-x-auto rounded-lg border border-slate-300 bg-white shadow-sm">
        <div className="border-b border-slate-200 px-4 py-3">
          <h3 className="text-sm font-bold text-slate-900">Source Track Pricing Coverage Audit</h3>
        </div>
        <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
          <thead className="bg-slate-100 text-slate-800">
            <tr>
              <th className="px-4 py-2.5 font-semibold">Source Track</th>
              <th className="px-4 py-2.5 text-right font-semibold">Total Contracts</th>
              <th className="px-4 py-2.5 text-right font-semibold">Pricing Reported</th>
              <th className="px-4 py-2.5 text-right font-semibold">Missing / Unreported</th>
              <th className="px-4 py-2.5 text-right font-semibold">Coverage Rate</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 bg-white">
            {data.coverage_by_track.map((row) => (
              <tr key={row.source_track} className="hover:bg-slate-50">
                <td className="px-4 py-2.5 font-semibold text-slate-900">{row.source_track}</td>
                <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(row.total_contracts)}</td>
                <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(row.pricing_reported_count)}</td>
                <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(row.pricing_missing_count)}</td>
                <td className="px-4 py-2.5 text-right font-semibold text-blue-900 tabular-nums">
                  {formatPct(row.coverage_rate_pct)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
};
