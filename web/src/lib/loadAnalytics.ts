import type {
  AnalyticsBundle,
  BranchAndOfficesData,
  CohortMaturityData,
  InteragencyCrossoverData,
  MethodologyAuditData,
  Pl11983LensesData,
  PricingTypesData,
} from '../types/analytics';

async function fetchJson<T>(path: string): Promise<T> {
  const res = await fetch(path);
  if (!res.ok) {
    throw new Error(`Failed to load ${path}: HTTP ${res.status}`);
  }
  return (await res.json()) as T;
}

export async function loadAllAnalytics(): Promise<AnalyticsBundle> {
  const [
    cohortMaturity,
    branchAndOffices,
    interagencyCrossover,
    pricingTypes,
    pl11983Lenses,
    methodologyAudit,
  ] = await Promise.all([
    fetchJson<CohortMaturityData>('/data/cohort_maturity.json'),
    fetchJson<BranchAndOfficesData>('/data/branch_and_offices.json'),
    fetchJson<InteragencyCrossoverData>('/data/interagency_crossover.json'),
    fetchJson<PricingTypesData>('/data/pricing_types.json'),
    fetchJson<Pl11983LensesData>('/data/pl119_83_lenses.json'),
    fetchJson<MethodologyAuditData>('/data/methodology_audit.json'),
  ]);

  return {
    cohortMaturity,
    branchAndOffices,
    interagencyCrossover,
    pricingTypes,
    pl11983Lenses,
    methodologyAudit,
  };
}
