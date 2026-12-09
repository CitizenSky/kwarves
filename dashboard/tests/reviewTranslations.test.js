import { afterEach, describe, expect, it } from 'vitest';
import { readFileSync } from 'node:fs';
import { setLanguage } from '../src/i18n.js';
import { reviewStateText, reviewStateHelp, statusHtml } from '../src/logic/statusLabels.js';
import { renderFinalDecisionPanel } from '../src/components/finalDecisionPanel.js';

const candidate = {
  tic:123, color:'yellow', evidenceScore:55, multiMethodScore:50,
  matrixStatus:'NEEDS_MORE_DATA', matrixClass:'SPC_C', transitShape:'U_SHAPE',
  sapPdcsapMatch:'OK', oddEvenResult:'OK', secondaryEclipse:'NO', rotationRisk:'LOW',
  observedSectorCount:5, matrixVisibleTransits:4, visibleTransits:4,
  vvtStatus:'BLOCKED', vvtScore:50, vvtBlockingIssues:['Blend/contamination risk needs resolution'],
  methodEvidenceFlags:[{method:'Transit',status:'SUPPORTS',effect:'support',score:50,reason:'Signal reproducibility'}]
};
afterEach(()=>setLanguage('de',false));
describe('review status language switching',()=>{
  it('switches the same VVT result through all languages without changing its code',()=>{
    const labels={de:['Nicht bestanden','Freigabe blockiert'],en:['Not passed','Release blocked'],fr:['Non réussi','Validation bloquée']};
    const original=JSON.stringify(candidate);
    for (const language of ['en','fr','de']) {
      setLanguage(language,false);
      const output=renderFinalDecisionPanel(candidate);
      expect(output).toContain(labels[language][0]);
      expect(output).toContain(labels[language][1]);
      expect(output).toContain('title="BLOCKED"');
      expect(output).toContain(reviewStateHelp('failed'));
      expect(JSON.stringify(candidate)).toBe(original);
    }
  });
  it('translates all four progress states and keeps unknown scientific codes intact',()=>{
    for (const language of ['de','en','fr']) {
      setLanguage(language,false);
      for(const state of ['pass','review','fail','locked'])expect(reviewStateText(state)).not.toBe(state);
      expect(statusHtml('UNKNOWN_SCIENCE_CODE')).toBe('UNKNOWN_SCIENCE_CODE');
      expect(reviewStateHelp('fail')).not.toBe(reviewStateText('fail'));
    }
  });
  it('binds star-map legend text to named objects, independently of position',()=>{
    const template=readFileSync(new URL('../index.src.html',import.meta.url),'utf8');
    const main=readFileSync(new URL('../src/main.js',import.meta.url),'utf8');
    for(const name of ['selected','sun']) {
      expect(template).toContain(`data-map-legend-label="${name}"`);
      expect(main).toContain(`[data-map-legend-label="${name}"]`);
    }
    expect(main).not.toMatch(/\.map-note[^\n]*legend-item:nth-child/);
  });
});
