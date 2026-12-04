import { describe, it, expect } from 'vitest';
import { periodClass, periodClassRank, periodClassText } from '../src/logic/periodClass.js';

const c = (tic, period, score, color = 'yellow', investigationStatus = 'ACTIVE') => ({ tic, period, evidenceScore: score, color, investigationStatus });

describe('rank within the period class', () => {
  const list = [c(1, 2.0, 80), c(2, 3.0, 70), c(3, 30, 50), c(4, 45, 62), c(5, 40, 90, 'red'), c(6, 20, 99, 'violet'), c(7, 250, 40), c(8, 0.5, 60)];

  it('assigns the classes', () => {
    expect(periodClass(c(0, 0.5)).id).toBe('ultra');
    expect(periodClass(c(0, 5)).id).toBe('short');
    expect(periodClass(c(0, 50)).id).toBe('medium');
    expect(periodClass(c(0, 150)).id).toBe('long');
    expect(periodClass(c(0, null))).toBeNull();
  });

  it('ranks yellow and green candidates by score within their class only', () => {
    expect(periodClassRank(list[3], list)).toMatchObject({ rank: 1, total: 2 });
    expect(periodClassRank(list[2], list)).toMatchObject({ rank: 2, total: 2 });
    expect(periodClassRank(list[0], list)).toMatchObject({ rank: 1, total: 2 });
    expect(periodClassRank(list[6], list)).toMatchObject({ rank: 1, total: 1 });
    expect(periodClassRank(list[4], list)).toBeNull();   // red: not ranked
    expect(periodClassRank(list[5], list)).toBeNull();   // violet: not ranked
    expect(periodClassText(list[3], list)).toContain('Platz 1 von 2');
  });
});
