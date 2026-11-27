import { useMemo } from 'react';
import { Link, useNavigate } from 'react-router';

import { useSite } from '../app/site';
import { useChartTheme } from '../app/theme';
import { filingDays, filingForest } from '../charts/filing';
import { DataTable, type Column } from '../components/DataTable';
import { Icon } from '../components/Icon';
import { METHODOLOGY, REPOSITORY } from '../components/links';
import { ChartCard, PageHeader, Stat, useDocumentTitle } from '../components/ui';
import {
  quarterlyFilingPoints,
  signalsOfKind,
  timelinessSummary,
  type SignalEvent,
} from '../data/filings';
import { count, longDate, percent, pValue } from '../data/format';

const CONTENTS = [
  ['deadlines', 'Deadlines'],
  ['plan', 'The plan'],
  ['result', 'The result'],
  ['signals', 'Each signal'],
  ['breaches', 'The breaches'],
  ['limits', 'What it cannot see'],
] as const;

const BREACH_TEXT: Readonly<Record<string, string>> = {
  within_extension: 'Within its extension',
  late: 'Late',
  not_filed: 'Never filed',
};

function growth(event: SignalEvent): string {
  const { signal } = event;
  if (signal.failed_in_window) return 'Failed';
  if (!signal.scored || signal.excess_deposit_growth === null) return 'Not scored';
  const value = Math.expm1(signal.excess_deposit_growth);
  return `${value < 0 ? '−' : '+'}${percent(Math.abs(value), 1)}`;
}

const BREACH_COLUMNS: readonly Column<SignalEvent>[] = [
  { key: 'bank', title: 'Bank', render: (e) => e.bank.name, sortValue: (e) => e.bank.name },
  {
    key: 'dated',
    title: 'Made public',
    render: (e) => longDate(e.signal.dated),
    sortValue: (e) => e.signal.dated,
  },
  {
    key: 'verdict',
    title: 'Report',
    render: (e) => BREACH_TEXT[e.signal.detail] ?? e.signal.detail,
  },
  {
    key: 'growth',
    title: 'Deposits next year, against the median bank',
    align: 'right',
    render: growth,
    sortValue: (e) => (e.signal.scored ? e.signal.excess_deposit_growth : null),
  },
];

