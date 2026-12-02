import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';

describe('KPI labels', () => {
  it('binds every KPI label to its value element instead of the tile position', () => {
    const main = readFileSync(new URL('../src/main.js', import.meta.url), 'utf8');
    expect(main).not.toMatch(/\.kpis article:nth-child\(\d\) \.metric-line/);
    for (const [id, key] of [['kpiRed', 'kpi_red_sub'], ['kpiSpcPrep', 'kpi_spc_prep_sub'], ['kpiViolet', 'kpi_violet_sub']]) {
      expect(main).toContain(`["${id}", "${key}"`);
    }
  });
});
