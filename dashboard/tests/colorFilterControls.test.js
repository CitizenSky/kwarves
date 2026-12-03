import { describe, expect, it } from 'vitest';
import fs from 'node:fs';
import { setupColorFilterControls } from '../src/logic/colorFilterControls.js';
import { candidateMatchesColorFilter } from '../src/logic/candidateFilters.js';

function button(attribute, value) {
  const classes = new Set();const attributes = {};const events = {};
  return {
    dataset: { [attribute]: value }, attributes, classes,
    classList: { toggle: (name, on) => on ? classes.add(name) : classes.delete(name) },
    setAttribute: (name, value) => { attributes[name] = value; },
    addEventListener: (name, fn) => { events[name] = fn; },
    click: () => events.click()
  };
}

describe('map legend filters', () => {
  it('filters real candidates by violet status separately from HZ, then toggles back to all', () => {
    const candidates = JSON.parse(fs.readFileSync(new URL('../candidates-summary.json', import.meta.url), 'utf8')).candidates;
    const template = fs.readFileSync(new URL('../index.src.html', import.meta.url), 'utf8');
    const values = [...template.matchAll(/data-map-legend-filter="([^"]+)"/g)].map((m) => m[1]);
    expect(values).toEqual(['darkgreen', 'green', 'yellow', 'spc-prep', 'red', 'needs-data', 'all', 'violet']);
    const controls = values.map((v) => button('mapLegendFilter', v));
    const state = { colorFilter: 'all', tablePage: 4 };let shown = [];
    setupColorFilterControls({ root: { querySelectorAll: () => controls }, state,
      onChange: () => { shown = candidates.filter((c) => candidateMatchesColorFilter(c, state.colorFilter)); } });
    controls.find(c=>c.dataset.mapLegendFilter==='needs-data').click();
    expect(state.tablePage).toBe(0);
    expect(shown.map((c) => c.tic)).toEqual(candidates.filter((c) => c.matrixColor === 'PURPLE').map((c) => c.tic));
    expect(shown.some((c) => c.hz === 'ZU_HEISS')).toBe(true);
    controls.find(c=>c.dataset.mapLegendFilter==='violet').click();
    expect(shown.map((c) => c.tic)).toEqual(candidates.filter((c) => (['KONSERVATIVE_HZ', 'OPT_HZ_INNEN', 'OPT_HZ_AUSSEN'].includes(c.hz) || c.earthSimilarity?.hzPossible === true)).map((c) => c.tic));
    controls.find(c=>c.dataset.mapLegendFilter==='violet').click();
    expect(state.colorFilter).toBe('all');expect(shown.length).toBe(candidates.length);
    expect(controls.find(c=>c.dataset.mapLegendFilter==='all').attributes['aria-pressed']).toBe('true');
  });

  it('synchronizes table, legend and the HZ focus action', () => {
    const tableRed = button('colorFilter', 'red');const legendRed = button('mapLegendFilter', 'red');
    const tableAll = button('colorFilter', 'all');const legendAll = button('mapLegendFilter', 'all');
    const tableHz = button('colorFilter', 'violet');const legendHz = button('mapLegendFilter', 'violet');
    const controls = [tableRed, legendRed, tableAll, legendAll, tableHz, legendHz];
    const state = { colorFilter: 'all', tablePage: 8 };let updates = 0;
    const controller = setupColorFilterControls({ root: { querySelectorAll: () => controls }, state, onChange: () => { updates++; } });
    legendRed.click();
    expect(tableRed.attributes['aria-pressed']).toBe('true');expect(legendRed.classes.has('active')).toBe(true);
    expect(tableAll.attributes['aria-pressed']).toBe('false');
    controller.setFilter('violet');
    expect(tableHz.classes.has('active')).toBe(true);expect(legendHz.attributes['aria-pressed']).toBe('true');
    tableAll.click();
    expect(legendAll.classes.has('active')).toBe(true);expect(updates).toBe(3);
  });
});
