import React from 'react';
import {
  Bar,
  CartesianGrid,
  Cell,
  ComposedChart,
  Legend,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { KpiCard } from '../components/KpiCard';
import { ScopeBanner } from '../components/ScopeBanner';
import { formatCompactUsd, formatInt, formatMonths, formatPct } from '../lib/format';
import type { CohortMaturityData, MethodologyAuditData } from '../types/analytics';

interface ExecutiveOverviewViewProps {
  data: CohortMaturityData;
  audit: MethodologyAuditData;
}

const BAND_COLOR: Record<string, string> = {
  '2018–2021 Mature': '#1e3a8a',
  '2022–2023 Developing': '#1d4ed8',
  '2024–2025 Early': '#0f766e',
  '2026 Incomplete/Lapse': '#b45309',
};

function yearStatusBadge(year: number): { label: string; cls: string } {
  if (year <= 2021) {
    return { label: 'Mature', cls: 'bg-blue-50 text-blue-900 border-blue-300' };
  }
  if (year <= 2023) {
    return { label: 'Developing', cls: 'bg-slate-100 text-slate-800 border-slate-300' };
  }
  if (year <= 2025) {
    return { label: 'Right-Censored', cls: 'bg-teal-50 text-teal-900 border-teal-300' };
  }
  return {
    label: 'Incomplete / Reauthorization Lapse',
    cls: 'bg-amber-50 text-amber-900 border-amber-300',
  };
}

export const ExecutiveOverviewView: React.FC<ExecutiveOverviewViewProps> = ({ data, audit }) => {
  const matureBand = data.by_maturity_band.find((b) => b.maturity_band.includes('2018–2021'));
  const chartData = data.by_first_phase2_year.map((row) => ({
    year: String(row.first_phase2_year),
    maturity_band: row.maturity_band,
    conversion_rate_pct: row.conversion_rate_pct,
    obligations_billions: Number((row.net_federal_obligations / 1_000_000_000).toFixed(3)),
    phase2_firms: row.phase2_firms,
    converted_firms: row.converted_firms,
  }));

  return (
    <section aria-labelledby="overview-heading">
      <ScopeBanner
        activeScope="phase2"
        kpis={audit.kpis}
        viewNote="Cohort maturity tables track the 3,559 DoD Phase II firms (976 converted / $20.42B). Top obligations KPI shows the full matched cohort ($21.68B)."
      />

      <div className="mb-4">
        <h2 id="overview-heading" className="text-lg font-bold text-slate-900">
          Executive Overview &amp; Cohort Maturity (2018–2026)
        </h2>
        <p className="text-sm text-slate-700">
          Commercialization trajectory from DoD SBIR/STTR Phase II awards into federal Phase III contracts across maturity windows.
        </p>
      </div>

      <div className="mb-6 grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <KpiCard
          label="DoD Phase II Firms (2018–2026)"
          value={formatInt(audit.kpis.sbir_phase2_firms)}
          sublabel={`${formatInt(audit.kpis.phase2_firms_converted_to_phase3_contracts)} converted (${formatPct(audit.kpis.phase2_firm_conversion_rate_pct)}) across all years`}
          accent="navy"
        />
        <KpiCard
          label="Mature Cohort Conversion (2018–2021)"
          value={formatPct(matureBand?.conversion_rate_pct)}
          sublabel={`${formatInt(matureBand?.converted_firms)} / ${formatInt(matureBand?.phase2_firms)} Phase II firms converted`}
          accent="blue"
        />
        <KpiCard
          label="Clean Median Conversion Lag"
          value={formatMonths(data.lag_methodology.median_earliest_p2_to_p3_months_clean_no_carryover)}
          sublabel={`IQR ${formatMonths(data.lag_methodology.p25_earliest_clean_mo)}–${formatMonths(data.lag_methodology.p75_earliest_clean_mo)} (${formatInt(data.lag_methodology.clean_no_carryover_valid_count)} no-carryover firms)`}
          accent="teal"
        />
        <KpiCard
          label="Net Federal Obligations"
          value={formatCompactUsd(audit.kpis.net_federal_obligations_contracts_orders)}
          sublabel={`${formatInt(audit.kpis.matched_phase3_contracts_orders)} contracts/orders (${formatCompactUsd(audit.kpis.net_federal_obligations_idvs_separated)} IDVs separate)`}
          accent="amber"
        />
      </div>

      <div className="mb-6 rounded-lg border border-slate-300 bg-white p-5 shadow-sm">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="text-base font-bold text-slate-900">
              Conversion Rate &amp; Net Federal Obligations by First Phase II Year
            </h3>
            <p className="text-xs text-slate-700">
              Bars show Net Federal Obligations ($B); line shows firm-level Phase III conversion rate (%).
            </p>
          </div>
          <div className="flex flex-wrap gap-2 text-xs">
            <span className="inline-flex items-center gap-1.5 rounded border border-blue-300 bg-blue-50 px-2 py-0.5 font-medium text-blue-900">
              <span className="h-2.5 w-2.5 rounded-sm bg-blue-900" /> 2018–2021 Mature
            </span>
            <span className="inline-flex items-center gap-1.5 rounded border border-slate-300 bg-slate-100 px-2 py-0.5 font-medium text-slate-800">
              <span className="h-2.5 w-2.5 rounded-sm bg-blue-700" /> 2022–2023 Developing
            </span>
            <span className="inline-flex items-center gap-1.5 rounded border border-teal-300 bg-teal-50 px-2 py-0.5 font-medium text-teal-900">
              <span className="h-2.5 w-2.5 rounded-sm bg-teal-700" /> 2024–2025 Right-Censored
            </span>
            <span className="inline-flex items-center gap-1.5 rounded border border-amber-300 bg-amber-50 px-2 py-0.5 font-medium text-amber-900">
              <span className="h-2.5 w-2.5 rounded-sm bg-amber-700" /> 2026 Lapse
            </span>
          </div>
        </div>

        <div className="h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <ComposedChart data={chartData} margin={{ top: 10, right: 20, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#cbd5e1" />
              <XAxis dataKey="year" tick={{ fill: '#334155', fontSize: 12 }} />
              <YAxis
                yAxisId="left"
                tick={{ fill: '#334155', fontSize: 12 }}
                tickFormatter={(v) => `$${v}B`}
                label={{ value: 'Net Obligations ($B)', angle: -90, position: 'insideLeft', fill: '#334155', fontSize: 11 }}
              />
              <YAxis
                yAxisId="right"
                orientation="right"
                tick={{ fill: '#334155', fontSize: 12 }}
                tickFormatter={(v) => `${v}%`}
                domain={[0, 60]}
                label={{ value: 'Conversion Rate (%)', angle: 90, position: 'insideRight', fill: '#334155', fontSize: 11 }}
              />
              <Tooltip
                formatter={(value: number, name: string) =>
                  name === 'Net Obligations ($B)' ? [`$${value.toFixed(2)}B`, name] : [`${value.toFixed(2)}%`, name]
                }
              />
              <Legend wrapperStyle={{ fontSize: '12px' }} />
              <Bar yAxisId="left" dataKey="obligations_billions" name="Net Obligations ($B)" radius={[4, 4, 0, 0]}>
                {chartData.map((entry) => (
                  <Cell key={entry.year} fill={BAND_COLOR[entry.maturity_band] ?? '#1e40af'} />
                ))}
              </Bar>
              <Line
                yAxisId="right"
                type="monotone"
                dataKey="conversion_rate_pct"
                name="Conversion Rate (%)"
                stroke="#0f172a"
                strokeWidth={2.5}
                dot={{ r: 4, fill: '#0f172a' }}
              />
            </ComposedChart>
          </ResponsiveContainer>
        </div>
      </div>

      <div className="mb-6 overflow-x-auto rounded-lg border border-slate-300 bg-white shadow-sm">
        <div className="border-b border-slate-200 px-4 py-3">
          <h3 className="text-sm font-bold text-slate-900">Cohort Maturity Table by First Phase II Year</h3>
        </div>
        <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
          <thead className="bg-slate-100 text-slate-800">
            <tr>
              <th className="px-4 py-2.5 font-semibold">First Phase II Year</th>
              <th className="px-4 py-2.5 font-semibold">Observation Status</th>
              <th className="px-4 py-2.5 text-right font-semibold">Phase II Firms</th>
              <th className="px-4 py-2.5 text-right font-semibold">Converted Firms</th>
              <th className="px-4 py-2.5 text-right font-semibold">Conversion Rate</th>
              <th className="px-4 py-2.5 text-right font-semibold">Phase III Contracts</th>
              <th className="px-4 py-2.5 text-right font-semibold">Net Federal Obligations</th>
              <th className="px-4 py-2.5 text-right font-semibold">Median Clean Lag</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 bg-white">
            {data.by_first_phase2_year.map((row) => {
              const badge = yearStatusBadge(row.first_phase2_year);
              return (
                <tr key={row.first_phase2_year} className="hover:bg-slate-50">
                  <td className="px-4 py-2.5 font-semibold text-slate-900 tabular-nums">
                    {row.first_phase2_year}
                  </td>
                  <td className="px-4 py-2.5">
                    <span className={`inline-block rounded border px-2 py-0.5 text-[11px] font-medium ${badge.cls}`}>
                      {badge.label}
                    </span>
                  </td>
                  <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(row.phase2_firms)}</td>
                  <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(row.converted_firms)}</td>
                  <td className="px-4 py-2.5 text-right font-semibold text-slate-900 tabular-nums">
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
              );
            })}
          </tbody>
        </table>
      </div>

      <div className="rounded-lg border border-slate-300 bg-white p-5 shadow-sm">
        <h3 className="text-base font-bold text-slate-900">
          Standard Phase II vs. Direct-to-Phase-II (D2P2) Pathway Comparison
        </h3>
        <p className="mt-1 text-xs text-slate-700">
          Compares firm conversion and median clean lag across Standard Phase II and Direct-to-Phase-II cohorts.
        </p>

        <div className="mt-4 overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
            <thead className="bg-slate-100 text-slate-800">
              <tr>
                <th className="px-4 py-2 font-semibold">Pathway Segment</th>
                <th className="px-4 py-2 text-right font-semibold">Phase II Firms</th>
                <th className="px-4 py-2 text-right font-semibold">Converted Firms</th>
                <th className="px-4 py-2 text-right font-semibold">Conversion Rate</th>
                <th className="px-4 py-2 text-right font-semibold">Phase III Contracts</th>
                <th className="px-4 py-2 text-right font-semibold">Net Federal Obligations</th>
                <th className="px-4 py-2 text-right font-semibold">Median Clean Lag</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 bg-white">
              {data.standard_vs_d2p2.map((row) => (
                <tr key={row.pathway} className="hover:bg-slate-50">
                  <td className="px-4 py-2.5 font-semibold text-slate-900">{row.pathway}</td>
                  <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(row.phase2_firms)}</td>
                  <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(row.converted_firms)}</td>
                  <td className="px-4 py-2.5 text-right font-semibold text-blue-900 tabular-nums">
                    {formatPct(row.conversion_rate_pct)}
                  </td>
                  <td className="px-4 py-2.5 text-right tabular-nums">{formatInt(row.phase3_contract_count)}</td>
                  <td className="px-4 py-2.5 text-right font-medium tabular-nums">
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
        <p className="mt-3 rounded border border-slate-200 bg-slate-50 px-3 py-2 text-xs text-slate-700">
          <strong>Cohort-Age &amp; Volume Footnote:</strong> Firms holding <em>Both Standard &amp; D2P2</em> awards (46.05% conversion) hold multiple Phase II awards across longer observation windows. <em>Direct-to-Phase-II Only</em> firms (15.03% conversion; 18.9 mo median lag vs. 24.9 mo for Standard Only) skew toward newer DoD AFWERX/D2P2 cohorts with shorter follow-up and exclude OTA Phase II-&gt;III transitions invisible in public research codes.
        </p>
      </div>
    </section>
  );
};
