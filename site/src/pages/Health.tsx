import { useMemo } from 'react';
import { Link } from 'react-router';

import { useSite } from '../app/site';
import { useChartTheme } from '../app/theme';
import { coverageByYearChart } from '../charts/health';
import { DataTable, type Column } from '../components/DataTable';
import { METHODOLOGY } from '../components/links';
import { ChartCard } from '../components/ChartCard';
import { PageHeader, Section, Stat, useDocumentTitle } from '../components/ui';
import { count, dollars, longDate, percent } from '../data/format';
import {
  coverageByYear,
  reachGroups,
  testsByModel,
  testSummary,
  type ModelTests,
} from '../data/health';
import type { SourceRow } from '../data/tables';

// What each warning finds and where the methodology carries it as an open finding.
const WARNING_NOTES: Readonly<Record<string, string>> = {
  assert_deposit_cost_is_plausible:
    'Costs of deposits outside 0 to 8 percent: mostly custody banks passing negative foreign rates through in 2020 and 2021.',
  assert_derived_fourth_quarter_is_plausible:
    'Derived fourth quarters outside the range of their neighbours, two of them derivation failures that feed no beta.',
};

const SOURCE_COLUMNS: readonly Column<SourceRow>[] = [
  { key: 'source', title: 'Source', render: (s) => s.description },
  {
    key: 'loaded',
    title: 'Loaded',
    render: (s) => longDate(s.loaded_on),
    sortValue: (s) => s.loaded_on,
  },
  {
    key: 'rows',
    title: 'Rows',
    align: 'right',
    render: (s) => count(s.rows),
    sortValue: (s) => s.rows,
  },
  {
    key: 'span',
    title: 'Data from',
    render: (s) =>
      s.first_data && s.latest_data
        ? `${s.first_data.slice(0, 4)} to ${longDate(s.latest_data)}`
        : '–',
  },
  {
    key: 'lag',
    title: 'Newest data at load',
    align: 'right',
    render: (s) =>
      s.lag_at_load_days === null
        ? '–'
        : `${String(s.lag_at_load_days)} ${s.lag_at_load_days === 1 ? 'day' : 'days'} old`,
    sortValue: (s) => s.lag_at_load_days,
  },
];

const TEST_COLUMNS: readonly Column<ModelTests>[] = [
  { key: 'model', title: 'Model', render: (m) => m.model, sortValue: (m) => m.model },
  {
    key: 'tests',
    title: 'Tests',
    align: 'right',
    render: (m) => m.tests,
    sortValue: (m) => m.tests,
  },
  { key: 'passed', title: 'Pass', align: 'right', render: (m) => m.passed },
  {
    key: 'warned',
    title: 'Warn',
    align: 'right',
    render: (m) => m.warned || '–',
    sortValue: (m) => m.warned,
  },
  {
    key: 'failed',
    title: 'Fail',
    align: 'right',
    render: (m) => m.failed || '–',
    sortValue: (m) => m.failed,
  },
];

