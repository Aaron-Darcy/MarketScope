import type { CoverageTier, CoverageYear } from '../data/health';
import { TIER_LABELS, type TierLabel } from '../data/model';
import { baseOption, itemTooltip, tooltipBase, tooltipHtml, valueY } from './base';
import { withNarrow, type Built } from './shared';
import type { ChartTheme } from './theme';

const TIER_OF: Readonly<Record<TierLabel, CoverageTier>> = {
  'Tier 1': '1',
  'Tier 2': '2',
  'Tier 3': '3',
  'Tier X': 'X',
  'Balance only': 'none',
};

/** Bank-quarters each year, stacked by the comparability tier their cost resolves at. */
export function coverageByYearChart(years: readonly CoverageYear[], theme: ChartTheme): Built {
  return {
    option: withNarrow(
      {
        ...baseOption(theme),
        grid: { left: 52, right: 16, top: 40, bottom: 32 },
        legend: {
          top: 0,
          left: 0,
          icon: 'rect',
          itemWidth: 12,
          itemHeight: 12,
          textStyle: { color: theme.secondary, fontSize: 12 },
          data: [...TIER_LABELS],
        },
        tooltip: {
          ...tooltipBase(theme),
          trigger: 'item',
          formatter: itemTooltip((_s, i) => {
            const year = years[i];
            return year
              ? tooltipHtml(
                  String(year.year),
                  TIER_LABELS.map((label) => ({
                    label: label.toLowerCase(),
                    value: String(year.counts[TIER_OF[label]]),
                    color: theme.tiers[label],
                  })),
                  `${String(year.total)} bank-quarters`,
                )
              : null;
          }),
        },
        xAxis: {
          type: 'category',
          data: years.map((y) => String(y.year)),
          axisTick: { show: false },
          axisLine: { lineStyle: { color: theme.axis } },
          axisLabel: { color: theme.muted, hideOverlap: true },
        },
        yAxis: valueY(theme, { name: 'Bank-quarters', gap: 38 }),
        series: TIER_LABELS.map((label) => ({
          name: label,
          type: 'bar' as const,
          stack: 'quarters',
          itemStyle: { color: theme.tiers[label], borderColor: theme.surface, borderWidth: 1 },
          data: years.map((y) => y.counts[TIER_OF[label]]),
        })),
      },
      { grid: { left: 44, top: 60 } },
    ),
  };
}
