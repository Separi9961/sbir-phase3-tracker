import React, { useState } from 'react';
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
import { KpiCard } from '../components/KpiCard';
import { ScopeBanner } from '../components/ScopeBanner';
import { formatCompactUsd, formatInt, formatPct } from '../lib/format';
import type { MethodologyAuditData, Pl11983LensesData } from '../types/analytics';

interface PolicyLensesViewProps {
  data: Pl11983LensesData;
  audit: MethodologyAuditData;
}

export const PolicyLensesView: React.FC<PolicyLensesViewProps> = ({ data, audit }) => {
  const [poolDimension, setPoolDimension] = useState<'branch' | 'state'>('branch');
  const sec4 = data.sec4_proposal_cap_exposure;
  const sec3 = data.sec3_strategic_breakthrough_pool;

  const sec4Chart = sec4.buckets.map((b) => ({
    bucket: b.peak_annual_phase1_d2p2_bucket.startsWith('0 ') ? '0 (Std P2 Only)' : b.peak_annual_phase1_d2p2_bucket,
    share_p1_d2p2_pct: b.share_of_phase1_d2p2_awards_pct,
    share_p3_obl_pct: b.share_of_phase3_obligations_pct,
  }));

  const poolRows =
    poolDimension === 'branch'
      ? sec3.by_primary_dod_branch.map((r) => ({ label: r.primary_branch, firm_count: r.firm_count }))
      : sec3.by_state.slice(0, 15).map((r) => ({ label: r.state, firm_count: r.firm_count }));

  return (
    <section aria-labelledby="policy-heading">
      <ScopeBanner
        activeScope="full"
        kpis={audit.kpis}
        viewNote="Strictly aggregate policy analysis across all 5,624 cohort UEIs; zero individual firm lists or scores."
      />

      <div className="mb-4">
        <h2 id="policy-heading" className="text-lg font-bold text-slate-900">
          P.L. 119-83 Policy Lenses (Sec. 4 Proposal Caps &amp; Sec. 3 Strategic Breakthrough)
        </h2>
        <p className="text-sm text-slate-700">
          Aggregate structural exposure of the 2018–2026 DoD SBIR/STTR ecosystem to annual Phase I/D2P2 concentration and $30M Strategic Breakthrough readiness.
        </p>
      </div>

      {/* Sec. 4 Proposal-Cap Exposure */}
      <div className="mb-8 rounded-lg border border-slate-300 bg-white p-5 shadow-sm">
        <div className="mb-3 flex flex-wrap items-center justify-between gap-2">
          <div>
            <h3 className="text-base font-bold text-slate-900">
              Sec. 4 Proposal-Cap Exposure (Peak Annual DoD Phase I + D2P2 Bucket)
            </h3>
            <p className="text-xs text-slate-700">
              Compares each peak-annual-award tier&apos;s share of all Phase I/D2P2 awards vs. share of Phase III Net Federal Obligations.
            </p>
          </div>
          <span className="rounded border border-amber-300 bg-amber-50 px-2.5 py-1 text-[11px] font-semibold text-amber-900">
            Awards-Won Proxy for Proposals Submitted
          </span>
        </div>

        <div className="mb-4 h-72 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={sec4Chart} margin={{ top: 10, right: 20, left: 0, bottom: 5 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="#cbd5e1" />
              <XAxis dataKey="bucket" tick={{ fill: '#334155', fontSize: 12 }} />
              <YAxis tickFormatter={(v) => `${v}%`} domain={[0, 45]} tick={{ fill: '#334155', fontSize: 12 }} />
              <Tooltip formatter={(value: number, name: string) => [`${value.toFixed(2)}%`, name]} />
              <Legend wrapperStyle={{ fontSize: '12px' }} />
              <Bar dataKey="share_p1_d2p2_pct" name="Share of Phase I + D2P2 Awards (%)" fill="#1e40af" radius={[4, 4, 0, 0]} />
              <Bar dataKey="share_p3_obl_pct" name="Share of Phase III Net Obligations (%)" fill="#0f766e" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
            <thead className="bg-slate-100 text-slate-800">
              <tr>
                <th className="px-3 py-2 font-semibold">Peak Annual P1+D2P2 Bucket</th>
                <th className="px-3 py-2 text-right font-semibold">Firms</th>
                <th className="px-3 py-2 text-right font-semibold">Firms w/ P3</th>
                <th className="px-3 py-2 text-right font-semibold">P1+D2P2 Awards</th>
                <th className="px-3 py-2 text-right font-semibold">Share of P1/D2P2</th>
                <th className="px-3 py-2 text-right font-semibold">Phase III Contracts</th>
                <th className="px-3 py-2 text-right font-semibold">Net Federal Obligations</th>
                <th className="px-3 py-2 text-right font-semibold">Share of P3 $</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-200 bg-white">
              {sec4.buckets.map((b) => (
                <tr key={b.peak_annual_phase1_d2p2_bucket} className="hover:bg-slate-50">
                  <td className="px-3 py-2 font-semibold text-slate-900">{b.peak_annual_phase1_d2p2_bucket}</td>
                  <td className="px-3 py-2 text-right tabular-nums">{formatInt(b.firm_count)}</td>
                  <td className="px-3 py-2 text-right tabular-nums">{formatInt(b.firms_with_phase3_count)}</td>
                  <td className="px-3 py-2 text-right tabular-nums">{formatInt(b.total_phase1_d2p2_awards)}</td>
                  <td className="px-3 py-2 text-right tabular-nums">{formatPct(b.share_of_phase1_d2p2_awards_pct)}</td>
                  <td className="px-3 py-2 text-right tabular-nums">{formatInt(b.phase3_contract_count)}</td>
                  <td className="px-3 py-2 text-right font-medium tabular-nums">
                    {formatCompactUsd(b.phase3_net_obligations)}
                  </td>
                  <td className="px-3 py-2 text-right font-semibold text-teal-900 tabular-nums">
                    {formatPct(b.share_of_phase3_obligations_pct)}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="mt-3 text-xs text-slate-700">
          <strong>Methodological Proxy Note:</strong> Public SBIR.gov bulk data records awards won, not losing proposals submitted. Peak single-year Phase I + Direct-to-Phase-II award counts serve as a conservative lower-bound proxy for annual proposal volume under Sec. 4 cap thresholds.
        </p>
      </div>

      {/* Sec. 3 Strategic Breakthrough Pool */}
      <div className="rounded-lg border border-slate-300 bg-white p-5 shadow-sm">
        <div className="mb-4 flex flex-wrap items-center justify-between gap-3">
          <div>
            <h3 className="text-base font-bold text-slate-900">
              Sec. 3 Strategic Breakthrough ($30M) High-Signal Addressable Pool
            </h3>
            <p className="text-xs text-slate-700">
              Aggregate distribution of firms holding &gt;=2 DoD Phase II awards (2021–2025) with $0 observed Phase III obligations.
            </p>
          </div>
          <div className="inline-flex rounded-md border border-slate-300 bg-slate-100 p-0.5 text-xs">
            <button
              type="button"
              onClick={() => setPoolDimension('branch')}
              className={`rounded px-3 py-1 font-medium ${
                poolDimension === 'branch' ? 'bg-slate-900 text-white' : 'text-slate-700 hover:text-slate-900'
              }`}
            >
              By Primary DoD Branch
            </button>
            <button
              type="button"
              onClick={() => setPoolDimension('state')}
              className={`rounded px-3 py-1 font-medium ${
                poolDimension === 'state' ? 'bg-slate-900 text-white' : 'text-slate-700 hover:text-slate-900'
              }`}
            >
              By Top 15 U.S. States
            </button>
          </div>
        </div>

        <div className="mb-5 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
          <KpiCard
            label="2+ Phase II Firms (2021–2025)"
            value={formatInt(sec3.total_firms_ge2_p2_2021_2025)}
            sublabel="High-signal multi-Phase-II subset"
            accent="navy"
          />
          <KpiCard
            label="Addressable Pool ($0 Phase III)"
            value={formatInt(sec3.firms_with_zero_phase3_obligations)}
            sublabel="No observed Phase III obligations"
            accent="blue"
          />
          <KpiCard
            label="Already Holding > $0 Phase III"
            value={formatInt(sec3.firms_already_with_positive_phase3_obligations)}
            sublabel="Active Phase III transitions"
            accent="teal"
          />
          <KpiCard
            label="Net-Negative Closeout Only"
            value={formatInt(sec3.firms_with_net_negative_phase3_obligations)}
            sublabel="Separated from $0 pool"
            accent="amber"
          />
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={poolRows.slice(0, 10)}
                layout="vertical"
                margin={{ top: 5, right: 20, left: 10, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" stroke="#cbd5e1" />
                <XAxis type="number" tick={{ fill: '#334155', fontSize: 12 }} />
                <YAxis type="category" dataKey="label" width={180} tick={{ fill: '#0f172a', fontSize: 11 }} />
                <Tooltip formatter={(v: number) => [formatInt(v), 'Firms in Pool']} />
                <Bar dataKey="firm_count" name="Firms ($0 Phase III)" fill="#1e40af" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          <div className="max-h-72 overflow-auto rounded border border-slate-200">
            <table className="min-w-full divide-y divide-slate-200 text-left text-xs">
              <thead className="sticky top-0 bg-slate-100 text-slate-800">
                <tr>
                  <th className="px-4 py-2 font-semibold">
                    {poolDimension === 'branch' ? 'Primary DoD Branch' : 'U.S. State (Top 15)'}
                  </th>
                  <th className="px-4 py-2 text-right font-semibold">Addressable Firms</th>
                  <th className="px-4 py-2 text-right font-semibold">Share of 770 Pool</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 bg-white">
                {poolRows.map((r) => (
                  <tr key={r.label} className="hover:bg-slate-50">
                    <td className="px-4 py-2 font-medium text-slate-900">{r.label}</td>
                    <td className="px-4 py-2 text-right font-semibold tabular-nums">{formatInt(r.firm_count)}</td>
                    <td className="px-4 py-2 text-right tabular-nums">
                      {formatPct((r.firm_count / sec3.firms_with_zero_phase3_obligations) * 100)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <p className="mt-3 rounded border border-slate-200 bg-slate-50 px-3 py-2 text-xs text-slate-700">
          <strong>Statutory Eligibility Note:</strong> P.L. 119-83 Sec. 3 statutory eligibility for Strategic Breakthrough awards begins at <strong>1+ prior Phase II</strong> award. Filtering to <strong>2+ Phase II awards (2021–2025)</strong> isolates a high-signal addressable pool of {formatInt(sec3.firms_with_zero_phase3_obligations)} firms without observed Phase III transitions (strictly aggregate; no individual firm lists or watchlists).
        </p>
      </div>
    </section>
  );
};
