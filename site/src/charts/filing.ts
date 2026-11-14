import {
  daysBetween,
  isBreach,
  verdictLabel,
  type FilingPoint,
  type HistoryRow,
} from '../data/filings';
import { pValue, quarterLabel } from '../data/format';
import type { FilingResult } from '../data/model';
import { baseOption, itemTooltip, legend, tooltipBase, tooltipHtml, valueX, valueY } from './base';
import { withNarrow, type Built } from './shared';
import type { ChartTheme } from './theme';

function yearFraction(iso: string): number {
  const year = Number(iso.slice(0, 4));
  const month = Number(iso.slice(5, 7));
  return year + (month - 0.5) / 12;
}

/**
 * Days from each quarter's end to its 10-Q, with the deadline each filer was held to. The
 * breaches are drawn over the rest so a few dozen are not lost among three thousand.
 */
export function filingDays(points: readonly FilingPoint[], theme: ChartTheme): Built {
  const onTime = points.filter((p) => p.verdict === 'on_time');
  const breached = points.filter((p) => p.verdict !== 'on_time');
  const series = [onTime, breached];
  const jitter = (p: FilingPoint) => ((p.bank.cik * 7919) % 100) / 100 / 6 - 1 / 12;

  return {
    option: withNarrow(
      {
        ...baseOption(theme),
        grid: { left: 56, right: 20, top: 16, bottom: 72 },
        legend: legend(theme, ['Filed by its deadline', 'Deadline missed']),
        tooltip: {
          ...tooltipBase(theme),
          trigger: 'item',
          formatter: itemTooltip((s, i) => {
            const p = series[s]?.[i];
            return p
              ? tooltipHtml(`${p.bank.name}, ${quarterLabel(p.period)}`, [
                  { label: 'days after the quarter', value: String(p.days) },
                  { label: 'days allowed', value: String(p.deadlineDays) },
                ])
              : null;
          }),
        },
        xAxis: valueX(theme, {
          min: 2009,
          max: 2027,
          format: (v: number) => String(v),
        }),
        yAxis: valueY(theme, { name: 'Days from quarter end to 10-Q', min: 20, gap: 40 }),
        series: [
          {
            name: 'Filed by its deadline',
            type: 'scatter',
            symbolSize: 4,
            itemStyle: { color: theme.blue, opacity: 0.35 },
            data: onTime.map((p) => [yearFraction(p.period) + jitter(p), p.days]),
            cursor: 'pointer',
            markLine: {
              silent: true,
              symbol: 'none',
              lineStyle: { color: theme.secondary, type: 'dashed', width: 1 },
              label: { color: theme.secondary, fontSize: 11 },
              data: [
                // The two lines are five days apart, so their labels sit at opposite ends.
                {
                  yAxis: 40,
                  label: { formatter: '40 days: most filers', position: 'insideStartBottom' },
                },
                {
                  yAxis: 45,
                  label: { formatter: '45 days: no listed equity', position: 'insideEndTop' },
                },
              ],
            },
          },
          {
            name: 'Deadline missed',
            type: 'scatter',
            symbolSize: 9,
            itemStyle: { color: theme.orange, borderColor: theme.surface, borderWidth: 1.5 },
            data: breached.map((p) => [yearFraction(p.period) + jitter(p), p.days]),
            cursor: 'pointer',
            z: 3,
          },
        ],
      },
      { grid: { left: 44, right: 8 } },
    ),
    bankAt: (s, i) => series[s]?.[i]?.bank,
  };
}