export function Health() {
  useDocumentTitle('Data health');
  const { health } = useSite();
  const theme = useChartTheme();

  const years = useMemo(() => coverageByYear(health.coverage), [health]);
  const tests = useMemo(() => testSummary(health.tests), [health]);
  const byModel = useMemo(() => testsByModel(health.tests), [health]);
  const reach = useMemo(() => reachGroups(health.reach), [health]);
  const chart = useMemo(() => coverageByYearChart(years, theme), [years, theme]);

  const quarters = years.reduce((sum, y) => sum + y.total, 0);
  const tierOne = years.reduce((sum, y) => sum + y.counts['1'], 0);
  const resolved = quarters - years.reduce((sum, y) => sum + y.counts.none, 0);
  const gap = [...reach.no_registered_securities, ...reach.foreign_banking_organisation];

  return (
    <>
      <PageHeader
        eyebrow="Data health"
        title="What the pipeline holds, and how much to trust it"
        lede="Every test the warehouse runs and its last result, how much of the panel resolves at each comparability tier, when each source was loaded, and what EDGAR cannot reach at all."
      />

      <Section
        id="tests"
        eyebrow="Tests"
        title={
          tests.failed.length === 0 ? 'Every test passes or warns by design' : 'Tests are failing'
        }
        intro={
          <p>
            The outcome of every dbt test at the last build behind this site. A test that stops the
            build fails on anything it finds; one that warns flags rows the analysis carries as open
            findings, in the{' '}
            <Link to={`${METHODOLOGY}#10-open-data-quality-findings`}>
              methodology’s section 10
            </Link>
            .
          </p>
        }
      >
        <div className="inline-stats">
          <Stat value={tests.total} label="tests" />
          <Stat value={tests.passed} label="pass" />
          <Stat value={tests.warned.length} label="warn, by design" />
          <Stat value={tests.failed.length} label="fail" />
        </div>
        <ul className="limits">
          {[...tests.failed, ...tests.warned].map((t) => (
            <li key={t.test_name}>
              <strong>{t.test_name}</strong>, {String(t.failures ?? 0)} rows.{' '}
              {WARNING_NOTES[t.test_name] ?? t.message ?? ''}
            </li>
          ))}
        </ul>
        <DataTable
          rows={byModel}
          columns={TEST_COLUMNS}
          rowKey={(m) => m.model}
          caption="Tests by the model they read; a test reading two models counts under both"
        />
      </Section>

      <Section
        tint
        id="coverage"
        eyebrow="Coverage"
        title="How much of the panel resolves, and how precisely"
        intro={
          <p>
            Each bank-quarter’s cost of deposits is computed at the most precise tier its filings
            support. Tier 1 divides deposit interest expense by interest-bearing deposits; tier 2 by
            total deposits; tier 3 reconstructs the expense from its parts; tier X failed that
            reconstruction. Of {count(quarters)} calendar bank-quarters,{' '}
            {percent(resolved / quarters, 0)} resolve a cost and {percent(tierOne / quarters, 0)}{' '}
            resolve it at tier 1.
          </p>
        }
      >
        <ChartCard
          built={chart}
          height={360}
          label="Stacked bars of bank-quarters by comparability tier for each year"
        />
      </Section>

      <Section
        id="sources"
        eyebrow="Pipeline"
        title="Sources and when they were loaded"
        intro={
          <p>
            Each source is dated by its newest data, as its dbt freshness check is. The age shown is
            at the load, not today: the site is built from an export committed after the build. The
            FFIEC Call Report items cover a fixed set of quarters, downloaded by hand to measure one
            error. A run without the archives loads the committed extract of the rows the warehouse
            reads, so their row count depends on which was loaded.
          </p>
        }
      >
        <DataTable
          rows={health.sources}
          columns={SOURCE_COLUMNS}
          rowKey={(s) => s.source}
          caption="Each raw source with its last load and the span of data it holds"
        />
      </Section>

      <Section
        tint
        id="gap"
        eyebrow="Survivorship"
        title="What EDGAR cannot reach"
        intro={
          <p>
            Against the largest fifty US depository groups ranked on FDIC data rather than on EDGAR,{' '}
            {reach.reachable.length} file with the SEC. The rest are outside the universe for one of
            two reasons, both counted here as specification 4 requires.
          </p>
        }
      >
        <div className="inline-stats">
          <Stat value={reach.reachable.length} label="reachable in EDGAR" />
          <Stat value={reach.no_registered_securities.length} label="no registered securities" />
          <Stat
            value={reach.foreign_banking_organisation.length}
            label="foreign banking organisations"
          />
        </div>
        <ul className="limits">
          {gap.map((r) => (
            <li key={r.rank}>
              <strong>{r.institution}</strong>, {dollars(r.insured_deposits)} of insured deposits.{' '}
              {r.coverage === 'no_registered_securities'
                ? 'No registered securities, so no 10-K.'
                : (r.note ?? 'A foreign bank, outside the scope of US bank holding companies.')}
            </li>
          ))}
        </ul>
        <p className="muted">
          First Republic and Signature, which failed, are recovered from their Call Reports into the
          survivorship comparison of the{' '}
          <Link to="/persistence#survivorship">persistence case study</Link>.
        </p>
      </Section>
    </>
  );
}
