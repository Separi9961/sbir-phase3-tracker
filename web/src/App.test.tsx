import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';
import branchAndOffices from '../public/data/branch_and_offices.json';
import cohortMaturity from '../public/data/cohort_maturity.json';
import interagencyCrossover from '../public/data/interagency_crossover.json';
import methodologyAudit from '../public/data/methodology_audit.json';
import pl11983Lenses from '../public/data/pl119_83_lenses.json';
import pricingTypes from '../public/data/pricing_types.json';
import App from './App';
import { cleanOfficeName } from './lib/format';

describe('DoW/DoD SBIR Phase III Executive Dashboard', () => {
  beforeEach(() => {
    const fixtures: Record<string, unknown> = {
      '/data/cohort_maturity.json': cohortMaturity,
      '/data/branch_and_offices.json': branchAndOffices,
      '/data/interagency_crossover.json': interagencyCrossover,
      '/data/pricing_types.json': pricingTypes,
      '/data/pl119_83_lenses.json': pl11983Lenses,
      '/data/methodology_audit.json': methodologyAudit,
    };

    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: RequestInfo | URL) => {
        const key = String(input);
        const payload = fixtures[key];
        if (!payload) {
          return new Response('Not Found', { status: 404 });
        }
        return new Response(JSON.stringify(payload), {
          status: 200,
          headers: { 'Content-Type': 'application/json' },
        });
      })
    );
  });

  it('normalizes duplicate internal spaces in FPDS contracting office names', () => {
    expect(cleanOfficeName('FA8771  AFLCMC GBK')).toBe('FA8771 AFLCMC GBK');
    expect(cleanOfficeName('  FA8650   USAF AFMC  ')).toBe('FA8650 USAF AFMC');
  });

  it('loads all 6 analytics views without errors, NaN, undefined, or named-firm leaks', async () => {
    render(<App />);

    await waitFor(() => {
      expect(screen.getByText('Executive Overview & Cohort Maturity (2018–2026)')).toBeInTheDocument();
    });

    const assertCleanView = () => {
      const text = document.body.textContent ?? '';
      expect(text).not.toMatch(/\bNaN\b/);
      expect(text).not.toMatch(/\bundefined\b/);
      expect(text).not.toMatch(/UMBRA LAB|DIVERSIFIED TECHNOLOGIES|ARETE ASSOCIATES/i);
      expect(text).toContain('Phase II Cohort: 976 firms / $20.42B');
      expect(text).toContain('Full Matched Cohort: 1,123 firms / $21.68B');
    };

    // View 1: Overview
    assertCleanView();
    expect(screen.getByText('3,559')).toBeInTheDocument();
    expect(screen.getAllByText('36.01%').length).toBeGreaterThan(0);
    expect(screen.getByText('23.7 mo')).toBeInTheDocument();
    expect(screen.getByText('$21.68B')).toBeInTheDocument();
    expect(screen.getByText('Incomplete / Reauthorization Lapse')).toBeInTheDocument();

    // View 2: DoD Branches & Offices + Toggle
    fireEvent.click(screen.getByRole('button', { name: /DoD Branches & Offices/i }));
    expect(screen.getByText('DoD Branches & Phase III Buying Offices')).toBeInTheDocument();
    expect(screen.getByText('FA8771 AFLCMC GBK')).toBeInTheDocument();
    assertCleanView();
    fireEvent.click(screen.getByRole('button', { name: 'By Net Federal Obligations' }));
    expect(screen.getByText('NAVSEA HQ')).toBeInTheDocument();

    // View 3: Interagency Crossover
    fireEvent.click(screen.getByRole('button', { name: /Interagency Crossover/i }));
    expect(screen.getByText('DoD vs. Interagency Phase III Crossover')).toBeInTheDocument();
    expect(screen.getByText(/Assisted Acquisitions \(GSA \/ FEDSIM\)/i)).toBeInTheDocument();
    assertCleanView();

    // View 4: Pricing & DCAA
    fireEvent.click(screen.getByRole('button', { name: /Pricing & DCAA/i }));
    expect(screen.getByText('Contract Pricing Structure & DCAA Readiness')).toBeInTheDocument();
    expect(screen.getByText('94.17%')).toBeInTheDocument();
    assertCleanView();

    // View 5: P.L. 119-83 Lenses + Toggle
    fireEvent.click(screen.getByRole('button', { name: /P\.L\. 119-83 Lenses/i }));
    expect(screen.getByText(/Sec\. 4 Proposal-Cap Exposure/i)).toBeInTheDocument();
    expect(screen.getByText('770')).toBeInTheDocument();
    assertCleanView();
    fireEvent.click(screen.getByRole('button', { name: 'By Top 15 U.S. States' }));
    expect(screen.getByText('California')).toBeInTheDocument();

    // View 6: Methodology & Audit
    fireEvent.click(screen.getByRole('button', { name: /Methodology & Audit/i }));
    expect(screen.getByText('Public Data Blind Spot: 0 Observed OTA Phase III Awards')).toBeInTheDocument();
    expect(screen.getByText('8 / 10 Top Phase II Awards Use -9- OTAs')).toBeInTheDocument();
    expect(screen.getByText('1,544')).toBeInTheDocument();
    assertCleanView();
  });
});
