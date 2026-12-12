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
import { ScopeBanner } from '../components/ScopeBanner';
import { cleanOfficeName, formatCompactUsd, formatInt, formatMonths, formatPct } from '../lib/format';
import type { BranchAndOfficesData, BranchRow, MethodologyAuditData } from '../types/analytics';

interface BranchOfficesViewProps {
  data: BranchAndOfficesData;
  audit: MethodologyAuditData;
}

type SortKey =
  | 'phase2_firms'
  | 'conversion_rate_pct'
  | 'phase3_contract_count'
  | 'net_federal_obligations'
  | 'median_clean_lag_months';

export const BranchOfficesView: React.FC<BranchOfficesViewProps> = ({ data, audit }) => {
  const [sortKey, setSortKey] = useState<SortKey>('net_federal_obligations');
  const [sortAsc, setSortAsc] = useState(false);
  const [officeMetric, setOfficeMetric] = useState<'count' | 'obligations'>('count');

  const sortedBranches = useMemo(() => {
    const copy = [...data.by_originating_branch];
    copy.sort((a: BranchRow, b: BranchRow) => {
      const av = a[sortKey] ?? -1;
      const bv = b[sortKey] ?? -1;
      return sortAsc ? Number(av) - Number(bv) : Number(bv) - Number(av);
    });
    return copy;
  }, [data.by_originating_branch, sortKey, sortAsc]);

  const branchChartData = useMemo(
    () =>
      data.by_originating_branch.slice(0, 10).map((b) => ({
        branch: b.primary_branch.replace('Defense Advanced Research Projects Agency', 'DARPA'),
        conversion_rate_pct: b.conversion_rate_pct,
        obligations_billions: Number((b.net_federal_obligations / 1_000_000_000).toFixed(3)),
      })),
    [data.by_originating_branch]
  );

  const offices =
    officeMetric === 'count'
      ? data.top15_dod_offices_by_contract_count
      : data.top15_dod_offices_by_net_obligations;

  const handleSort = (key: SortKey) => {
    if (sortKey === key) {
      setSortAsc(!sortAsc);
    } else {
      setSortKey(key);
      setSortAsc(false);
    }
  };

  return (
    <section aria-labelledby="branch-heading">
      <ScopeBanner
        activeScope="phase2"
        kpis={audit.kpis}
        viewNote="Branch table attributes Phase II firms (976 converted / $20.42B); Top 15 contracting offices cover all 4,465 matched DoD Phase III contracts."
      />

      <div className="mb-4">
        <h2 id="branch-heading" className="text-lg font-bold text-slate-900">
          DoD Branches &amp; Phase III Buying Offices
        </h2>
        <p className="text-sm text-slate-700">
          Phase II commercialization outcomes by originating DoD component and the top 15 DoD contracting offices awarding Phase III contracts.
        </p>
      </div>

      <div className="mb-6 rounded-lg border border-slate-300 bg-white p-5 shadow-sm">
        <h3 className="mb-1 text-base font-bold text-slate-900">
          Top 10 Originating DoD Branches by Phase II Cohort Size — Conversion Rate (%)
        </h3>
        <p className="mb-4 text-xs text-slate-700">{data.attribution_note}</p>
        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart
              data={branchChartData}
              layout="vertical"
              margin={{ top: 5, right: 25, left: 20, bottom: 5 }}
            >
              <CartesianGrid strokeDasharray="3 3" stroke="#cbd5e1" />
              <XAxis type="number" domain={[0, 45]} tickFormatter={(v) => `${v}%`} tick={{ fill: '#334155', fontSize: 12 }} />
              <YAxis type="category" dataKey="branch" width={190} tick={{ fill: '#0f172a', fontSize: 11 }} />
              <Tooltip formatter={(value: number) => [`${value.toFixed(2)}%`, 'Conversion Rate']} />
              <Bar dataKey="conversion_rate_pct" name="Conversion Rate (%)" fill="#1e40af" radius={[0, 4, 4, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="mb-6 overflow-x-auto rounded-lg border border-slate-300 bg-white shadow-sm">
        <div className="flex items-center justify-between border-b border-slate-200 px-4 py-3">
          <h3 className="text-sm font-bold text-slate-900">
            All 15 Originating DoD Branches (Click Column Headers to Sort)
          </h3>
        </div>
        <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
          <thead className="bg-slate-100 text-slate-800">
            <tr>
              <th className="px-4 py-2.5 font-semibold">Primary DoD Branch</th>
              <th className="px-4 py-2.5 text-right font-semibold">
                <button type="button" onClick={() => handleSort('phase2_firms')} className="hover:text-blue-800 underline decoration-dotted">
                  Phase II Firms
                </button>
              </th>
              <th className="px-4 py-2.5 text-right font-semibold">Converted</th>
              <th className="px-4 py-2.5 text-right font-semibold">
                <button type="button" onClick={() => handleSort('conversion_rate_pct')} className="hover:text-blue-800 underline decoration-dotted">
                  Conversion Rate
                </button>
              </th>
              <th className="px-4 py-2.5 text-right font-semibold">
                <button type="button" onClick={() => handleSort('phase3_contract_count')} className="hover:text-blue-800 underline decoration-dotted">
                  Phase III Contracts
                </button>
              </th>
              <th className="px-4 py-2.5 text-right font-semibold">
                <button type="button" onClick={() => handleSort('net_federal_obligations')} className="hover:text-blue-800 underline decoration-dotted">
                  Net Federal Obligations
                </button>
              </th>
              <th className="px-4 py-2.5 text-right font-semibold">
                <button type="button" onClick={() => handleSort('median_clean_lag_months')} className="hover:text-blue-800 underline decoration-dotted">
                  Median Clean Lag
                </button>
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 bg-white">
            {sortedBranches.map((row) => (
              <tr key={row.primary_branch} className="hover:bg-slate-50">
                <td className="px-4 py-2.5 font-semibold text-slate-900">{row.primary_branch}</td>
                <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(row.phase2_firms)}</td>
                <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(row.converted_firms)}</td>
                <td className="px-4 py-2.5 text-right font-semibold text-blue-900 tabular-nums">
                  {formatPct(row.conversion_rate_pct)}
                </td>
                <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(row.phase3_contract_count)}</td>
                <td className="px-4 py-2.5 text-right font-medium text-slate-900 tabular-nums">
                  {formatCompactUsd(row.net_federal_obligations)}
                </td>
                <td className="px-4 py-2.5 text-right tabular-nums">
                  {formatMonths(row.median_clean_lag_months)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      <div className="rounded-lg border border-slate-300 bg-white shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-200 px-4 py-3">
          <div>
            <h3 className="text-sm font-bold text-slate-900">
              Top 15 DoD Phase III Contracting Offices
            </h3>
            <p className="text-xs text-slate-600">
              Across {formatInt(data.total_dod_unique_contracting_offices)} unique DoD contracting offices ({formatInt(data.total_dod_phase3_contracts)} DoD Phase III contracts).
            </p>
          </div>
          <div className="inline-flex rounded-md border border-slate-300 bg-slate-100 p-0.5 text-xs">
            <button
              type="button"
              onClick={() => setOfficeMetric('count')}
              className={`rounded px-3 py-1 font-medium ${
                officeMetric === 'count' ? 'bg-slate-900 text-white' : 'text-slate-700 hover:text-slate-900'
              }`}
            >
              By Contract Count
            </button>
            <button
              type="button"
              onClick={() => setOfficeMetric('obligations')}
              className={`rounded px-3 py-1 font-medium ${
                officeMetric === 'obligations' ? 'bg-slate-900 text-white' : 'text-slate-700 hover:text-slate-900'
              }`}
            >
              By Net Federal Obligations
            </button>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
            <thead className="bg-slate-100 text-slate-800">
              <tr>
                <th className="px-4 py-2.5 font-semibold">Rank</th>
                <th className="px-4 py-2.5 font-semibold">Office ID</th>
                <th className="px-4 py-2.5 font-semibold">Contracting Office Name</th>
                <th className="px-4 py-2.5 text-right font-semibold">Contracts</th>
                <th className="px-4 py-2.5 text-right font-semibold">Unique Firms</th>
                <th className="px-4 py-2.5 text-right font-semibold">Net Federal Obligations</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 bg-white">
              {offices.map((o, idx) => (
                <tr key={o.contracting_office_id} className="hover:bg-slate-50">
                  <td className="px-4 py-2.5 font-semibold text-slate-600 tabular-nums">{idx + 1}</td>
                  <td className="px-4 py-2.5 font-mono text-slate-800">{o.contracting_office_id}</td>
                  <td className="px-4 py-2.5 font-medium text-slate-900">
                    {cleanOfficeName(o.office_name)}
                  </td>
                  <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(o.contract_count)}</td>
                  <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(o.unique_firms)}</td>
                  <td className="px-4 py-2.5 text-right font-semibold text-slate-900 tabular-nums">
                    {formatCompactUsd(o.net_federal_obligations)}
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
