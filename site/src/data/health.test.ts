import { beforeAll, describe, expect, it } from 'vitest';

import { coverageByYear, reachGroups, testsByModel, testSummary } from './health';
import { buildSite, ModelError, type Site } from './model';
import { readExport } from './fixtures';
import type { TestRow } from './tables';

const TEST: TestRow = {
  test_name: 'x',
  status: 'pass',
  severity: 'error',
  failures: 0,
  models: 'm',
  message: null,
};

describe('testSummary', () => {
  it('refuses a status it does not know', () => {
    expect(() => testSummary([{ ...TEST, status: 'skipped' }])).toThrow(ModelError);
  });
});

describe('testsByModel', () => {
  it('counts a test under every model it reads', () => {
    const counts = testsByModel([
      { ...TEST, models: 'a, b' },
      { ...TEST, models: 'a', status: 'warn' },
      { ...TEST, models: '' },
    ]);
    expect(counts).toEqual([
      { model: 'a', tests: 2, passed: 1, warned: 1, failed: 0 },
      { model: 'b', tests: 1, passed: 1, warned: 0, failed: 0 },
      { model: 'sources', tests: 1, passed: 1, warned: 0, failed: 0 },
    ]);
  });
});

describe('coverageByYear', () => {
  it('refuses a tier it does not know', () => {
    expect(() =>
      coverageByYear([{ calendar_year: 2020, metric_tier: '4', bank_quarters: 1, banks: 1 }]),
    ).toThrow('unknown tier 4');
  });
});

describe('the export the documents were written from', () => {
  let site: Site;

  beforeAll(async () => {
    const tables = await readExport('as-written');
    site = buildSite(tables);
  });

  it('counts every calendar bank-quarter once, in any load', async () => {
    // Held to the fact table rather than to one load's counts: tier by tier, the coverage
    // table's totals are the fact table's calendar quarters.
    const site = buildSite(await readExport('committed'));
    const years = coverageByYear(site.health.coverage);
    const published = (tier: '1' | '2' | '3' | 'X' | 'none') =>
      years.reduce((sum, year) => sum + year.counts[tier], 0);
    const calendar = site.quarters.filter((q) => /-(03-31|06-30|09-30|12-31)$/.test(q.quarter_end));
    const facts = (tier: string) =>
      calendar.filter((q) => (q.metric_tier ?? 'none') === tier).length;
    for (const tier of ['1', '2', '3', 'X', 'none'] as const) {
      expect(published(tier)).toBe(facts(tier));
    }
    expect(years[0]?.year).toBe(2008);
  });

  it('carries the suite with the two warnings methodology 10 explains', () => {
    const summary = testSummary(site.health.tests);
    expect(summary.failed).toHaveLength(0);
    expect(summary.warned.map((t) => t.test_name).sort()).toEqual([
      'assert_deposit_cost_is_plausible',
      'assert_derived_fourth_quarter_is_plausible',
    ]);
  });

  it('reproduces the EDGAR coverage gap of specification 4', () => {
    const groups = reachGroups(site.health.reach);
    expect(groups.reachable).toHaveLength(40);
    expect(groups.foreign_banking_organisation).toHaveLength(7);
    expect(groups.no_registered_securities.map((r) => r.institution)).toEqual([
      'First Republic Bank',
      'United Services Automobile Association',
      'Signature Bank',
    ]);
  });
});
