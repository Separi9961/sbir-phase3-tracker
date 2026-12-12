import React, { useEffect, useState } from 'react';
import {
  BarChart3,
  Building2,
  FileCheck2,
  GitBranch,
  Landmark,
  ShieldCheck,
} from 'lucide-react';
import { loadAllAnalytics } from './lib/loadAnalytics';
import type { AnalyticsBundle } from './types/analytics';
import { ExecutiveOverviewView } from './views/ExecutiveOverviewView';
import { BranchOfficesView } from './views/BranchOfficesView';
import { InteragencyView } from './views/InteragencyView';
import { PricingView } from './views/PricingView';
import { PolicyLensesView } from './views/PolicyLensesView';
import { MethodologyView } from './views/MethodologyView';

export type TabId =
  | 'overview'
  | 'branches'
  | 'interagency'
  | 'pricing'
  | 'policy'
  | 'methodology';

interface NavTab {
  id: TabId;
  label: string;
  shortLabel: string;
  icon: React.ComponentType<{ className?: string }>;
}

const TABS: NavTab[] = [
  { id: 'overview', label: 'Overview & Maturity', shortLabel: 'Overview', icon: BarChart3 },
  { id: 'branches', label: 'DoD Branches & Offices', shortLabel: 'Branches', icon: Building2 },
  { id: 'interagency', label: 'Interagency Crossover', shortLabel: 'Crossover', icon: GitBranch },
  { id: 'pricing', label: 'Pricing & DCAA', shortLabel: 'Pricing', icon: FileCheck2 },
  { id: 'policy', label: 'P.L. 119-83 Lenses', shortLabel: 'P.L. 119-83', icon: Landmark },
  { id: 'methodology', label: 'Methodology & Audit', shortLabel: 'Audit', icon: ShieldCheck },
];

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<TabId>('overview');
  const [bundle, setBundle] = useState<AnalyticsBundle | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let cancelled = false;
    loadAllAnalytics()
      .then((data) => {
        if (!cancelled) {
          setBundle(data);
        }
      })
      .catch((err: unknown) => {
        if (!cancelled) {
          setError(err instanceof Error ? err.message : 'Unable to load analytics JSON files.');
        }
      });
    return () => {
      cancelled = true;
    };
  }, []);

  return (
    <div className="min-h-screen bg-slate-50 text-slate-900 flex flex-col">
      <header className="bg-slate-900 text-white border-b border-slate-800 shadow-sm">
        <div className="mx-auto max-w-7xl px-4 py-4 sm:px-6">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <div className="flex items-center gap-2">
                <span className="inline-block rounded bg-blue-800 px-2 py-0.5 text-[11px] font-bold uppercase tracking-wider text-blue-50">
                  Public Unclassified · Aggregate Only
                </span>
                <span className="text-xs font-medium text-slate-300">
                  2018–2026 Cohort · Snapshot 2026-12-12
                </span>
              </div>
              <h1 className="mt-1.5 text-xl font-bold tracking-tight text-white sm:text-2xl">
                DoW / DoD SBIR &amp; STTR Phase III Commercialization Tracker
              </h1>
            </div>
            <div className="text-right text-xs text-slate-300">
              <div>Sources: SBIR.gov Bulk + USAspending + FPDS ATOM</div>
              <div>Zero Live API Dependencies · Static Policy Briefing</div>
            </div>
          </div>

          <nav className="mt-4 flex flex-wrap gap-1.5" aria-label="Dashboard Sections">
            {TABS.map((tab) => {
              const Icon = tab.icon;
              const isActive = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => setActiveTab(tab.id)}
                  aria-current={isActive ? 'page' : undefined}
                  className={`inline-flex items-center gap-2 rounded-md px-3 py-2 text-xs font-semibold transition-colors ${
                    isActive
                      ? 'bg-white text-slate-900 shadow-sm'
                      : 'bg-slate-800 text-slate-200 hover:bg-slate-700 hover:text-white'
                  }`}
                >
                  <Icon className="h-4 w-4 shrink-0" />
                  <span className="hidden sm:inline">{tab.label}</span>
                  <span className="sm:hidden">{tab.shortLabel}</span>
                </button>
              );
            })}
          </nav>
        </div>
      </header>

      <main className="mx-auto w-full max-w-7xl flex-1 px-4 py-6 sm:px-6">
        {error ? (
          <div
            className="rounded-lg border border-red-300 bg-red-50 p-4 text-sm text-red-900"
            role="alert"
          >
            <strong>Error loading analytics data:</strong> {error}
          </div>
        ) : !bundle ? (
          <div className="rounded-lg border border-slate-300 bg-white p-8 text-center text-sm text-slate-700">
            Loading verified 2018–2026 Phase III analytics...
          </div>
        ) : (
          <>
            {activeTab === 'overview' && (
              <ExecutiveOverviewView data={bundle.cohortMaturity} audit={bundle.methodologyAudit} />
            )}
            {activeTab === 'branches' && (
              <BranchOfficesView data={bundle.branchAndOffices} audit={bundle.methodologyAudit} />
            )}
            {activeTab === 'interagency' && (
              <InteragencyView data={bundle.interagencyCrossover} audit={bundle.methodologyAudit} />
            )}
            {activeTab === 'pricing' && (
              <PricingView data={bundle.pricingTypes} audit={bundle.methodologyAudit} />
            )}
            {activeTab === 'policy' && (
              <PolicyLensesView data={bundle.pl11983Lenses} audit={bundle.methodologyAudit} />
            )}
            {activeTab === 'methodology' && (
              <MethodologyView data={bundle.methodologyAudit} />
            )}
          </>
        )}
      </main>

      <footer className="border-t border-slate-300 bg-white py-4 text-xs text-slate-600">
        <div className="mx-auto flex max-w-7xl flex-wrap items-center justify-between gap-2 px-4 sm:px-6">
          <span>
            Department of War (DoW) / Department of Defense (DoD) SBIR &amp; STTR Phase III Tracker · Strictly Aggregate Outputs
          </span>
          <span>
            All dollar totals report Net Federal Obligations (negative modifications preserved; IDVs separated).
          </span>
        </div>
      </footer>
    </div>
  );
};

export default App;
