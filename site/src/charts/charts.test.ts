import { describe, expect, it } from 'vitest';

import { escapeHtml, tooltipHtml } from './base';
import { placement } from './comparison';
import { NARROW_WIDTH, niceBounds, shortYears, withNarrow } from './shared';

describe('tooltips', () => {
  it('escape labels taken from the data', () => {
    expect(escapeHtml(`<img src=x onerror="a">&'`)).toBe(
      '&lt;img src=x onerror=&quot;a&quot;&gt;&amp;&#39;',
    );
    expect(tooltipHtml('M&T <Bank>', [{ label: 'beta', value: '0.5' }])).toContain(
      'M&amp;T &lt;Bank&gt;',
    );
  });
});

describe('placement', () => {
  it('splits banks by how far they moved between quartiles', () => {
    expect(placement(0)).toBe('held');
    expect(placement(-1)).toBe('shifted');
    expect(placement(2)).toBe('moved');
    expect(placement(-3)).toBe('moved');
  });
});

describe('niceBounds', () => {
  it('rounds the range outward to the step', () => {
    const [low, high] = niceBounds([0.23, 0.81]);
    expect(low).toBeCloseTo(0.2);
    expect(high).toBeCloseTo(0.9);
  });
});

describe('narrow layouts', () => {
  it('shorten a cycle to its two-digit closing year', () => {
    expect(shortYears('2015–2019')).toBe('2015–19');
    expect(shortYears('2022–2023')).toBe('2022–23');
  });

  it('leave anything that is not a span of years alone', () => {
    expect(shortYears('2015')).toBe('2015');
    expect(shortYears('calibration')).toBe('calibration');
  });

  it('apply the overrides below the narrow width only', () => {
    const option = withNarrow({ grid: { left: 52 } }, { grid: { left: 40 } });
    expect(option.baseOption).toEqual({ grid: { left: 52 } });
    expect(option.media).toEqual([
      { query: { maxWidth: NARROW_WIDTH }, option: { grid: { left: 40 } } },
    ]);
  });
});
