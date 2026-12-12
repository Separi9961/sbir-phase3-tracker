import React, { useMemo, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { KpiCard } from '../components/KpiCard';
import { ScopeBanner } from '../components/ScopeBanner';
import { formatCompactUsd, formatInt, formatPct } from '../lib/format';
import type { InteragencyCrossoverData, MethodologyAuditData } from '../types/analytics';

interface InteragencyViewProps {
  data: InteragencyCrossoverData;
  audit: MethodologyAuditData;
}

export const InteragencyView: React.FC<InteragencyViewProps> = ({ data, audit }) => {
  const [branchFilter, setBranchFilter] = useState<string>('ALL');

  const dodSeg = data.dod_vs_interagency_summary.find((s) => s.segment.includes('DoD'));
  const civSeg = data.dod_vs_interagency_summary.find((s) => s.segment.includes('Interagency'));

  const topCivChart = useMemo(
    () =>
      data.all_canonical_agencies
        .filter((a) => !a.is_dod)
        .sort((a, b) => b.net_federal_obligations - a.net_federal_obligations)
        .slice(0, 8)
        .map((a) => ({
          agency: a.canonical_agency
            .replace('National Aeronautics and Space Administration (NASA)', 'NASA')
            .replace('General Services Administration (GSA)', 'GSA')
            .replace('Department of Homeland Security (DHS)', 'DHS')
            .replace('National Archives and Records Administration (NARA)', 'NARA')
            .replace('Department of Veterans Affairs', 'VA')
            .replace('Department of the Treasury', 'Treasury')
            .replace('Department of Education', 'Education')
            .replace('Department of Commerce', 'Commerce'),
          obligations_billions: Number((a.net_federal_obligations / 1_000_000_000).toFixed(3)),
          contract_count: a.contract_count,
        })),
    [data.all_canonical_agencies]
  );

  const uniqueBranches = useMemo(
    () => Array.from(new Set(data.branch_to_civilian_matrix.map((r) => r.originating_dod_branch))).sort(),
    [data.branch_to_civilian_matrix]
  );

  const filteredMatrix = useMemo(
    () =>
      branchFilter === 'ALL'
        ? data.branch_to_civilian_matrix
        : data.branch_to_civilian_matrix.filter((r) => r.originating_dod_branch === branchFilter),
    [data.branch_to_civilian_matrix, branchFilter]
  );

  return (
    <section aria-labelledby="interagency-heading">
      <ScopeBanner
        activeScope="full"
        kpis={audit.kpis}
        viewNote="Includes all 5,799 matched Phase III contracts/orders across 19 canonical federal agencies."
      />

      <div className="mb-4">
        <h2 id="interagency-heading" className="text-lg font-bold text-slate-900">
          DoD vs. Interagency Phase III Crossover
        </h2>
        <p className="text-sm text-slate-700">
          Tracks how DoD SBIR/STTR firms transition into Phase III awards across both DoD and civilian federal agencies.
        </p>
      </div>

      <div className="mb-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <KpiCard
          label="DoD / DoW Phase III Share"
          value={formatCompactUsd(dodSeg?.net_federal_obligations)}
          sublabel={`${formatInt(dodSeg?.contract_count)} contracts (${formatPct(dodSeg?.share_of_contracts_pct)}) · ${formatInt(dodSeg?.unique_firms)} firms`}
          accent="navy"
        />
        <KpiCard
          label="Non-DoD Interagency Crossover"
          value={formatCompactUsd(civSeg?.net_federal_obligations)}
          sublabel={`${formatInt(civSeg?.contract_count)} contracts (${formatPct(civSeg?.share_of_contracts_pct)}) · ${formatInt(civSeg?.unique_firms)} firms`}
          accent="teal"
        />
        <KpiCard
          label="Interagency Share of Dollars"
          value={formatPct(civSeg?.share_of_obligations_pct)}
          sublabel="Civilian share of $21.68B total Net Federal Obligations"
          accent="blue"
        />
        <KpiCard
          label="Receiving Federal Agencies"
          value={formatInt(data.all_canonical_agencies.length)}
          sublabel="Canonicalized via CGAC / FPDS department codes (zero split duplicates)"
          accent="amber"
        />
      </div>

      <div
        className="mb-6 rounded-lg border-l-4 border-l-amber-700 border border-amber-300 bg-amber-50 p-4 text-xs text-slate-900"
        role="note"
      >
        <strong className="font-bold">Analytical Caveat — Assisted Acquisitions (GSA / FEDSIM):</strong>{' '}
        GSA ($4.80B across 448 contracts / 86 firms) reflects the <em>awarding / contracting agency</em> in FPDS and USAspending. In federal procurement, GSA vehicles—especially FEDSIM—frequently execute DoD-funded Assisted Acquisitions on behalf of military commands rather than purely civilian demand.
      </div>

      <div className="mb-6 rounded-lg border border-slate-300 bg-white p-5 shadow-sm">
        <h3 className="mb-1 text-base font-bold text-slate-900">
          Top Civilian Receiving Agencies by Net Federal Obligations ($B)
        </h3>
        <p className="mb-4 text-xs text-slate-700">
          Canonicalized across FPDS and USAspending agency codes.
        </p>
        <div className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={topCivChart} layout="vertical" margin={{ top: 5, right: 25, left: 10, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#cbd5e1" />
              <XAxis type="number" tickFormatter={(v) => `$${v}B`} tick={{ fill: '#334155', fontSize: 12 }} />
              <YAxis type="category" dataKey="agency" width={100} tick={{ fill: '#0f172a', fontSize: 12 }} />
              <Tooltip formatter={(value: number) => [`$${value.toFixed(3)}B`, 'Net Federal Obligations']} />
              <Bar dataKey="obligations_billions" name="Net Federal Obligations ($B)" fill="#0f766e" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="rounded-lg border border-slate-300 bg-white shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 px-4 py-3">
          <h3 className="text-sm font-bold text-slate-900">
            Originating DoD Branch -&gt; Receiving Civilian Agency Crossover Matrix
          </h3>
          <label className="flex items-center gap-2 text-xs font-medium text-slate-700">
            <span>Originating Branch:</span>
            <select
              value={branchFilter}
              onChange={(e) => setBranchFilter(e.target.value)}
              className="rounded border border-slate-300 bg-white px-2.5 py-1 text-xs text-slate-900"
            >
              <option value="ALL">All DoD Branches</option>
              {uniqueBranches.map((br) => (
                <option key={br} value={br}>
                  {br}
                </option>
              ))}
            </select>
          </label>
        </div>

        <div className="max-h-96 overflow-auto">
          <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
            <thead className="sticky top-0 bg-slate-100 text-slate-800">
              <tr>
                <th className="px-4 py-2.5 font-semibold">Originating DoD Branch</th>
                <th className="px-4 py-2.5 font-semibold">Receiving Civilian Agency</th>
                <th className="px-4 py-2.5 text-right font-semibold">Contracts</th>
                <th className="px-4 py-2.5 text-right font-semibold">Unique Firms</th>
                <th className="px-4 py-2.5 text-right font-semibold">Net Federal Obligations</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 bg-white">
              {filteredMatrix.map((row) => (
                <tr
                  key={`${row.originating_dod_branch}::${row.receiving_agency}`}
                  className="hover:bg-slate-50"
                >
                  <td className="px-4 py-2.5 font-semibold text-slate-900">{row.originating_dod_branch}</td>
                  <td className="px-4 py-2.5 text-slate-800">{row.receiving_agency}</td>
                  <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(row.contract_count)}</td>
                  <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(row.unique_firms)}</td>
                  <td className="px-4 py-2.5 text-right font-semibold text-slate-900 tabular-nums">
                    {formatCompactUsd(row.net_federal_obligations)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </section>
  );
};
