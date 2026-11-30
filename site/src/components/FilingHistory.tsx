import { useMemo, useState } from 'react';

import { useChartTheme } from '../app/theme';
import { bankFilingDays } from '../charts/filing';
import { filingHistory, verdictLabel, type HistoryRow } from '../data/filings';
import { longDate, quarterLabel } from '../data/format';
import type { Bank } from '../data/model';
import { DataTable, type Column } from './DataTable';
import { Icon } from './Icon';
import { filingUrl } from './links';
import { ChartCard } from './ChartCard';
import { Segmented, Stat } from './ui';

const SIGNAL_NAMES: Readonly<Record<string, string>> = {
  T: 'deadline',
  A: 'amended',
  R: 'restated',
  D: 'late for the bank',
};

type Scope = 'notable' | 'all';

function columns(bank: Bank): readonly Column<HistoryRow>[] {
  return [
    {
      key: 'period',
      title: 'Report',
      render: ({ filing }) => `${filing.report_type} for ${quarterLabel(filing.period_end)}`,
      sortValue: ({ filing }) => filing.period_end,
    },
    {
      key: 'filed',
      title: 'Filed',
      render: ({ filing }) =>
        filing.filing_date === null ? (
          'Never'
        ) : filing.accession_number === null ? (
          longDate(filing.filing_date)
        ) : (
          <a href={filingUrl(bank.cik, filing.accession_number)} className="text-link">
            {longDate(filing.filing_date)} <Icon name="external" size={12} />
          </a>
        ),
      sortValue: ({ filing }) => filing.filing_date,
    },
    {
      key: 'days',
      title: 'Days',
      align: 'right',
      render: ({ filing }) => filing.days_after_period ?? '–',
      sortValue: ({ filing }) => filing.days_after_period,
    },
    { key: 'verdict', title: 'Against its deadline', render: ({ filing }) => verdictLabel(filing) },
    {
      key: 'signals',
      title: 'Signals',
      render: ({ filing, signals }) =>
        [
          ...signals.map((s) => SIGNAL_NAMES[s] ?? s),
          ...(filing.amendments > 1 ? [`${String(filing.amendments)} amendments`] : []),
        ].join(', ') || '–',
    },
  ];
}

/** A bank's periodic reports since 2009, judged against their deadlines (specification 8). */
export function FilingHistory({ bank }: { readonly bank: Bank }) {
  const theme = useChartTheme();
  const history = useMemo(() => filingHistory(bank), [bank]);
  const notable = history.filter((row) => row.notable);
  const [scope, setScope] = useState<Scope>(notable.length > 0 ? 'notable' : 'all');
  const chart = useMemo(() => bankFilingDays(history, theme), [history, theme]);

  const judged = history.filter((row) => row.filing.verdict !== null);
  const onTime = judged.filter((row) => row.filing.verdict === 'on_time').length;
  const amended = history.filter((row) => row.filing.amendments > 0).length;

  if (history.length === 0) {
    return <p className="muted">This bank filed no periodic report from 2009.</p>;
  }
  return (
    <>
      <div className="inline-stats">
        <Stat value={history.length} label="reports from 2009" />
        <Stat value={`${String(onTime)} of ${String(judged.length)}`} label="judged on time" />
        <Stat value={amended} label="amended" />
        <Stat value={bank.signals.length} label="filing signals" />
      </div>
      <ChartCard
        built={chart}
        height={320}
        label={`Days from each period end to ${bank.name}'s report, since 2009`}
      />
      <div className="table-toolbar">
        <Segmented
          label="Which reports"
          value={scope}
          options={[
            ['notable', `Notable (${String(notable.length)})`],
            ['all', `All (${String(history.length)})`],
          ]}
          onChange={setScope}
        />
      </div>
      <DataTable
        rows={scope === 'notable' ? notable : history}
        columns={columns(bank)}
        rowKey={({ filing }) => `${filing.report_type}-${filing.period_end}`}
        caption={`${bank.name}'s periodic reports since 2009`}
      />
    </>
  );
}