export function Filings() {
  useDocumentTitle('Filing behaviour');
  const site = useSite();
  const theme = useChartTheme();
  const navigate = useNavigate();
  const primary = site.filingPrimary;
  const breachSample = site.filingResults.find((r) => r.sample === 'T');

  const timeliness = useMemo(() => timelinessSummary(site.filings), [site]);
  const points = useMemo(() => quarterlyFilingPoints(site.banks), [site]);
  const breaches = useMemo(() => signalsOfKind(site.banks, 'T'), [site]);
  const unscored = breaches.filter((e) => !e.signal.scored);

  const days = useMemo(() => filingDays(points, theme), [points, theme]);
  const forest = useMemo(() => filingForest(site.filingResults, theme), [site, theme]);
  const missed =
    timeliness.counts.within_extension + timeliness.counts.late + timeliness.counts.not_filed;

  return (
    <>
      <PageHeader
        eyebrow="Case study"
        title="Filing behaviour"
        lede="Whether a bank that files late, amends a report or restates its figures goes on to lose deposits. A secondary question, reported beneath the persistence result."
      />

      <div className="container article-layout">
        <nav className="toc" aria-label="On this page">
          <div className="eyebrow">On this page</div>
          {CONTENTS.map(([id, label]) => (
            <a key={id} href={`#${id}`}>
              {label}
            </a>
          ))}
        </nav>

        <article className="article">
          <p className="article-lede">
            Every bank in the study files a 10-Q each quarter and a 10-K each year, by a deadline
            set by its size. A few miss it, more amend a report after filing it, and many restate a
            figure they published before. Each of these is public the day it happens. The question
            is whether any of them comes before a bank’s depositors leave.
          </p>

          <h2 id="deadlines">Almost every report arrives on time</h2>
          <div className="inline-stats">
            <Stat value={count(timeliness.judged)} label="reports judged since 2009" />
            <Stat
              value={percent(timeliness.counts.on_time / timeliness.judged, 1)}
              label="on time"
            />
            <Stat value={missed} label="deadlines missed" />
            <Stat value={timeliness.counts.not_filed} label="announced late, never filed" />
          </div>
          <p>
            A 10-Q is due 40 days after the quarter for a listed bank and 45 for one that files
            against debt alone, which is set by the public float each 10-K reports. A notice on Form
            12b-25 buys five more days. Each dot is a 10-Q; select one to open its bank.
          </p>
          <ChartCard
            built={days}
            height={380}
            label="Scatter of days from quarter end to each 10-Q since 2009, with missed deadlines highlighted"
          />

          <h2 id="plan">The plan, fixed before the result</h2>
          <p>
            Written down on 8 November 2026, before any outcome was computed (
            <a href={`${REPOSITORY}/blob/main/docs/decisions.md`}>decision 0049</a>).
          </p>
          <div className="plan-grid">
            <div className="card plan-card">
              <h3>Signals</h3>
              <p>
                A deadline missed; a report amended; a published net income, total assets, equity or
                deposit figure restated by 1 percent or more; a report filed a week later than the
                bank’s own habit. Each dated by the filing that made it public.
              </p>
            </div>
            <div className="card plan-card">
              <h3>Outcome and test</h3>
              <p>
                Deposit growth over the following year against the median bank, a failure counting
                worst. The chance a signalled quarter does worse than an unsignalled one, judged by
                a permutation test within each calendar quarter, seed 20261108.
              </p>
            </div>
          </div>

          <h2 id="result">The result: shown, weakly</h2>
          <div className="result-banner">
            <div className="result-number">{primary.statistic.toFixed(2)}</div>
            <div>
              <p>
                Chance that a quarter with any signal is followed by weaker deposit growth than one
                without, across {count(primary.member_quarters)} bank-quarters, {primary.signalled}{' '}
                of them signalled. One-sided p {pValue(primary.p_value)}; 0.5 would mean the signals
                carry nothing.
              </p>
              <div className={primary.shown ? 'verdict verdict-yes' : 'verdict verdict-no'}>
                <Icon name={primary.shown ? 'check' : 'cross'} size={16} />
                {primary.shown
                  ? 'Shown by the rule fixed in advance'
                  : 'Not shown by the rule fixed in advance'}
              </div>
            </div>
          </div>
          <p>
            Shown, and weak. Fifty-three pairs in a hundred rather than fifty. The interval from
            redrawing whole banks runs {primary.interval_low.toFixed(2)} to{' '}
            {primary.interval_high.toFixed(2)} and takes in 0.5: the result leans on which banks are
            in the sample. Both figures are reported because the plan named the permutation test as
            the judge, and calling it not shown after seeing the interval would change the rule
            after the fact (<a href={`${REPOSITORY}/blob/main/docs/decisions.md`}>decision 0050</a>
            ).
          </p>

          <h2 id="signals">Which signal carries it</h2>
          <ChartCard
            built={forest}
            height={300}
            label="Each filing signal's chance of weaker deposit growth with its interval over banks"
          />
          {breachSample && (
            <p>
              A missed deadline is the plainest signal and the strongest: weaker growth followed in{' '}
              {Math.round(breachSample.statistic * 100)} pairs in a hundred, on{' '}
              {breachSample.signalled} quarters at {breachSample.members_signalled} banks, with an
              interval that stays above 0.5. Amendments and restatements lean the same way and do
              not clear the bar alone. Filing late for the bank, but inside the deadline, carries
              nothing measurable. With four signals tested, one clearing the bar is expected by
              chance, so none is claimed on its own.
            </p>
          )}

          <h2 id="breaches">Every missed deadline</h2>
          <DataTable
            rows={breaches}
            columns={BREACH_COLUMNS}
            rowKey={(e) => `${String(e.bank.cik)}-${e.signal.dated}`}
            onRowClick={(e) => void navigate(`/banks/${String(e.bank.cik)}`)}
            caption="Every deadline missed since 2009, with deposit growth over the following year against the median bank"
          />

          <h2 id="limits">What it cannot see</h2>
          <ul className="limits">
            <li>
              The cases the question was written for. {unscored.map((e) => e.bank.name).join(', ')}{' '}
              missed deadlines and then failed or merged before a year had passed, so there is no
              deposit balance to measure them by.
            </li>
            <li>
              Any deterioration other than deposits. Earnings, capital and credit quality are not
              resolved in the warehouse.
            </li>
            <li>
              The content of an amendment. One that only adds the information a proxy statement
              would have carried counts the same as one that corrects the accounts.
            </li>
            <li>
              Anything about failure or distress, which the study does not predict. The{' '}
              <Link to={`${METHODOLOGY}#62-filing-behaviour`}>methodology</Link> gives the method
              and every limitation.
            </li>
          </ul>
        </article>
      </div>
    </>
  );
}
