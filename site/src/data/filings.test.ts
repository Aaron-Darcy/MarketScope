import { readFile } from 'node:fs/promises';

import { beforeAll, describe, expect, it } from 'vitest';

import {
  daysBetween,
  filingHistory,
  isBreach,
  quarterlyFilingPoints,
  signalsOfKind,
  timelinessSummary,
  verdictLabel,
} from './filings';
import { buildSite, ModelError, type Bank, type Site } from './model';
import { readTables } from './parquet';
import type { FilingRow, SignalRow } from './tables';

const BASE: FilingRow = {
  cik: 1,
  report_type: '10-Q',
  period_end: '2023-03-31',
  accession_number: 'a',
  filing_date: '2023-05-05',
  days_after_period: 35,
  filer_category: 'large_accelerated',
  deadline: '2023-05-10',
  verdict: 'on_time',
  days_past_deadline: -5,
  notice_filing_date: null,
  amendments: 0,
  first_amendment_date: null,
  unjudged_reason: null,
  is_last_report: false,
};

describe('verdictLabel', () => {
  it('names a verdict or the reason there is none', () => {
    expect(verdictLabel(BASE)).toBe('On time');
    expect(verdictLabel({ ...BASE, verdict: null, unjudged_reason: 'period_misdated' })).toBe(
      'Period misdated in EDGAR',
    );
  });

  it('refuses a verdict or a reason the site does not describe', () => {
    expect(() => verdictLabel({ ...BASE, verdict: 'early' })).toThrow(ModelError);
    expect(() => verdictLabel({ ...BASE, verdict: null, unjudged_reason: null })).toThrow(
      'neither a verdict nor a reason',
    );
  });
});

describe('isBreach', () => {
  it('counts an extension and a report never filed, not an unjudged one', () => {
    expect(isBreach(BASE)).toBe(false);
    expect(isBreach({ ...BASE, verdict: 'within_extension' })).toBe(true);
    expect(isBreach({ ...BASE, verdict: 'not_filed' })).toBe(true);
    expect(isBreach({ ...BASE, verdict: null, unjudged_reason: 'before_rules' })).toBe(false);
  });
});

describe('daysBetween', () => {
  it('counts calendar days', () => {
    expect(daysBetween('2023-03-31', '2023-05-10')).toBe(40);
    expect(daysBetween('2019-12-31', '2020-03-02')).toBe(62);
  });
});

function signal(kind: string, dated: string, detail: string): SignalRow {
  return {
    cik: 1,
    signal: kind,
    dated,
    quarter: dated,
    detail,
    excess_deposit_growth: 0,
    failed_in_window: false,
    scored: true,
  };
}

describe('filingHistory', () => {
  // Two reports filed the same day, as Santander filed its 2016Q2 10-Q and a 10-K/A for
  // 2015 on 8 December 2016. The amendment is the 10-K's; the delay is the 10-Q's.
  const quarterly: FilingRow = {
    ...BASE,
    period_end: '2016-06-30',
    filing_date: '2016-12-08',
    verdict: 'late',
  };
  const annual: FilingRow = {
    ...BASE,
    report_type: '10-K',
    period_end: '2015-12-31',
    filing_date: '2016-04-14',
    amendments: 1,
    first_amendment_date: '2016-12-08',
  };
  const bank = {
    filings: [quarterly, annual],
    signals: [
      signal('A', '2016-12-08', '10-K for 2015-12-31'),
      signal('D', '2016-12-08', '10-Q for 2016-06-30'),
      signal('R', '2016-12-08', 'NetIncomeLoss'),
    ],
  } as unknown as Bank;

  it('reads breaches and amendments from the report itself', () => {
    const [q, k] = filingHistory(bank);
    expect(q?.signals).toEqual(['T', 'R', 'D']);
    expect(k?.signals).toEqual(['A']);
  });

  it('leaves a report with no signal out of the notable ones', () => {
    const quiet = { filings: [BASE], signals: [] } as unknown as Bank;
    expect(filingHistory(quiet).map((row) => row.notable)).toEqual([false]);
  });
});

describe('the committed export', () => {
  let site: Site;

  beforeAll(async () => {
    const tables = await readTables(async (table) => {
      const bytes = await readFile(new URL(`../../../data/site/${table}.parquet`, import.meta.url));
      return bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.byteLength);
    });
    site = buildSite(tables);
  });

  it('reproduces the timeliness counts methodology 6.2 reports', () => {
    const summary = timelinessSummary(site.filings);
    expect(summary.reports).toBe(5760);
    expect(summary.judged).toBe(3025);
    expect(summary.counts).toEqual({ on_time: 3004, within_extension: 16, late: 4, not_filed: 1 });
  });

  it('places every judged quarterly report against its deadline', () => {
    const points = quarterlyFilingPoints(site.banks);
    expect(points.every((p) => p.deadlineDays >= 40 && p.deadlineDays <= 48)).toBe(true);
    expect(points.filter((p) => p.days > p.deadlineDays).length).toBeGreaterThan(0);
  });

  it('lists the deadline breaches newest first', () => {
    const breaches = signalsOfKind(site.banks, 'T');
    expect(breaches).toHaveLength(21);
    expect(breaches[0]?.bank.name).toMatch(/Flagstar/);
  });

  it('gives a bank its reports from 2009 with the signals they carry', () => {
    const santander = site.banks.find((bank) => bank.name.startsWith('Santander'));
    if (!santander) throw new Error('no Santander');
    const history = filingHistory(santander);
    expect(history.every((row) => row.filing.period_end >= '2009-01-01')).toBe(true);
    const periods = history.map((row) => row.filing.period_end);
    expect(periods).toEqual([...periods].sort().reverse());
    const late = history.find((row) => row.filing.period_end === '2016-06-30');
    expect(late?.filing.verdict).toBe('late');
    expect(late?.notable).toBe(true);
    expect(late?.signals).toContain('T');
  });
});
