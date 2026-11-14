import { ModelError, type Bank } from './model';
import type { FilingRow, SignalRow } from './tables';

export type Verdict = 'on_time' | 'within_extension' | 'late' | 'not_filed';

const VERDICT_LABELS: Readonly<Record<Verdict, string>> = {
  on_time: 'On time',
  within_extension: 'Within a 12b-25 extension',
  late: 'Late',
  not_filed: 'Announced late, never filed',
};

const UNJUDGED_LABELS: Readonly<Record<string, string>> = {
  before_rules: 'Before the current deadlines',
  no_category: 'No public float to set the deadline',
  period_misdated: 'Period misdated in EDGAR',
  transition_report: 'Transition report',
};

function isVerdict(value: string): value is Verdict {
  return value in VERDICT_LABELS;
}

/** A filing's verdict as a reader would say it, or why it has none. */
export function verdictLabel(filing: FilingRow): string {
  if (filing.verdict !== null) {
    if (!isVerdict(filing.verdict)) throw new ModelError(`unknown verdict ${filing.verdict}`);
    return VERDICT_LABELS[filing.verdict];
  }
  const reason =
    filing.unjudged_reason === null ? undefined : UNJUDGED_LABELS[filing.unjudged_reason];
  if (reason === undefined) {
    throw new ModelError(`a filing for ${filing.period_end} has neither a verdict nor a reason`);
  }
  return reason;
}

export function isBreach(filing: FilingRow): boolean {
  return filing.verdict !== null && filing.verdict !== 'on_time';
}

export interface Timeliness {
  readonly reports: number;
  readonly judged: number;
  readonly counts: Readonly<Record<Verdict, number>>;
}

export function timelinessSummary(filings: readonly FilingRow[]): Timeliness {
  const counts: Record<Verdict, number> = {
    on_time: 0,
    within_extension: 0,
    late: 0,
    not_filed: 0,
  };
  for (const filing of filings) {
    if (filing.verdict === null) continue;
    if (!isVerdict(filing.verdict)) throw new ModelError(`unknown verdict ${filing.verdict}`);
    counts[filing.verdict] += 1;
  }
  const judged = Object.values(counts).reduce((total, n) => total + n, 0);
  return { reports: filings.length, judged, counts };
}

export interface FilingPoint {
  readonly bank: Bank;
  readonly period: string;
  readonly days: number;
  readonly deadlineDays: number;
  readonly verdict: Verdict;
}

/** Every judged 10-Q that was filed, with the days it took and the days it was allowed. */
export function quarterlyFilingPoints(banks: readonly Bank[]): FilingPoint[] {
  const points: FilingPoint[] = [];
  for (const bank of banks) {
    for (const filing of bank.filings) {
      if (filing.report_type !== '10-Q') continue;
      const { verdict, days_after_period: days, deadline } = filing;
      if (verdict === null || days === null || deadline === null) continue;
      if (!isVerdict(verdict)) throw new ModelError(`unknown verdict ${verdict}`);
      points.push({
        bank,
        period: filing.period_end,
        days,
        deadlineDays: daysBetween(filing.period_end, deadline),
        verdict,
      });
    }
  }
  return points;
}

export function daysBetween(from: string, to: string): number {
  return Math.round((Date.parse(to) - Date.parse(from)) / 86_400_000);
}

export interface SignalEvent {
  readonly bank: Bank;
  readonly signal: SignalRow;
}

/** Every signal of one kind across banks, newest first. */
export function signalsOfKind(banks: readonly Bank[], kind: string): SignalEvent[] {
  return banks
    .flatMap((bank) =>
      bank.signals.filter((signal) => signal.signal === kind).map((signal) => ({ bank, signal })),
    )
    .sort((a, b) => b.signal.dated.localeCompare(a.signal.dated));
}

/** From the first XBRL filings, the period the filing behaviour study begins. */
export const HISTORY_FROM = '2009-01-01';

export interface HistoryRow {
  readonly filing: FilingRow;
  /** Missed its deadline, was amended, or carries a signal of specification 6.2. */
  readonly notable: boolean;
  readonly signals: readonly string[];
}

/**
 * A bank's reports from 2009, newest first. A breach and an amendment are read from the
 * report itself, and a late filing for the bank from the report its signal names. A
 * restatement belongs to the filing that made it, so it is matched on the day the report
 * was filed.
 */
export function filingHistory(bank: Bank): HistoryRow[] {
  const restatedOn = new Set(bank.signals.filter((s) => s.signal === 'R').map((s) => s.dated));
  const delayed = new Set(bank.signals.filter((s) => s.signal === 'D').map((s) => s.detail));
  return bank.filings
    .filter((filing) => filing.period_end >= HISTORY_FROM)
    .map((filing) => {
      const restated = filing.filing_date !== null && restatedOn.has(filing.filing_date);
      const signals = [
        ...(isBreach(filing) ? ['T'] : []),
        ...(filing.amendments > 0 ? ['A'] : []),
        ...(restated ? ['R'] : []),
        ...(delayed.has(`${filing.report_type} for ${filing.period_end}`) ? ['D'] : []),
      ];
      return { filing, signals, notable: signals.length > 0 };
    })
    .sort(
      (a, b) =>
        b.filing.period_end.localeCompare(a.filing.period_end) ||
        a.filing.report_type.localeCompare(b.filing.report_type),
    );
}