/** Each sample's statistic with its interval over members, against 0.5 for no information. */
export function filingForest(results: readonly FilingResult[], theme: ChartTheme): Built {
  return {
    option: withNarrow(
      {
        ...baseOption(theme),
        grid: { left: 200, right: 32, top: 12, bottom: 48 },
        tooltip: {
          ...tooltipBase(theme),
          trigger: 'item',
          formatter: itemTooltip((_s, i) => {
            const r = results[i];
            return r
              ? tooltipHtml(
                  r.label,
                  [
                    { label: 'P(fares worse)', value: r.statistic.toFixed(3) },
                    {
                      label: '95% interval over banks',
                      value: `${r.interval_low.toFixed(2)} to ${r.interval_high.toFixed(2)}`,
                    },
                    { label: 'one-sided p', value: pValue(r.p_value) },
                    { label: 'quarters signalled', value: String(r.signalled) },
                  ],
                  r.description,
                )
              : null;
          }),
        },
        xAxis: valueX(theme, {
          name: 'Chance a signalled quarter is followed by weaker deposit growth',
          min: 0.3,
          max: 0.9,
          gap: 28,
        }),
        yAxis: {
          type: 'category',
          inverse: true,
          data: results.map((r) => `${r.label}  (${String(r.signalled)})`),
          axisLabel: { color: theme.ink, fontSize: 12 },
          axisTick: { show: false },
          axisLine: { show: false },
        },
        series: [
          {
            type: 'custom',
            silent: true,
            renderItem: (params, api) => {
              const index = params.dataIndex;
              const from = api.coord([api.value(0), index]);
              const to = api.coord([api.value(1), index]);
              return {
                type: 'line',
                shape: { x1: from[0], y1: from[1], x2: to[0], y2: to[1] },
                style: {
                  stroke: index === 0 ? theme.blue : theme.grey,
                  lineWidth: 3,
                  lineCap: 'round',
                },
              };
            },
            encode: { x: [0, 1], y: 2 },
            data: results.map((r, i) => [r.interval_low, r.interval_high, i]),
            z: 1,
          },
          {
            type: 'scatter',
            symbolSize: 14,
            data: results.map((r, i) => ({
              value: [r.statistic, i],
              itemStyle: {
                color: i === 0 ? theme.blue : theme.aqua,
                borderColor: theme.surface,
                borderWidth: 2,
              },
            })),
            label: {
              show: true,
              position: 'top',
              color: theme.ink,
              fontSize: 11,
              formatter: ({ dataIndex }) => results[dataIndex]?.statistic.toFixed(2) ?? '',
            },
            markLine: {
              silent: true,
              symbol: 'none',
              label: { show: false },
              lineStyle: { color: theme.secondary, type: 'solid', width: 1 },
              data: [{ xAxis: 0.5 }],
            },
            z: 2,
          },
        ],
      },
      { grid: { left: 150, right: 12 }, yAxis: { axisLabel: { fontSize: 11 } } },
    ),
  };
}

/** One bank's days from period end to each report, its deadline beneath, breaches marked. */
export function bankFilingDays(rows: readonly HistoryRow[], theme: ChartTheme): Built {
  const filed = [...rows]
    .filter((row) => row.filing.days_after_period !== null)
    .sort((a, b) => a.filing.period_end.localeCompare(b.filing.period_end));
  const series = (type: string, breached: boolean) =>
    filed.filter((row) => row.filing.report_type === type && isBreach(row.filing) === breached);
  const groups = [
    series('10-Q', false),
    series('10-K', false),
    [...series('10-Q', true), ...series('10-K', true)],
  ];
  const names = ['10-Q', '10-K', 'Deadline missed'];
  const colours = [theme.blue, theme.aqua, theme.orange];

  return {
    option: withNarrow(
      {
        ...baseOption(theme),
        grid: { left: 56, right: 20, top: 16, bottom: 72 },
        legend: legend(theme, names),
        tooltip: {
          ...tooltipBase(theme),
          trigger: 'item',
          formatter: itemTooltip((s, i) => {
            const row = groups[s]?.[i];
            if (!row) return null;
            const { filing } = row;
            const lines = [
              { label: 'days after the period', value: String(filing.days_after_period) },
            ];
            if (filing.deadline !== null) {
              lines.push({
                label: 'days allowed',
                value: String(daysBetween(filing.period_end, filing.deadline)),
              });
            }
            return tooltipHtml(
              `${filing.report_type} for ${quarterLabel(filing.period_end)}`,
              lines,
              verdictLabel(filing),
            );
          }),
        },
        xAxis: valueX(theme, { min: 2009, max: 2027, format: (v: number) => String(v) }),
        yAxis: valueY(theme, { name: 'Days from period end', min: 20, gap: 40 }),
        series: groups.map((group, index) => ({
          name: names[index],
          type: 'scatter' as const,
          symbolSize: index === 2 ? 10 : 7,
          itemStyle: {
            color: colours[index],
            borderColor: theme.surface,
            borderWidth: index === 2 ? 1.5 : 0,
          },
          data: group.map((row) => [
            yearFraction(row.filing.period_end),
            row.filing.days_after_period ?? 0,
          ]),
          z: index === 2 ? 3 : 2,
        })),
      },
      { grid: { left: 44, right: 8 } },
    ),
  };
}
