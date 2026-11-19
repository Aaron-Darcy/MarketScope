import { ModelError } from './model';
import type { CoverageRow, ReachRow, TestRow } from './tables';

export const COVERAGE_TIERS = ['1', '2', '3', 'X', 'none'] as const;
export type CoverageTier = (typeof COVERAGE_TIERS)[number];

function isCoverageTier(value: string): value is CoverageTier {
  return (COVERAGE_TIERS as readonly string[]).includes(value);
}

export interface CoverageYear {
  readonly year: number;
  readonly counts: Readonly<Record<CoverageTier, number>>;
  readonly total: number;
}

/** Bank-quarters by tier, one entry per year in order, every tier present. */
export function coverageByYear(rows: readonly CoverageRow[]): CoverageYear[] {
  const years = new Map<number, Record<CoverageTier, number>>();
  for (const row of rows) {
    if (!isCoverageTier(row.metric_tier)) throw new ModelError(`unknown tier ${row.metric_tier}`);
    const counts = years.get(row.calendar_year) ?? { '1': 0, '2': 0, '3': 0, X: 0, none: 0 };
    counts[row.metric_tier] += row.bank_quarters;
    years.set(row.calendar_year, counts);
  }
  return [...years]
    .sort(([a], [b]) => a - b)
    .map(([year, counts]) => ({
      year,
      counts,
      total: Object.values(counts).reduce((sum, n) => sum + n, 0),
    }));
}

export interface TestSummary {
  readonly total: number;
  readonly passed: number;
  readonly warned: readonly TestRow[];
  readonly failed: readonly TestRow[];
}

/**
 * The suite's outcome. A warning is a warn-severity test that found rows, which the
 * methodology carries as an open finding; a failure is anything that stops a build.
 */
export function testSummary(tests: readonly TestRow[]): TestSummary {
  const warned = tests.filter((t) => t.status === 'warn');
  const failed = tests.filter((t) => t.status === 'fail' || t.status === 'error');
  const passed = tests.filter((t) => t.status === 'pass').length;
  if (passed + warned.length + failed.length !== tests.length) {
    const unknown = tests.find((t) => !['pass', 'warn', 'fail', 'error'].includes(t.status));
    throw new ModelError(`unknown test status ${unknown?.status ?? ''}`);
  }
  return { total: tests.length, passed, warned, failed };
}

export type Reach = 'reachable' | 'foreign_banking_organisation' | 'no_registered_securities';

/** The largest fifty depository groups by how EDGAR reaches them. */
export function reachGroups(
  rows: readonly ReachRow[],
): Readonly<Record<Reach, readonly ReachRow[]>> {
  const groups: Record<Reach, ReachRow[]> = {
    reachable: [],
    foreign_banking_organisation: [],
    no_registered_securities: [],
  };
  for (const row of rows) {
    const group = groups[row.coverage as Reach] as ReachRow[] | undefined;
    if (!group) throw new ModelError(`unknown coverage ${row.coverage}`);
    group.push(row);
  }
  return groups;
}

export interface ModelTests {
  readonly model: string;
  readonly tests: number;
  readonly passed: number;
  readonly warned: number;
  readonly failed: number;
}

/**
 * Tests counted under each model they read, most tested first. A test that reads two models,
 * as a reconciliation between them does, counts under both; one that reads only a source
 * counts under `sources`.
 */
export function testsByModel(tests: readonly TestRow[]): ModelTests[] {
  const byModel = new Map<
    string,
    { tests: number; passed: number; warned: number; failed: number }
  >();
  for (const test of tests) {
    const models = test.models ? test.models.split(', ') : ['sources'];
    for (const model of models) {
      const entry = byModel.get(model) ?? { tests: 0, passed: 0, warned: 0, failed: 0 };
      entry.tests += 1;
      if (test.status === 'pass') entry.passed += 1;
      else if (test.status === 'warn') entry.warned += 1;
      else entry.failed += 1;
      byModel.set(model, entry);
    }
  }
  return [...byModel]
    .map(([model, counts]) => ({ model, ...counts }))
    .sort((a, b) => b.tests - a.tests || a.model.localeCompare(b.model));
}
