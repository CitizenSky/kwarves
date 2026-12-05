import { describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';

describe('KPI labels', () => {
  it('binds every KPI label to its value element instead of the tile position', () => {
    const main = readFileSync(new URL('../src/main.js', import.meta.url), 'utf8');
    expect(main).not.toMatch(/\.kpis article:nth-child\(\d\) \.metric-line/);
    for (const [id, key] of [['kpiSpcPrep', 'kpi_spc_prep_sub'], ['kpiViolet', 'kpi_violet_sub'], ['kpiArchive', 'kpi_archive_sub']]) {
      expect(main).toContain(`["${id}", "${key}"`);
    }
  });

  it('counts confirmed planets apart from SPC and explains an empty SPC tile', () => {
    const html = readFileSync(new URL('../index.src.html', import.meta.url), 'utf8');
    const list = readFileSync(new URL('../src/components/candidateList.js', import.meta.url), 'utf8');
    expect(html).toContain('id="kpiArchive"');
    expect(html).toContain('id="kpiFpArchive"');
    expect(html).not.toContain('id="kpiRed"');  // archived false positives replace the red FP tile
    expect(html).toContain('id="kpiGreenNote"');
    expect(list).toContain('archive.textContent = formatNumber(countWhere(data.candidates || [], isCompletedPlanet))');
    expect(list).toContain('t("kpi_green_none")');
  });
});
