import { describe, expect, it } from 'vitest';

import { signed } from '../data/format';
import { countUpValue } from './ui';

describe('countUpValue', () => {
  it('runs from zero to the value', () => {
    expect(countUpValue(0.59, 0, 1200)).toBe(0);
    expect(countUpValue(0.59, 1200, 1200)).toBeCloseTo(0.59);
    expect(countUpValue(0.59, 5000, 1200)).toBeCloseTo(0.59);
  });

  it('holds at zero for a frame that began before the count did', () => {
    // The overview headline read -0.00 for its first frame.
    const first = countUpValue(0.59, -8, 1200);
    expect(first).toBe(0);
    expect(signed(first)).toBe('+0.00');
  });
});
